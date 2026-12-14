"""Budget allocation.

Two solvers, chosen by the PlanSpec:

* ``greedy`` (default): fill fundable (ad, scope) placements best-evidence
  first. Each placement takes the smallest of the open request budget, the
  scope's remaining spend cap, any shared cap it belongs to, and the
  ad-specific limit in force at the cutoff. Every placement has a constant
  historical return per dollar and every cap is an independent upper bound,
  so filling in efficiency order maximises the objective.
* ``fixed_options``: the request offers indivisible booking blocks. Each
  option is projected, checked against eligibility, caps and the secondary
  limit, and the best feasible option (or none) is booked whole.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .data import Request
from .metrics import Candidate
from .spec import BookingOption, OptionLine, PlanSpec

EPS = 1e-9


@dataclass
class Allocation:
    candidate: Candidate
    amount_usd: float
    binding: str  # budget | scope_cap | ad_limit | capacity | shared_cap | option


@dataclass
class OptionResult:
    option: BookingOption
    feasible: bool
    reasons: list[str]
    projected_outcomes: float
    net_value: float | None
    total_usd: float


@dataclass
class Plan:
    allocations: list[Allocation]
    unallocated_usd: float
    ranked: list[Candidate]
    excluded: dict[tuple[str, str], str] = field(default_factory=dict)
    option_results: list[OptionResult] = field(default_factory=list)
    headroom: dict[str, float] = field(default_factory=dict)  # scope_id -> cap room left after plan


# ---------------------------------------------------------------- scoring
def unit_value(req: Request, cand: Candidate, spec: PlanSpec | None = None) -> float | None:
    """Net value of one qualifying outcome (contribution minus incentive)."""
    gross = None
    if spec and cand.ad_id in spec.unit_values:
        gross = spec.unit_values[cand.ad_id]
    elif req.outcome_value_usd is not None:
        gross = req.outcome_value_usd
    if gross is None:
        return None
    if spec and spec.incentive_already_included:
        return gross
    return gross - (req.incentive_cost_usd or 0.0)


def net_value(req: Request, cand: Candidate, spec: PlanSpec | None = None) -> float | None:
    """Historical net value of a placement: outcome value minus what was spent."""
    v = unit_value(req, cand, spec)
    if v is None or cand.outcome.count is None:
        return None
    return v * cand.outcome.count - cand.spend_usd


def efficiency(req: Request, cand: Candidate, spec: PlanSpec | None = None) -> float | None:
    """Higher is better: net value per dollar, else outcomes per dollar."""
    if not cand.outcome.count or cand.spend_usd <= 0:
        return None
    if req.objective == "net_value":
        nv = net_value(req, cand, spec)
        if nv is not None:
            return nv / cand.spend_usd
    return cand.outcome.count / cand.spend_usd


def block_reason(req: Request, cand: Candidate, spec: PlanSpec | None) -> str | None:
    """The first reason a placement cannot be funded, or None when it can."""
    reason = cand.fundable_reason
    if reason:
        return reason
    if spec:
        for ex in spec.exclusions:
            if ex.ad_id == cand.ad_id and ex.scope_id in (None, cand.scope_id):
                return ex.reason or "excluded by request terms"
        if spec.min_confirmed_outcomes and (cand.outcome.count or 0) < spec.min_confirmed_outcomes:
            return f"fewer than {spec.min_confirmed_outcomes} confirmed outcomes"
    eff = efficiency(req, cand, spec)
    if eff is None:
        return "no usable efficiency"
    if req.objective == "net_value" and unit_value(req, cand, spec) is not None and eff <= 0:
        return "non-positive net value"
    return None


def rank(req: Request, cands: list[Candidate], spec: PlanSpec | None = None) -> list[Candidate]:
    """Fundable candidates, best efficiency first (ties: more outcomes, then stable ids)."""
    scored = [
        (eff, c) for c in cands if block_reason(req, c, spec) is None and (eff := efficiency(req, c, spec)) is not None
    ]
    scored.sort(key=lambda ec: (-ec[0], -(ec[1].outcome.count or 0), ec[1].scope_id, ec[1].ad_id))
    return [c for _, c in scored]


def _blocked(req: Request, cands: list[Candidate], spec: PlanSpec) -> dict[tuple[str, str], str]:
    """Why each unfundable (ad, scope) pair was left out."""
    return {(c.ad_id, c.scope_id): why for c in cands if (why := block_reason(req, c, spec))}


# ---------------------------------------------------------------- greedy
def _ad_cap(cand: Candidate) -> dict[str, float]:
    out: dict[str, float] = {}
    if cand.ad_limit is not None:
        out["ad_limit"] = float(cand.ad_limit["max_spend_usd"])
        capacity = cand.ad_limit.get("remaining_capacity")
        cpo = cand.cost_per_outcome
        if capacity is not None and cpo:
            out["capacity"] = math.floor(capacity * cpo + EPS)
    return out


def _greedy(req: Request, cands: list[Candidate], spec: PlanSpec, budget: float) -> Plan:
    remaining = budget
    scope_left: dict[str, float] = {}
    shared_left = {i: sc.cap_usd for i, sc in enumerate(spec.shared_caps)}
    allocations: list[Allocation] = []
    ranked = rank(req, cands, spec)

    def scope_room(c: Candidate) -> float:
        cap = c.scope.get("max_spend_usd")
        return scope_left.get(c.scope_id, math.inf if cap is None else float(cap))

    for cand in ranked:
        if remaining <= EPS:
            break
        limits = {"budget": remaining, "scope_cap": scope_room(cand), **_ad_cap(cand)}
        groups = [
            i
            for i, sc in enumerate(spec.shared_caps)
            if cand.ad_id in sc.ad_ids and (not sc.scope_ids or cand.scope_id in sc.scope_ids)
        ]
        for i in groups:
            limits["shared_cap"] = min(limits.get("shared_cap", math.inf), shared_left[i])
        binding, amount = min(limits.items(), key=lambda kv: kv[1])
        amount = math.floor(amount + EPS)
        if amount <= 0:
            continue
        allocations.append(Allocation(cand, float(amount), binding))
        remaining -= amount
        scope_left[cand.scope_id] = scope_room(cand) - amount
        for i in groups:
            shared_left[i] -= amount

    headroom = {}
    for c in cands:
        if c.eligible and c.scope.get("max_spend_usd") is not None:
            headroom[c.scope_id] = scope_room(c)
    return Plan(
        allocations,
        round(budget - sum(a.amount_usd for a in allocations), 2),
        ranked,
        _blocked(req, cands, spec),
        headroom=headroom,
    )


# ---------------------------------------------------------------- options
def _secondary_breach(req: Request, rate_pct: float, limit_pct: float) -> bool:
    """True when a projected secondary rate falls on the wrong side of the limit."""
    return rate_pct > limit_pct + EPS if req.secondary_operator == "<=" else rate_pct < limit_pct - EPS


def _projected_outcomes(ln: OptionLine, cand: Candidate) -> float:
    """Outcomes the line is expected to buy: the stated projection, else the historical rate."""
    if ln.projected_outcomes is not None:
        return float(ln.projected_outcomes)
    if cand.outcome.count and cand.spend_usd:
        return math.floor(ln.amount_usd * cand.outcome.count / cand.spend_usd + EPS)
    return 0.0


def _line_issues(
    req: Request, opt: BookingOption, ln: OptionLine, cand: Candidate, spec: PlanSpec, scope_total: float
) -> list[str]:
    """Every reason one booking line cannot be funded as offered."""
    issues: list[str] = []
    if not cand.eligible:
        issues.append(f"{ln.scope_id} is not eligible")
    if opt.projected_secondary_denominator is None:
        r = cand.fundable_reason
        if r and ("secondary" in r or "outcome" in r):
            issues.append(f"{ln.ad_id} in {ln.scope_id}: {r}")
    issues += [ex.reason for ex in spec.exclusions if ex.ad_id == ln.ad_id and ex.scope_id in (None, ln.scope_id)]
    cap = cand.scope.get("max_spend_usd")
    if cap is not None and scope_total > float(cap) + EPS:
        issues.append(f"{ln.scope_id} cap ${cap:g} is below ${scope_total:g}")
    if cand.ad_limit is not None and ln.amount_usd > float(cand.ad_limit["max_spend_usd"]) + EPS:
        issues.append(f"{cand.ad_limit['limit_id']} caps {ln.ad_id} at ${cand.ad_limit['max_spend_usd']:g}")
    lim = spec.per_line_secondary_limit_pct
    if lim is not None and ln.projected_secondary_denominator:
        lr = 100 * (ln.projected_secondary_numerator or 0) / ln.projected_secondary_denominator
        if _secondary_breach(req, lr, lim):
            issues.append(f"{ln.ad_id} in {ln.scope_id} projects {lr:.2f}%, outside the {lim:g}% market cap")
    return issues


def _evaluate_option(
    req: Request, opt: BookingOption, by_key: dict[tuple[str, str], Candidate], spec: PlanSpec, budget: float
) -> OptionResult:
    """Project one indivisible booking option and list every reason it is infeasible."""
    reasons: list[str] = []
    outcomes = 0.0
    value = 0.0
    total = sum(ln.amount_usd for ln in opt.lines)
    per_scope: dict[str, float] = {}
    has_value = req.objective == "net_value"
    for ln in opt.lines:
        cand = by_key.get((ln.ad_id, ln.scope_id))
        if cand is None:
            reasons.append(f"{ln.ad_id} has no delivery record in {ln.scope_id}")
            continue
        per_scope[ln.scope_id] = per_scope.get(ln.scope_id, 0) + ln.amount_usd
        reasons += _line_issues(req, opt, ln, cand, spec, per_scope[ln.scope_id])
        proj = _projected_outcomes(ln, cand)
        outcomes += proj
        uv = unit_value(req, cand, spec)
        if uv is not None:
            value += uv * proj
        else:
            has_value = False
    if opt.projected_secondary_denominator:
        rate = 100 * (opt.projected_secondary_numerator or 0) / opt.projected_secondary_denominator
        if _secondary_breach(req, rate, req.secondary_limit_pct):
            reasons.append(
                f"projected {req.secondary_metric} {rate:.2f}% misses the {req.secondary_limit_pct:g}% limit"
            )
    if total > budget + EPS:
        reasons.append(f"costs ${total:g}, above the ${budget:g} budget")
    net = value - total if has_value else None
    if req.objective == "net_value" and net is not None and net <= 0:
        reasons.append("net value is not positive")
    return OptionResult(opt, not reasons, reasons, outcomes, net, total)


def _fixed_options(req: Request, cands: list[Candidate], spec: PlanSpec, budget: float) -> Plan:
    by_key = {(c.ad_id, c.scope_id): c for c in cands}
    results = [_evaluate_option(req, o, by_key, spec, budget) for o in spec.options]
    objective = spec.options_objective or ("max_net_value" if req.objective == "net_value" else "max_outcomes")

    def score(r: OptionResult):
        main = r.net_value if objective == "max_net_value" and r.net_value is not None else r.projected_outcomes
        return (main, -r.total_usd)

    chosen = sorted((r for r in results if r.feasible), key=score, reverse=True)[: max(spec.max_options, 0)]
    allocations = []
    for r in chosen:
        for ln in r.option.lines:
            allocations.append(Allocation(by_key[(ln.ad_id, ln.scope_id)], float(ln.amount_usd), "option"))
    spent = sum(a.amount_usd for a in allocations)
    return Plan(
        allocations,
        round(budget - spent, 2),
        rank(req, cands, spec),
        _blocked(req, cands, spec),
        option_results=results,
    )


def build_plan(req: Request, cands: list[Candidate], spec: PlanSpec | None = None) -> Plan:
    spec = spec or PlanSpec()
    budget = max(req.budget_usd, 0.0)
    if spec.mode == "fixed_options" and spec.options:
        return _fixed_options(req, cands, spec, budget)
    return _greedy(req, cands, spec, budget)
