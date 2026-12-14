"""Agent tools.

Each tool answers one evidence question for a request and returns plain JSON
with the source IDs behind every number. Every call is appended to the
request's trace so the evaluator (and a human reviewer) can see exactly what
was retrieved and when. All time-dependent tools enforce the ``as_of`` cutoff.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from .creative import CreativeInspector
from .data import DataStore, Request
from .metrics import Candidate, build_candidates, latest_report


@dataclass
class Trace:
    case_id: str
    steps: list[dict[str, Any]] = field(default_factory=list)

    def log(self, kind: str, name: str, args: dict[str, Any], result_summary: str, **extra: Any) -> None:
        self.steps.append(
            {"t": round(time.time(), 3), "kind": kind, "name": name, "args": args, "result": result_summary, **extra}
        )


def _r2(x: float | None) -> float | None:
    return None if x is None else round(x, 2)


class Toolbox:
    """Evidence tools bound to one request."""

    def __init__(self, ds: DataStore, req: Request, inspector: CreativeInspector, trace: Trace):
        self.ds, self.req, self.inspector, self.trace = ds, req, inspector, trace
        self._cands: list[Candidate] | None = None

    def _call(self, name: str, args: dict[str, Any], fn: Callable[[], Any], summary: Callable[[Any], str]):
        out = fn()
        self.trace.log("tool", name, args, summary(out))
        return out

    # ---- brief & scope ---------------------------------------------------
    def get_brief(self) -> dict[str, Any]:
        def run():
            text = self.ds.brief_text(self.req.campaign_id) or ""
            return {"campaign_id": self.req.campaign_id, "brief_markdown": text}

        return self._call(
            "get_brief", {"campaign_id": self.req.campaign_id}, run, lambda o: f"{len(o['brief_markdown'])} chars"
        )

    def list_scopes(self) -> list[dict[str, Any]]:
        def run():
            keep = (
                "scope_id",
                "country",
                "region",
                "audience",
                "platform",
                "channel",
                "device",
                "os",
                "language",
                "age_band",
                "eligible",
                "max_spend_usd",
            )
            return [{k: s[k] for k in keep} for s in self.ds.scopes_by_case.get(self.req.case_id, [])]

        return self._call("list_scopes", {"case_id": self.req.case_id}, run, lambda o: f"{len(o)} scopes")

    # ---- performance -----------------------------------------------------
    def candidates(self) -> list[Candidate]:
        if self._cands is None:
            self._cands = self._call(
                "query_performance",
                {
                    "case_id": self.req.case_id,
                    "as_of": self.req.as_of,
                    "success_event": self.req.success_event,
                    "secondary_metric": self.req.secondary_metric,
                },
                lambda: build_candidates(self.ds, self.req),
                lambda o: f"{len(o)} ad-scope pairs, {sum(c.fundable_reason is None for c in o)} fundable",
            )
        return self._cands

    def performance_table(self) -> list[dict[str, Any]]:
        rows = []
        for c in self.candidates():
            d0 = c.deliveries[0]
            rows.append(
                {
                    "ad_id": c.ad_id,
                    "scope_id": c.scope_id,
                    "region": c.scope.get("region"),
                    "eligible": c.eligible,
                    "scope_cap_usd": c.scope.get("max_spend_usd"),
                    "delivery_ids": [d["delivery_id"] for d in c.deliveries],
                    "delivery_date": d0["delivery_date"],
                    "spend_usd": _r2(c.spend_usd),
                    "impressions": sum(d["impressions"] for d in c.deliveries),
                    "clicks": sum(d["clicks"] for d in c.deliveries),
                    "funnel": c.funnel,
                    "qualifying_outcomes": c.outcome.count,
                    "outcome_status": c.outcome.status,
                    "outcome_report": c.outcome.report and c.outcome.report["report_id"],
                    "cost_per_outcome": _r2(c.cost_per_outcome),
                    "secondary": {
                        "status": c.secondary.status,
                        "numerator": c.secondary.numerator,
                        "denominator": c.secondary.denominator,
                        "rate_pct": _r2(c.secondary.rate_pct),
                        "meets_limit": c.secondary.meets_limit,
                        "report": c.secondary.report and c.secondary.report["report_id"],
                        "settles_on": c.secondary.report and c.secondary.report.get("settles_on"),
                    },
                    "ad_limit": c.ad_limit
                    and {k: c.ad_limit[k] for k in ("limit_id", "max_spend_usd", "remaining_capacity", "reason")},
                    "blocking_reason": c.fundable_reason,
                }
            )
        return rows

    def get_ad_limits(self) -> list[dict[str, Any]]:
        """All ad limits for the request's scopes, flagging which are in force."""

        def run():
            out = []
            for s in self.ds.scopes_by_case.get(self.req.case_id, []):
                for (sid, _ad), rows in self.ds.limits_by_scope_ad.items():
                    if sid != s["scope_id"]:
                        continue
                    for r in rows:
                        visible = r["reported_on"] <= self.req.as_of
                        effective = visible and r["effective_on"] <= self.req.as_of
                        out.append({**r, "visible_at_cutoff": visible, "effective_at_cutoff": effective})
            return sorted(out, key=lambda r: (r["scope_id"], r["ad_id"], r["effective_on"]))

        return self._call("get_ad_limits", {"case_id": self.req.case_id}, run, lambda o: f"{len(o)} limits")

    # ---- creative --------------------------------------------------------
    def inspect_creative(self, ad_id: str) -> dict[str, Any]:
        return self._call(
            "inspect_creative",
            {"ad_id": ad_id},
            lambda: self.inspector.describe_ad(ad_id),
            lambda o: "card" if o.get("creative_card") else "copy only",
        )

    def ads_in_play(self) -> list[str]:
        ids = {c.ad_id for c in self.candidates()}
        return sorted(ids, key=lambda a: int(a.split("_")[1]))

    def peer_ads(self) -> list[str]:
        return sorted(
            (
                a
                for a, r in self.ds.ads.items()
                if r["campaign_id"] == self.req.campaign_id and r["ad_source"] == "peer"
            ),
            key=lambda a: int(a.split("_")[1]),
        )

    # ---- comparisons -----------------------------------------------------
    def get_ab_tests(self) -> list[dict[str, Any]]:
        """Completed comparisons whose arms ran in this request's scopes."""

        def run():
            dels = {
                d["delivery_id"]
                for s in self.ds.scopes_by_case.get(self.req.case_id, [])
                for d in self.ds.deliveries_by_scope.get(s["scope_id"], [])
            }
            comp_ids = sorted({a["comparison_id"] for d in dels for a in self.ds.ab_arms_by_delivery.get(d, [])})
            out = []
            for cid in comp_ids:
                arms = []
                for a in sorted(self.ds.ab_tests[cid], key=lambda r: (r["arm_id"], r["delivery_id"])):
                    if a["reported_on"] > self.req.as_of:
                        continue
                    d = self.ds.deliveries.get(a["delivery_id"], {})
                    arms.append(
                        {
                            **a,
                            "ad_id": d.get("ad_id"),
                            "scope_id": d.get("scope_id"),
                            "spend_usd": d.get("spend_usd"),
                            "impressions": d.get("impressions"),
                            "clicks": d.get("clicks"),
                            "delivery_date": d.get("delivery_date"),
                            **self._delivery_results(a["delivery_id"]),
                        }
                    )
                if arms:
                    out.append({"comparison_id": cid, "arms": arms})
            return out

        return self._call(
            "get_ab_tests",
            {"case_id": self.req.case_id, "as_of": self.req.as_of},
            run,
            lambda o: f"{len(o)} completed comparisons",
        )

    def _delivery_results(self, delivery_id: str) -> dict[str, Any]:
        out_rows = self.ds.outcomes_by_delivery.get(delivery_id, [])
        sec_rows = self.ds.secondary_by_delivery.get(delivery_id, [])
        o = latest_report(out_rows, self.req.as_of, event=self.req.success_event)
        s = latest_report(sec_rows, self.req.as_of, metric=self.req.secondary_metric)
        return {
            "outcome": o and {"report_id": o["report_id"], "count": o["count"], "settles_on": o["settles_on"]},
            "secondary": s
            and {
                "report_id": s["report_id"],
                "numerator": s["numerator"],
                "denominator": s["denominator"],
                "settles_on": s["settles_on"],
            },
        }

    def get_video_segments(self) -> list[dict[str, Any]]:
        def run():
            out = []
            for c in self.candidates():
                for d in c.deliveries:
                    segs = [
                        s
                        for s in self.ds.segments_by_delivery.get(d["delivery_id"], [])
                        if s["reported_on"] <= self.req.as_of
                    ]
                    for s in segs:
                        starts = s["playbacks_at_start"]
                        out.append(
                            {
                                **s,
                                "ad_id": c.ad_id,
                                "scope_id": c.scope_id,
                                "cta_clicks_per_100_starts": _r2(100 * s["cta_clicks"] / starts)
                                if starts and s["cta_clicks"] is not None
                                else None,
                                "retention_pct": _r2(100 * s["playbacks_at_end"] / starts) if starts else None,
                            }
                        )
            return out

        return self._call("get_video_segments", {"case_id": self.req.case_id}, run, lambda o: f"{len(o)} segments")

    def played_windows(self) -> dict[str, list[dict[str, Any]]]:
        """For each ad, the portion of its video that actually played, with a VLM card of that clip."""

        def run():
            from .interpreter import creative_digest

            out: dict[str, list[dict[str, Any]]] = {}
            seen = set()
            for c in self.candidates():
                path = self.ds.media_path(c.ad_id)
                for d in c.deliveries:
                    segs = self.ds.segments_by_delivery.get(d["delivery_id"], [])
                    if not segs or path is None:
                        continue
                    start, end = segs[0]["segment_start_ms"], segs[-1]["segment_end_ms"]
                    if (c.ad_id, start, end) in seen:
                        continue
                    seen.add((c.ad_id, start, end))
                    card = self.inspector.window_card(path, start, end)
                    out.setdefault(c.ad_id, []).append(
                        {
                            "delivery_id": d["delivery_id"],
                            "scope_id": c.scope_id,
                            "window": f"{start / 1000:.1f}s-{end / 1000:.1f}s of the original video",
                            "clip_card": creative_digest(card),
                        }
                    )
            return out

        return self._call(
            "played_windows",
            {"case_id": self.req.case_id},
            run,
            lambda o: f"{sum(len(v) for v in o.values())} played windows",
        )

    def get_delivery(self, delivery_id: str) -> dict[str, Any] | None:
        """Look up any delivery (including archive or peer extracts) with its reports."""

        def run():
            d = self.ds.deliveries.get(delivery_id)
            if not d:
                return None
            s = self.ds.scopes.get(d["scope_id"], {})
            reports = [
                r for r in self.ds.outcomes_by_delivery.get(delivery_id, []) if r["reported_on"] <= self.req.as_of
            ]
            sec = [r for r in self.ds.secondary_by_delivery.get(delivery_id, []) if r["reported_on"] <= self.req.as_of]
            return {
                "delivery": d,
                "scope": s,
                "ad": self.ds.ads.get(d["ad_id"]),
                "outcome_reports": reports,
                "secondary_reports": sec,
            }

        return self._call("get_delivery", {"delivery_id": delivery_id}, run, lambda o: "found" if o else "missing")


def compact(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), default=str)
