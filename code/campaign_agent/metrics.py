"""Point-in-time metric reconstruction.

Turns raw delivery, outcome, and secondary reports into the primary and
secondary metrics for every (ad, scope) pair a request can fund, using only
reports published on or before ``as_of``. A later report for the same
delivery and event replaces an earlier one (signed reviews replace cumulative
snapshots), and a report with no count but a ``settles_on`` date is pending.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .data import DataStore, Request, Row

CONFIRMED, PENDING, UNAVAILABLE = "confirmed", "pending", "unavailable"

# Reports that carry the success event's name but are not a qualifying count
# (operational exports that include repeats and unchecked rows). They explain
# demand but never replace a signed or reconciled count.
NON_QUALIFYING_DEFINITIONS = (
    "operational dashboard",
    "dashboard export",
    "dashboard placeholder",
    "provisional browser-session",
)


def is_qualifying_report(row: Row) -> bool:
    definition = (row.get("measurement_definition") or "").lower()
    return not any(tag in definition for tag in NON_QUALIFYING_DEFINITIONS)


def latest_report(rows: list[Row], as_of: str, **match: Any) -> Row | None:
    """Most recent report published by ``as_of`` that matches every field."""
    visible = [r for r in rows if r["reported_on"] <= as_of and all(r.get(k) == v for k, v in match.items())]
    return max(visible, key=lambda r: (r["reported_on"], r["report_id"])) if visible else None


@dataclass
class Outcome:
    status: str
    count: int | None
    report: Row | None


@dataclass
class Secondary:
    status: str
    numerator: int | None
    denominator: int | None
    rate_pct: float | None
    meets_limit: bool | None
    report: Row | None


@dataclass
class Candidate:
    """Evidence for funding one ad in one scope."""

    ad_id: str
    scope: Row
    deliveries: list[Row]
    spend_usd: float
    outcome: Outcome
    secondary: Secondary
    funnel: dict[str, int] = field(default_factory=dict)
    ad_limit: Row | None = None

    # ---- derived -----------------------------------------------------
    @property
    def scope_id(self) -> str:
        return self.scope["scope_id"]

    @property
    def eligible(self) -> bool:
        return bool(self.scope.get("eligible"))

    @property
    def cost_per_outcome(self) -> float | None:
        if self.outcome.status != CONFIRMED or not self.outcome.count:
            return None
        return self.spend_usd / self.outcome.count

    @property
    def fundable_reason(self) -> str | None:
        """None when the pair can take money, else a short blocking reason."""
        if not self.eligible:
            return "scope is not eligible for this request"
        if self.outcome.status != CONFIRMED:
            return f"qualifying outcome is {self.outcome.status} at cutoff"
        if not self.outcome.count:
            return "no confirmed qualifying outcomes"
        if self.secondary.status != CONFIRMED:
            return f"secondary metric is {self.secondary.status} at cutoff"
        if not self.secondary.meets_limit:
            return "secondary metric misses the client limit"
        return None


def _compare(value: float, operator: str, limit: float) -> bool:
    value = round(value, 6)
    return value <= limit if operator == "<=" else value >= limit


def _outcome(ds: DataStore, deliveries: list[Row], req: Request) -> tuple[Outcome, list[Row]]:
    reports = []
    for d in deliveries:
        rows = [r for r in ds.outcomes_by_delivery.get(d["delivery_id"], []) if is_qualifying_report(r)]
        rep = latest_report(rows, req.as_of, event=req.success_event)
        reports.append(rep)
    if not any(reports):
        return Outcome(UNAVAILABLE, None, None), []
    if any(r is None or r["count"] is None for r in reports):
        pending = next((r for r in reports if r is not None and r["count"] is None), None)
        status = PENDING if pending else UNAVAILABLE
        return Outcome(status, None, pending), [r for r in reports if r]
    confirmed = [r for r in reports if r is not None]  # every delivery has a counted report here
    total = sum(r["count"] for r in confirmed)
    return Outcome(CONFIRMED, total, confirmed[-1]), confirmed


def _secondary(ds: DataStore, deliveries: list[Row], req: Request) -> tuple[Secondary, list[Row]]:
    reports = [
        latest_report(ds.secondary_by_delivery.get(d["delivery_id"], []), req.as_of, metric=req.secondary_metric)
        for d in deliveries
    ]
    found = [r for r in reports if r]
    if not found or len(found) < len(reports):
        return Secondary(UNAVAILABLE, None, None, None, None, found[-1] if found else None), found
    if any(r["numerator"] is None for r in found):
        pend = next(r for r in found if r["numerator"] is None)
        return Secondary(PENDING, None, pend["denominator"], None, None, pend), found
    num = sum(r["numerator"] for r in found)
    den = sum(r["denominator"] for r in found)
    if not den:
        return Secondary(UNAVAILABLE, num, den, None, None, found[-1]), found
    rate = 100.0 * num / den
    ok = _compare(rate, req.secondary_operator, req.secondary_limit_pct)
    return Secondary(CONFIRMED, num, den, rate, ok, found[-1]), found


def active_ad_limit(ds: DataStore, scope_id: str, ad_id: str, as_of: str) -> Row | None:
    """The ad-specific limit in force at ``as_of`` (published and effective)."""
    rows = [
        r
        for r in ds.limits_by_scope_ad.get((scope_id, ad_id), [])
        if r["reported_on"] <= as_of and r["effective_on"] <= as_of
    ]
    return max(rows, key=lambda r: (r["effective_on"], r["reported_on"], r["limit_id"])) if rows else None


def build_candidates(ds: DataStore, req: Request) -> list[Candidate]:
    """Evidence for every (ad, scope) pair delivered in the request's scopes."""
    out: list[Candidate] = []
    for scope in ds.scopes_by_case.get(req.case_id, []):
        by_ad: dict[str, list[Row]] = {}
        for d in ds.deliveries_by_scope.get(scope["scope_id"], []):
            if d["delivery_date"] <= req.as_of:
                by_ad.setdefault(d["ad_id"], []).append(d)
        for ad_id, dels in sorted(by_ad.items()):
            dels.sort(key=lambda d: (d["delivery_date"], d["delivery_id"]))
            outcome, _ = _outcome(ds, dels, req)
            secondary, _ = _secondary(ds, dels, req)
            funnel: dict[str, int] = {}
            for d in dels:
                for r in ds.outcomes_by_delivery.get(d["delivery_id"], []):
                    if r["stage"] == "funnel" and r["reported_on"] <= req.as_of and r["count"] is not None:
                        funnel[r["event"]] = funnel.get(r["event"], 0) + r["count"]
            out.append(
                Candidate(
                    ad_id=ad_id,
                    scope=scope,
                    deliveries=dels,
                    spend_usd=sum(d["spend_usd"] for d in dels),
                    outcome=outcome,
                    secondary=secondary,
                    funnel=funnel,
                    ad_limit=active_ad_limit(ds, scope["scope_id"], ad_id, req.as_of),
                )
            )
    return out
