"""Plan writer.

Deterministic parts (allocations, decision metrics, evidence citations, test
cost arithmetic) are rendered straight from the solver and the records. The
LLM writes the parts that need judgement and language: creative
recommendations, completed-test findings, proposed test designs and the
rationale. Its draft is then checked by ``verify_llm_sections`` so that only
known IDs, arms and comparison IDs survive, and all numbers that can be
computed are overwritten with the computed values.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Any, overload

from .data import Request
from .llm import GeminiClient
from .metrics import CONFIRMED, PENDING, Candidate
from .planner import Plan, efficiency, net_value
from .spec import PlanSpec
from .tools import Toolbox, compact


# ----------------------------------------------------------------- helpers
@overload
def _num(x: float, nd: int = 2) -> float: ...
@overload
def _num(x: None, nd: int = 2) -> None: ...
def _num(x: float | None, nd: int = 2) -> float | None:
    """Round for display; whole numbers come back as int (which is also a float for typing)."""
    if x is None:
        return None
    r = round(float(x), nd)
    return int(r) if r.is_integer() else r


def _usd(x: float) -> str:
    return f"${_num(x)}" if not float(x).is_integer() else f"${int(x):,}"


def _day(iso: str | None) -> str:
    if not iso:
        return "a later date"
    d = date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}"


def _region(scope: dict[str, Any]) -> str:
    r = scope.get("region") or scope.get("country") or scope["scope_id"]
    if r in {"Northeast", "West Coast", "Midwest", "Twin Cities", "South", "Southeast"}:
        return f"the {r}"
    return r


def _humanize(metric: str) -> str:
    s = metric.replace("_", " ")
    return s[:1].upper() + s[1:]


def _primary_name(req: Request) -> tuple[str, str]:
    if req.objective == "net_value":
        return "net_value", "USD"
    if req.objective == "max_confirmed_outcomes":
        return "max_confirmed_outcomes", "count"
    return "cost_per_outcome", "USD"


def _goal_phrase(req: Request) -> str:
    event = req.success_event.replace("_", " ")
    if req.objective == "net_value":
        return f"Higher net value from {event}"
    if req.objective == "max_confirmed_outcomes":
        return f"More confirmed {event} outcomes"
    return f"Lower cost per {event}"


# ------------------------------------------------------- deterministic parts
def allocations_json(plan: Plan) -> list[dict[str, Any]]:
    return [
        {
            "ad_variant_id": a.candidate.ad_id,
            "scope": {"scope_id": a.candidate.scope_id},
            "allocation_usd": _num(a.amount_usd),
        }
        for a in plan.allocations
    ]


def metric_entry(req: Request, c: Candidate, spec: PlanSpec) -> dict[str, Any]:
    name, unit = _primary_name(req)
    if c.outcome.status != CONFIRMED:
        pval, pstatus = None, c.outcome.status
    elif req.objective == "net_value":
        nv = net_value(req, c, spec)
        pval, pstatus = (_num(nv), CONFIRMED) if nv is not None else (None, "unavailable")
    elif req.objective == "max_confirmed_outcomes":
        pval, pstatus = c.outcome.count, CONFIRMED
    else:
        cpo = c.cost_per_outcome
        pval, pstatus = (_num(cpo), CONFIRMED) if cpo is not None else (None, "unavailable")
    s = c.secondary
    return {
        "ad_variant_id": c.ad_id,
        "scope": {"scope_id": c.scope_id},
        "spend_usd": _num(c.spend_usd),
        "qualifying_outcomes": c.outcome.count if c.outcome.status == CONFIRMED else None,
        "primary": {"name": name, "unit": unit, "value": pval, "status": pstatus},
        "secondary": {
            "name": req.secondary_metric,
            "unit": "percent",
            "value": _num(s.rate_pct) if s.status == CONFIRMED else None,
            "status": s.status,
            "limit": req.secondary_limit_pct,
            "operator": req.secondary_operator,
            "meets_limit": s.meets_limit if s.status == CONFIRMED else None,
        },
    }


def decision_metrics_json(req: Request, cands: list[Candidate], plan: Plan, spec: PlanSpec) -> list[dict[str, Any]]:
    funded = {(a.candidate.ad_id, a.candidate.scope_id) for a in plan.allocations}
    rows = [c for c in cands if c.eligible or (c.ad_id, c.scope_id) in funded]
    rows.sort(key=lambda c: ((c.ad_id, c.scope_id) not in funded, c.scope_id, -(efficiency(req, c, spec) or -1)))
    return [metric_entry(req, c, spec) for c in rows]


def _secondary_detail(req: Request, c: Candidate) -> str:
    rep = c.secondary.report
    name = _humanize(req.secondary_metric)
    if c.secondary.status == PENDING:
        return f"{name} is pending. Expected {_day(rep.get('settles_on') if rep else None)}."
    if c.secondary.status == CONFIRMED:
        window = rep["window_days"] if rep else "?"
        return f"{name} was {c.secondary.numerator} of {c.secondary.denominator} over {window} days."
    return f"{name} has no usable value at the cutoff."


class _Refs:
    """Ordered, de-duplicated evidence citations."""

    def __init__(self) -> None:
        self.items: list[dict[str, str]] = []
        self._seen: set[str] = set()

    def add(self, sid: str | None, detail: str) -> None:
        if sid and sid not in self._seen:
            self._seen.add(sid)
            self.items.append({"source_id": sid, "detail": detail})


def _cite_candidate(refs: _Refs, req: Request, c: Candidate, funded: set[tuple[str, str]]) -> None:
    """Outcome, secondary and binding-limit records behind one placement."""
    region = _region(c.scope)
    if c.outcome.report:
        if c.outcome.status == CONFIRMED:
            refs.add(
                c.outcome.report["report_id"],
                f"{region} qualifying outcome report for {c.ad_id}: "
                f"{c.outcome.count} {req.success_event} on {_usd(c.spend_usd)} spend.",
            )
        else:
            refs.add(
                c.outcome.report["report_id"],
                f"{region} qualifying outcome for {c.ad_id} is "
                f"{c.outcome.status}; expected {_day(c.outcome.report.get('settles_on'))}.",
            )
    if c.secondary.report:
        refs.add(c.secondary.report["report_id"], f"{c.ad_id} in {region}: {_secondary_detail(req, c)}")
    if c.ad_limit is not None and ((c.ad_id, c.scope_id) in funded or c.ad_limit["max_spend_usd"] == 0):
        refs.add(
            c.ad_limit["limit_id"],
            f"{c.ad_id} in {region} is limited to {_usd(c.ad_limit['max_spend_usd'])}: {c.ad_limit['reason']}",
        )


def evidence_refs(
    req: Request, cands: list[Candidate], plan: Plan, spec: PlanSpec, extra: list[dict[str, str]] | None = None
) -> list[dict[str, str]]:
    """Every record the plan relies on: the request, eligible scopes, reports, limits and funded deliveries."""
    refs = _Refs()
    refs.add(
        req.case_id,
        f"{_goal_phrase(req)}. The budget is {_usd(req.budget_usd)} and the evidence cutoff is "
        f"{_day(req.as_of)}. Secondary limit: {req.secondary_metric} {req.secondary_operator} "
        f"{req.secondary_limit_pct:g}%.",
    )
    scopes: dict[str, list[Candidate]] = {}
    for c in cands:
        scopes.setdefault(c.scope_id, []).append(c)
    funded = {(a.candidate.ad_id, a.candidate.scope_id) for a in plan.allocations}
    for sid, group in scopes.items():
        scope = group[0].scope
        if not scope.get("eligible"):
            continue
        cap = scope.get("max_spend_usd")
        refs.add(
            sid, f"Eligible placement in {_region(scope)}." + (f" Spend cap {_usd(cap)}." if cap is not None else "")
        )
        for c in sorted(group, key=lambda c: -(efficiency(req, c, spec) or -1)):
            _cite_candidate(refs, req, c, funded)
    for a in plan.allocations:
        c = a.candidate
        for d in c.deliveries:
            refs.add(
                d["delivery_id"],
                f"{c.ad_id} ran in {_region(c.scope)} on {_day(d['delivery_date'])}. "
                f"{_usd(d['spend_usd'])} spent, {d['impressions']:,} impressions, {d['clicks']:,} clicks.",
            )
    for sc in spec.shared_caps:
        refs.add(req.case_id, f"Shared cap {_usd(sc.cap_usd)} across {', '.join(sc.ad_ids)}")
    for item in extra or []:
        refs.add(item.get("source_id"), item.get("detail", ""))
    return refs.items


# ------------------------------------------------------------ test numbers
def test_feasibility(req: Request, spec: PlanSpec, plan: Plan) -> dict[str, Any] | None:
    t = spec.test
    if t.per_arm_usd is None:
        return None
    arms = t.arms or 2
    cost = arms * t.per_arm_usd + (t.fixed_fee_usd or 0.0)
    available = plan.unallocated_usd
    out: dict[str, Any] = {
        "estimated_cost_usd": _num(cost),
        "available_for_test_usd": _num(available),
        "fits_budget": available + 1e-9 >= cost,
        "per_arm_usd": _num(t.per_arm_usd),
        "arm_count": arms,
    }
    if t.fixed_fee_usd:
        out["one_time_fee_usd"] = _num(t.fixed_fee_usd)
    if not out["fits_budget"]:
        out["shortfall_usd"] = _num(cost - available)
        out["affordable_per_arm_usd"] = _num(max(available - (t.fixed_fee_usd or 0.0), 0) / arms)
    else:
        out["room_after_test_usd"] = _num(available - cost)
    if t.result_needed_by:
        out["result_needed_by"] = t.result_needed_by
    return out


def ab_readouts(req: Request, tb: Toolbox) -> list[dict[str, Any]]:
    """Per-arm pooled results for completed comparisons (computed, not generated)."""
    out = []
    for comp in tb.get_ab_tests():
        arms: dict[str, dict[str, Any]] = {}
        for a in comp["arms"]:
            arm = arms.setdefault(
                a["arm_id"],
                {
                    "arm_id": a["arm_id"],
                    "ad_ids": set(),
                    "scope_ids": set(),
                    "delivery_ids": [],
                    "spend_usd": 0.0,
                    "outcomes": 0,
                    "outcome_pending": False,
                    "sec_num": 0,
                    "sec_den": 0,
                    "sec_pending": False,
                    "report_ids": [],
                    "changed_element": a["changed_element"],
                    "held_fixed": a["held_fixed"],
                    "assignment_method": a["assignment_method"],
                },
            )
            arm["ad_ids"].add(a["ad_id"])
            arm["scope_ids"].add(a["scope_id"])
            arm["delivery_ids"].append(a["delivery_id"])
            arm["spend_usd"] += a["spend_usd"] or 0
            o, s = a.get("outcome"), a.get("secondary")
            if not o or o["count"] is None:
                arm["outcome_pending"] = True
            else:
                arm["outcomes"] += o["count"]
                arm["report_ids"].append(o["report_id"])
            if not s or s["numerator"] is None:
                arm["sec_pending"] = True
                if s:
                    arm["report_ids"].append(s["report_id"])
            else:
                arm["sec_num"] += s["numerator"]
                arm["sec_den"] += s["denominator"]
                arm["report_ids"].append(s["report_id"])
        rows = []
        for arm in arms.values():
            cpo = arm["spend_usd"] / arm["outcomes"] if arm["outcomes"] and not arm["outcome_pending"] else None
            rate = 100 * arm["sec_num"] / arm["sec_den"] if arm["sec_den"] and not arm["sec_pending"] else None
            meets = None
            if rate is not None:
                meets = (
                    rate <= req.secondary_limit_pct + 1e-9
                    if req.secondary_operator == "<="
                    else rate >= req.secondary_limit_pct - 1e-9
                )
            rows.append(
                {
                    **{k: v for k, v in arm.items() if k not in ("ad_ids", "scope_ids")},
                    "ad_ids": sorted(arm["ad_ids"]),
                    "scope_ids": sorted(arm["scope_ids"]),
                    "spend_usd": _num(arm["spend_usd"]),
                    "cost_per_outcome": _num(cpo),
                    "secondary_rate_pct": _num(rate),
                    "meets_secondary_limit": meets,
                }
            )
        out.append({"comparison_id": comp["comparison_id"], "arms": rows})
    return out


def _ts(ms: int) -> str:
    sec = ms / 1000
    m, s_ = divmod(sec, 60)
    return f"{int(m):02d}:{s_:04.1f}".replace(".0", "") if s_ == int(s_) else f"{int(m):02d}:{s_:04.1f}"


def segment_insights(segments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Opening vs strongest CTA segment per delivery, computed from segment counts."""
    by_del: dict[str, list[dict[str, Any]]] = {}
    for s in segments:
        by_del.setdefault(s["delivery_id"], []).append(s)
    out = []
    for did, segs in by_del.items():
        segs.sort(key=lambda s: s["segment_start_ms"])
        rated = [s for s in segs if s.get("cta_clicks_per_100_starts") is not None]
        if not rated:
            continue
        opening = segs[0]
        best = max(rated, key=lambda s: (s["cta_clicks_per_100_starts"], -s["segment_start_ms"]))

        def view(s: dict[str, Any]) -> dict[str, Any]:
            return {
                "segment_report_id": s["segment_report_id"],
                "window": f"{_ts(s['segment_start_ms'])}-{_ts(s['segment_end_ms'])}",
                "playbacks_at_start": s["playbacks_at_start"],
                "playbacks_at_end": s["playbacks_at_end"],
                "cta_clicks": s["cta_clicks"],
                "cta_clicks_per_100_starts": s["cta_clicks_per_100_starts"],
            }

        out.append(
            {
                "delivery_id": did,
                "ad_id": segs[0]["ad_id"],
                "scope_id": segs[0]["scope_id"],
                "opening_segment": view(opening),
                "strongest_cta_segment": view(best),
                "opening_is_strongest": best is opening,
            }
        )
    return out


# ------------------------------------------------------------ self review
CRITIC_SYSTEM = """You are the reviewing partner at the agency. Check a draft plan against the client's
question before it is sent. The allocation and metrics are final and verified: do NOT ask to change
amounts or to fund blocked options. Review only the written parts (rationale, creative
recommendations, comparisons). List concrete gaps:
- an explicit ask in the question that is not answered (a count such as "how many ...", a
  calculation, which breakdown matters, whether a reference extract is a valid benchmark, what can go
  live today with the timestamp/image detail/copy line, a test design or whether it fits the budget,
  why two numbers disagree, what would change the plan);
- a statement that contradicts the allocations or the case-file numbers;
- credit given to one creative element when the comparison changed several things.
Return needs_revision=false when the draft already answers everything."""

# The critic runs on the other free model so its quota lanes are separate from the writer's.
CRITIC_CHAIN = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemma-4-26b-a4b-it"]

CRITIC_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {"needs_revision": {"type": "BOOLEAN"}, "gaps": {"type": "ARRAY", "items": {"type": "STRING"}}},
    "required": ["needs_revision", "gaps"],
}


def critique(req: Request, llm: GeminiClient, plan: Plan, sections: dict[str, Any]) -> dict[str, Any]:
    payload = {
        "question": req.question,
        "budget_usd": req.budget_usd,
        "secondary_limit": f"{req.secondary_metric} {req.secondary_operator} {req.secondary_limit_pct:g}%",
        "allocations": [
            {"ad_id": a.candidate.ad_id, "scope_id": a.candidate.scope_id, "amount_usd": a.amount_usd}
            for a in plan.allocations
        ],
        "unallocated_usd": plan.unallocated_usd,
        "draft": {k: sections[k] for k in ("rationale", "creative_recommendations", "comparisons")},
    }
    return llm.generate_json(
        purpose="self_review", system=CRITIC_SYSTEM, prompt=compact(payload), schema=CRITIC_SCHEMA, chain=CRITIC_CHAIN
    )


# -------------------------------------------------------------- LLM writer
WRITER_SYSTEM = """You are a senior performance-marketing strategist writing the client-facing parts of a
campaign plan. The budget allocation and all metrics were already computed by a verified solver
(see solver_plan, performance, ab_readouts): never change them, never invent numbers, and only cite
IDs that appear in the case file. Write plain, confident business English. Use "$12" style money,
"8.33%" style rates and ad IDs like ad_13. Be specific and brief.

Produce:
1. creative_recommendations (0-2 items). Include one when the request asks about creative, an
   opening, a timestamp, copy, an image, a peer idea or a test, or when a creative detail changes the
   decision. Fields: ad_variant_id (null for a brand-new idea), element (e.g. "video opening",
   "primary copy", "image", "headline", "CTA"), proposed_change, reference (exact timestamp such as
   "00:03-00:04" measured from the start of the video, an image detail, or a quoted copy line taken
   from the creative card or ad copy), reason (one sentence, cite the numbers), source_id (the ad or
   video-segment ID behind the reference). When suggesting a new opening, use
   video_segment_insights: move the strongest_cta_segment to the front, cite its window exactly as
   given and its segment_report_id, and compare its CTA clicks per 100 starts with the opening's.
   Describe what is on screen in that window using the creative card's scenes and on-screen text.
   When an ad has played_windows, cite what viewers actually saw in that window (clip_card) and give
   the window bounds. For a new creative, write a usable brief: scene, headline or
   copy, and CTA.
2. comparisons. For each completed comparison in ab_readouts that bears on the request: status
   "analyzed", the real comparison_id and arm IDs, varied (what actually changed, read from the arm
   notes), held_fixed, and finding: each arm's spend, qualifying outcomes, cost per outcome and
   secondary rate with pass/fail against the limit, what is pending, and whether it changes today's
   plan. Credit a single element only if the arm notes say everything else was held fixed; if several
   things changed, say the test cannot isolate the element. If the request asks for a test, or more
   evidence would change the decision, add ONE proposed test: status "proposed", comparison_id null,
   two short arm names, varied (one element), held_fixed (audience, placement, offer, CTA, copy,
   spend per arm as relevant), decision_rule ("Switch if ... lowers cost per <outcome> and
   <secondary> stays at or below X% after both arms settle."). Never write costs; the system adds
   them. If test_feasibility says the test does not fit, still describe it and say in the rationale
   that it should wait.
3. extra_evidence: source_id + one factual line for creatives, video segments, comparisons, peer
   ads or reference deliveries you relied on.
4. rationale: answer the client's question directly. First identify every explicit ask in the
   question (e.g. "explain why X and Y disagree", "use delivery_N as the reference", "what can go
   live today", "is the test affordable", "which breakdown matters", "what would change the plan")
   and answer EACH one with the relevant number from the case file. Lead with the decision (which
   ad where, from solver_plan), then the key numbers, then why the main alternative is blocked
   (pending report with its settle date, failed limit, ineligible scope, zero cap, missing
   requirement). When reference_deliveries are given, say whether that extract is a valid
   benchmark (same goal, audience, measurement window?) and what it shows. Mention unallocated
   money and what would change the plan. Use 3-6 sentences, at most 130 words, no bullet points.

Example of the expected tone (different case):
rationale: "Use Boston text. The video is cheaper per order but misses the uninstall limit. In
Seattle, the text ad's uninstall report arrives Jun 8, a day late for this decision. Keep the Seattle
video and try the order-ahead phone shot as its opener."
analyzed finding: "Video was cheaper at $6 per fulfilled order, but 12% uninstalls missed the 10%
limit. Text passed at 4% and cost $9 per order."
creative recommendation: {"ad_variant_id":"ad_13","element":"video opening","reference":"00:03-00:04",
"proposed_change":"Open with the phone shot and the on-screen line 'Order ahead in the app.'",
"reason":"The phone shot gives viewers a clear next step; test it up front on completed orders.",
"source_id":"video-segment_02"}
Return JSON matching the schema."""

# The writer starts on a different model than the interpreter so the two
# per-minute free-tier quotas are used in parallel.
WRITER_CHAIN = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemma-4-26b-a4b-it"]

WRITER_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "creative_recommendations": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "ad_variant_id": {"type": "STRING", "nullable": True},
                    "element": {"type": "STRING"},
                    "proposed_change": {"type": "STRING"},
                    "reference": {"type": "STRING", "nullable": True},
                    "reason": {"type": "STRING"},
                    "source_id": {"type": "STRING", "nullable": True},
                },
                "required": ["ad_variant_id", "element", "proposed_change", "reason"],
            },
        },
        "comparisons": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "status": {"type": "STRING", "enum": ["analyzed", "proposed"]},
                    "comparison_id": {"type": "STRING", "nullable": True},
                    "arms": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "varied": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "held_fixed": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "finding": {"type": "STRING", "nullable": True},
                    "decision_rule": {"type": "STRING", "nullable": True},
                },
                "required": ["status", "arms", "varied", "held_fixed"],
            },
        },
        "extra_evidence": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {"source_id": {"type": "STRING"}, "detail": {"type": "STRING"}},
                "required": ["source_id", "detail"],
            },
        },
        "rationale": {"type": "STRING"},
    },
    "required": ["creative_recommendations", "comparisons", "extra_evidence", "rationale"],
}


def plan_summary(req: Request, plan: Plan, spec: PlanSpec) -> dict[str, Any]:
    return {
        "allocations": [
            {
                "ad_id": a.candidate.ad_id,
                "scope_id": a.candidate.scope_id,
                "region": a.candidate.scope.get("region"),
                "amount_usd": a.amount_usd,
                "stopped_by": a.binding,
                "cost_per_outcome": _num(a.candidate.cost_per_outcome),
                "net_value_hist": _num(net_value(req, a.candidate, spec)),
            }
            for a in plan.allocations
        ],
        "unallocated_usd": plan.unallocated_usd,
        "blocked_or_excluded": [{"ad_id": k[0], "scope_id": k[1], "reason": v} for k, v in plan.excluded.items()],
        "scope_room_left_usd": plan.headroom,
        "fixed_option_results": [
            {
                "name": r.option.name,
                "feasible": r.feasible,
                "reasons": r.reasons,
                "projected_outcomes": r.projected_outcomes,
                "net_value": _num(r.net_value),
                "total_usd": r.total_usd,
            }
            for r in plan.option_results
        ],
        "spec": {
            "exclusions": [e.__dict__ for e in spec.exclusions],
            "min_confirmed_outcomes": spec.min_confirmed_outcomes,
            "shared_caps": [s.__dict__ for s in spec.shared_caps],
            "unit_values": spec.unit_values,
        },
    }


def llm_sections(
    req: Request,
    llm: GeminiClient,
    pack: dict[str, Any],
    plan: Plan,
    spec: PlanSpec,
    readouts: list[dict[str, Any]],
    segments: list[dict[str, Any]],
    test_numbers: dict[str, Any] | None,
    peers: list[dict[str, Any]],
    references: list[dict[str, Any]],
    feedback: list[str] | None = None,
    previous: dict[str, Any] | None = None,
) -> dict[str, Any]:
    payload = {
        **pack,
        "solver_plan": plan_summary(req, plan, spec),
        "ab_readouts": readouts,
        "video_segment_insights": segment_insights(segments),
        "video_segments": segments[:40],
        "test_feasibility": test_numbers,
        "peer_ads": peers,
        "reference_deliveries": references,
        "deliverables": {
            "creative_recommendation": spec.wants_creative_recommendation,
            "proposed_test": spec.wants_proposed_test or spec.test.requested,
            "completed_test_readout": spec.wants_completed_test_readout,
        },
    }
    prompt = "CASE FILE (JSON):\n" + compact(payload)
    purpose = "write_plan"
    if feedback:
        purpose = "revise_plan"
        prompt += (
            "\n\nYOUR PREVIOUS DRAFT (JSON):\n"
            + compact(previous or {})
            + "\n\nREVIEWER FEEDBACK - fix every gap that the case file supports. If a gap asks for "
            "something the evidence cannot support, say so briefly in the rationale instead of inventing "
            "it. When asked 'how many', answer with the qualifying outcome count of the relevant ad and "
            "scope and its report. Keep the allocation unchanged:\n- " + "\n- ".join(feedback)
        )
    return llm.generate_json(
        purpose=purpose,
        system=WRITER_SYSTEM,
        prompt=prompt,
        schema=WRITER_SCHEMA,
        chain=WRITER_CHAIN if llm.writer_chain is None else llm.writer_chain,
    )


FUND_VERBS = re.compile(r"\b(allocat\w*|fund\w*|book\w*|use|put|send|spend|commit\w*|shift|move|reserve)\b", re.I)


def decision_sentence(req: Request, plan: Plan) -> str:
    """Deterministic lead sentence stating the solver's decision."""
    if not plan.allocations:
        return f"Hold the {_usd(req.budget_usd)}: no eligible placement is supported by settled evidence today."
    parts = [f"{a.candidate.ad_id} in {_region(a.candidate.scope)} ({_usd(a.amount_usd)})" for a in plan.allocations]
    lead = "Fund " + (", ".join(parts[:-1]) + " and " + parts[-1] if len(parts) > 1 else parts[0])
    if plan.unallocated_usd > 0:
        lead += f", leaving {_usd(plan.unallocated_usd)} unallocated"
    return lead + "."


def computed_rationale(req: Request, plan: Plan) -> str:
    """Rationale built only from solver facts."""
    out = [decision_sentence(req, plan)]
    sec = req.secondary_metric.replace("_", " ")
    for a in plan.allocations[:2]:
        c = a.candidate
        bits = []
        if req.objective == "net_value" and c.outcome.count is not None:
            bits.append(f"{c.outcome.count} qualifying outcomes on {_usd(c.spend_usd)}")
        elif c.cost_per_outcome is not None:
            bits.append(f"{_usd(_num(c.cost_per_outcome))} per qualifying outcome")
        if c.secondary.rate_pct is not None:
            bits.append(f"{sec} {_num(c.secondary.rate_pct)}% against the {req.secondary_limit_pct:g}% limit")
        if bits:
            out.append(f"{c.ad_id} delivered {' with '.join(bits)}; the {a.binding.replace('_', ' ')} sets its amount.")
    funded = {(a.candidate.ad_id, a.candidate.scope_id) for a in plan.allocations}
    blocked = [(k, v) for k, v in plan.excluded.items() if k not in funded and "not eligible" not in v]
    if blocked:
        (ad, sid), why = blocked[0]
        out.append(f"{ad} in {sid} is not funded: {why}.")
    return " ".join(out)


def reconcile_rationale(req: Request, plan: Plan, text: str) -> tuple[str, list[str]]:
    """Keep LLM sentences that agree with the plan; always lead with the solver's decision."""
    funded = {a.candidate.ad_id for a in plan.allocations}
    notes = []
    kept = []
    for sent in re.split(r"(?<=[.!?])\s+", text.strip()):
        ads = set(re.findall(r"\bad_\d+\b", sent, re.I))
        ads = {a.lower() for a in ads}
        wrong = ads - funded
        if (
            wrong
            and FUND_VERBS.search(sent)
            and not re.search(
                r"\b(not|no|blocked|cannot|can't|fails?|miss|pending|"
                r"instead|rather|zero|ineligible|excluded|hold)\b",
                sent,
                re.I,
            )
        ):
            notes.append(f"dropped rationale sentence contradicting the plan: {sent[:80]}")
            continue
        if (
            not plan.allocations
            and FUND_VERBS.search(sent)
            and re.search(r"\$\d", sent)
            and not re.search(r"\b(not|no|hold|cannot|unallocated|later|once|if|would)\b", sent, re.I)
        ):
            notes.append(f"dropped rationale sentence implying spend: {sent[:80]}")
            continue
        kept.append(sent)
    if notes:  # the draft contradicted the solver: fall back to the computed explanation
        return computed_rationale(req, plan), notes
    body = " ".join(kept[:6]).strip()
    lead = decision_sentence(req, plan)
    if body and all(a in body for a in funded) and plan.allocations:
        return body, notes
    return (lead + (" " + body if body else "")).strip(), notes


def verify_llm_sections(
    draft: dict[str, Any],
    tb: Toolbox,
    readouts: list[dict[str, Any]],
    test_numbers: dict[str, Any] | None,
    plan: Plan | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Keep only grounded items; attach computed test numbers."""
    notes: list[str] = []
    known_ads = set(tb.ds.ads)
    known_ids = (
        known_ads
        | set(tb.ds.deliveries)
        | {s["segment_report_id"] for s in tb.ds.tables["segments"]}
        | {r["report_id"] for r in tb.ds.tables["outcomes"]}
        | {r["report_id"] for r in tb.ds.tables["secondary"]}
        | set(tb.ds.ab_tests)
        | {r["limit_id"] for r in tb.ds.tables["limits"]}
        | set(tb.ds.scopes)
        | {tb.req.case_id}
    )
    arms_by_comp = {r["comparison_id"]: {a["arm_id"] for a in r["arms"]} for r in readouts}

    recs = []
    for r in draft.get("creative_recommendations") or []:
        if r.get("ad_variant_id") and r["ad_variant_id"] not in known_ads:
            notes.append(f"dropped creative rec for unknown ad {r['ad_variant_id']}")
            continue
        if r.get("source_id") and r["source_id"] not in known_ids:
            notes.append(f"cleared unknown source {r['source_id']}")
            r["source_id"] = None
        recs.append({k: v for k, v in r.items() if v is not None or k == "ad_variant_id"})

    comps = []
    proposed_seen = False
    for c in draft.get("comparisons") or []:
        if c["status"] == "analyzed":
            cid = c.get("comparison_id")
            if cid not in arms_by_comp:
                notes.append(f"dropped analyzed comparison with unknown id {cid}")
                continue
            c["arms"] = [a for a in c["arms"] if a in arms_by_comp[cid]] or sorted(arms_by_comp[cid])
            c.pop("decision_rule", None)
        else:
            c["comparison_id"] = None
            c.pop("finding", None) if not c.get("finding") else None
            if test_numbers and not proposed_seen:
                c.update(test_numbers)
            proposed_seen = True
        comps.append({k: v for k, v in c.items() if v is not None or k == "comparison_id"})
    if test_numbers and not proposed_seen:
        notes.append("request priced a test but the draft proposed none; added a minimal design")
        comps.append(
            {
                "status": "proposed",
                "comparison_id": None,
                "arms": ["current creative", "edited creative"],
                "varied": [
                    tb.req.question.split("‘")[1].split("’")[0] if "‘" in tb.req.question else "one creative element"
                ],
                "held_fixed": ["audience", "placement", "offer", "CTA", "spend per arm"],
                "decision_rule": f"Switch if the edit lowers cost per {tb.req.success_event.replace('_', ' ')} and "
                f"{tb.req.secondary_metric} stays {tb.req.secondary_operator} "
                f"{tb.req.secondary_limit_pct:g}% after both arms settle.",
                **test_numbers,
            }
        )

    extra = [e for e in draft.get("extra_evidence") or [] if e.get("source_id") in known_ids]
    if len(extra) != len(draft.get("extra_evidence") or []):
        notes.append("dropped evidence refs with unknown IDs")
    rationale = (draft.get("rationale") or "").strip()
    rationale = re.sub(r"\bthe solver('s)?\b", lambda m: "the plan" + ("'s" if m.group(1) else ""), rationale)
    rationale = re.sub(r"\bsolver\b", "plan", rationale)
    if plan is not None:
        rationale, rnotes = reconcile_rationale(tb.req, plan, rationale)
        notes += rnotes
    return {
        "creative_recommendations": recs,
        "comparisons": comps,
        "extra_evidence": extra,
        "rationale": rationale,
    }, notes


def fallback_sections(
    req: Request, plan: Plan, spec: PlanSpec, readouts: list[dict[str, Any]], test_numbers: dict[str, Any] | None
) -> dict[str, Any]:
    """Template text used when no model is available."""
    parts = []
    for a in plan.allocations:
        c = a.candidate
        parts.append(
            f"Fund {c.ad_id} in {_region(c.scope)} with {_usd(a.amount_usd)}"
            + (f" at {_usd(_num(c.cost_per_outcome))} per qualifying outcome" if c.cost_per_outcome else "")
            + (f", {req.secondary_metric} {_num(c.secondary.rate_pct)}%" if c.secondary.rate_pct is not None else "")
            + "."
        )
    if not plan.allocations:
        parts.append("Hold the budget: no eligible placement has settled results that pass the secondary limit.")
    if plan.unallocated_usd > 0 and plan.allocations:
        parts.append(
            f"{_usd(plan.unallocated_usd)} stays unallocated because the remaining options are capped or unsupported."
        )
    comps = []
    for r in readouts:
        arms = r["arms"]
        finding = " ".join(
            f"{a['arm_id']} ({', '.join(a['ad_ids'])}) spent {_usd(a['spend_usd'])} for {a['outcomes']} outcomes"
            + (
                f", {req.secondary_metric} {a['secondary_rate_pct']}%"
                if a["secondary_rate_pct"] is not None
                else ", secondary pending"
            )
            + "."
            for a in arms
        )
        comps.append(
            {
                "status": "analyzed",
                "comparison_id": r["comparison_id"],
                "arms": [a["arm_id"] for a in arms],
                "varied": [arms[0]["changed_element"][:160]],
                "held_fixed": [arms[0]["held_fixed"][:160]],
                "finding": finding,
            }
        )
    if test_numbers:
        comps.append(
            {
                "status": "proposed",
                "comparison_id": None,
                "arms": ["current creative", "edited creative"],
                "varied": ["one creative element"],
                "held_fixed": ["audience", "placement", "offer", "CTA", "spend per arm"],
                "decision_rule": f"Switch if the edit lowers cost per outcome and {req.secondary_metric} stays "
                f"{req.secondary_operator} {req.secondary_limit_pct:g}%.",
                **test_numbers,
            }
        )
    return {"creative_recommendations": [], "comparisons": comps, "extra_evidence": [], "rationale": " ".join(parts)}
