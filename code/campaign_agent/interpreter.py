"""Request interpreter: free text + evidence -> PlanSpec.

The LLM reads the question, the signed limit notes and the creative cards and
returns a PlanSpec. A small rule reader extracts the numeric terms that use
fixed contract wording (shared caps, minimum evidence, signed contribution,
test pricing). The two readings are merged field by field: numbers that the
rule reader found verbatim win, semantic judgements (creative compliance,
which options exist) come from the LLM, and every disagreement is logged in
the trace so the evaluator can review it.
"""

from __future__ import annotations

import re
from typing import Any

from .data import Request
from .llm import GeminiClient, LLMError
from .spec import BookingOption, OptionLine, PlanSpec, SharedCap, TestPlan
from .tools import Toolbox, compact

MONEY = r"\$?\s?(\d+(?:,\d{3})*(?:\.\d+)?)"


def _f(x: str) -> float:
    return float(x.replace(",", ""))


# --------------------------------------------------------------------- rules
def _read_evidence_terms(req: Request, spec: PlanSpec) -> None:
    """Minimum confirmed outcomes and a shared cap stated in the question."""
    q = req.question
    m = re.search(r"Require at least (\d+) confirmed outcomes", q)
    if m:
        spec.min_confirmed_outcomes = int(m.group(1))

    m = re.search(r"shared cap covers ((?:ad_\d+(?:,? and |, )?)+) together", q)
    if m:
        ads = re.findall(r"ad_\d+", m.group(1))
        terms = re.findall(r"shared cap published and effective on (\d{4}-\d{2}-\d{2}) (?:was|is) " + MONEY, q)
        live = [(d, _f(v)) for d, v in terms if d <= req.as_of]
        if live:
            d, v = max(live)
            spec.shared_caps.append(SharedCap(ads, v, source=f"question: shared cap effective {d}"))


def _read_contribution_terms(req: Request, spec: PlanSpec) -> None:
    """Signed per-outcome contribution values that are effective at the cutoff."""
    q = req.question
    m = re.search(r"contribution terms published and effective on (\d{4}-\d{2}-\d{2}) are (.+?)\.(?:\s|$)", q)
    if m and m.group(1) <= req.as_of:
        pat = MONEY + r" per qualifying \w+ for (ad_\d+)|" + MONEY + r" for (ad_\d+)"
        for a, b, c, d in re.findall(pat, m.group(2)):
            spec.unit_values[b or d] = _f(a or c)
        if "already reflect" in q:
            spec.incentive_already_included = True


def _read_booking_blocks(req: Request, tb: Toolbox, spec: PlanSpec) -> None:
    """Indivisible blocks / reservations described in the signed limit notes."""
    q = req.question
    if "complete block" not in q and "full-budget alternatives" not in q:
        return
    spec.mode = "fixed_options"
    spec.max_options = 1
    spec.projection_rule = "historical_rate_floor"
    for lim in tb.get_ad_limits():
        if not lim["effective_at_cutoff"]:
            continue
        reason = lim["reason"]
        if not re.search(r"indivisible|full \$?\d+ booking|full-budget|full block", reason, re.I):
            continue
        # keep only the latest effective note per (scope, ad)
        spec.options = [
            o for o in spec.options if not (o.lines[0].ad_id == lim["ad_id"] and o.lines[0].scope_id == lim["scope_id"])
        ]
        spec.options.append(
            BookingOption(
                name=f"{lim['ad_id']} block in {lim['scope_id']}",
                lines=[OptionLine(lim["ad_id"], lim["scope_id"], float(lim["max_spend_usd"]))],
                source=lim["limit_id"],
            )
        )
        cm = re.search(r"[Cc]ontribution is " + MONEY, reason)
        if cm:
            spec.unit_values[lim["ad_id"]] = _f(cm.group(1))
    if "subtract the per-order incentive" in q:
        spec.incentive_already_included = False


def _read_test_terms(req: Request, tb: Toolbox, spec: PlanSpec) -> None:
    """Test pricing (per-arm media, one-time fee) and the test slot's scope."""
    q = req.question
    m = re.search(r"(?:at least|at) " + MONEY + r" of media (?:per|for each) arm", q)
    if not m:
        return
    spec.test.requested = True
    spec.test.per_arm_usd = _f(m.group(1))
    fee = re.search(r"one-time " + MONEY + r" (?:setup )?fee", q)
    if fee:
        spec.test.fixed_fee_usd = _f(fee.group(1))
    slot = re.search(r"test slot in ([A-Z][\w–\- ]+?) using", q)
    if slot:
        region = slot.group(1).strip()
        spec.test.slot_scope_id = next(
            (s["scope_id"] for s in tb.list_scopes() if s["eligible"] and s["region"] == region), None
        )


TEST_PROPOSAL_TERMS = ("propose", "test", "comparison", "a/b", "follow-up", "experiment", "rerun")
TEST_READOUT_TERMS = (
    "completed",
    "finished test",
    "a/b report",
    "readout",
    "both completed arms",
    "credits a single creative edit",
    "trial",
    "experiment delivery",
    "assigned-arm",
    "reported caption lift",
    "comparison actually",
)
CREATIVE_TERMS = (
    "creative",
    "opening",
    "timestamp",
    "copy",
    "edit",
    "still",
    "image",
    "headline",
    "peer",
    "cut",
    "shot",
    "sentence",
    "message",
    "framing",
    "idea",
)


def _read_intents(req: Request, spec: PlanSpec) -> None:
    """Which optional deliverables the request asks for."""
    q = req.question
    spec.reference_delivery_ids = re.findall(r"delivery_\d+", q)
    ql = q.lower()
    spec.wants_proposed_test = any(k in ql for k in TEST_PROPOSAL_TERMS)
    spec.wants_completed_test_readout = any(k in ql for k in TEST_READOUT_TERMS)
    spec.wants_creative_recommendation = any(k in ql for k in CREATIVE_TERMS)


def rule_spec(req: Request, tb: Toolbox) -> PlanSpec:
    """Read the numeric contract terms that use fixed wording, without a model."""
    spec = PlanSpec(source="rules")
    _read_evidence_terms(req, spec)
    _read_contribution_terms(req, spec)
    _read_booking_blocks(req, tb, spec)
    _read_test_terms(req, tb, spec)
    _read_intents(req, spec)
    return spec


# ----------------------------------------------------------------------- LLM
SYSTEM = """You are the planning analyst for a performance-marketing agency. You read one client
request plus the evidence pack and translate the request's TERMS into a machine-readable plan
specification. A deterministic solver will compute metrics and dollar amounts from your spec, so:
- Do NOT rank ads or pick winners on performance. The solver already blocks ineligible scopes,
  pending/unavailable outcomes, pending secondary metrics, and secondary-limit failures.
- DO capture constraints stated in the question or in ad-limit notes that the solver cannot see:
  shared caps across ads, minimum confirmed outcomes, signed per-unit contribution values,
  indivisible booking blocks / fixed options, creative or placement requirements, closed markets,
  test pricing, test deadlines.
- Only use terms that are published AND effective on or before the cutoff (as_of). Ignore later
  revisions and "next booking proposal" notes that are not yet effective.
- Exclusions: NEVER exclude for performance, pending reports, secondary-limit failures, ineligible
  scopes or caps (the solver already does that). Add one only when a request term or an in-force
  limit/handoff note makes an ad or ad+scope unusable (e.g. the shipped creative lacks the required visual/copy element, the creative
  names another market's store, a market is closed for this buy). Judge creative requirements
  against the creative card (what actually appears in the media) and the ad copy, not the ad's name.
  Give a concrete reason citing the detail (timestamp, image detail or copy line). Several ads can
  share one master video but play different portions: when an ad has played_windows, judge the
  requirement on that clip_card (what viewers actually saw), not on the full-video card.
- fixed_options: use mode "fixed_options" only when the request offers indivisible blocks,
  full-budget reservations or a fixed menu of booking options. List every option with its lines.
  For options whose projected counts are stated in the request, fill projected_outcomes and the
  projected secondary numerator/denominator. Otherwise leave them null and set projection_rule to
  "historical_rate_floor" when the request says to project from historical outcomes per dollar.
  max_options is how many options may be booked together.
- unit_values: ONLY when the request or an in-force limit note states a signed contribution per
  qualifying outcome for specific ads; otherwise return an empty list. Never output zeros.
- shared_caps: ONLY for a cap the request says is shared by several ads. Scope caps and single-ad
  limits are already known to the solver; do not repeat them. Set incentive_already_included=true
  when the request says the values already reflect incentives/credits; false when it says to
  subtract the per-order incentive.
- test: fill when the request prices or schedules a test (per-arm media, one-time fees, slot
  market, date by which the result is needed).
- Flags: wants_creative_recommendation / wants_proposed_test / wants_completed_test_readout say
  which deliverables the request asks for.
Return only fields defined by the schema."""

_STR = {"type": "STRING"}
_NUM = {"type": "NUMBER", "nullable": True}
SPEC_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "mode": {"type": "STRING", "enum": ["greedy", "fixed_options"]},
        "min_confirmed_outcomes": {"type": "INTEGER", "nullable": True},
        "unit_values": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {"ad_id": _STR, "value_usd": {"type": "NUMBER"}},
                "required": ["ad_id", "value_usd"],
            },
        },
        "incentive_already_included": {"type": "BOOLEAN"},
        "shared_caps": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "ad_ids": {"type": "ARRAY", "items": _STR},
                    "cap_usd": {"type": "NUMBER"},
                    "scope_ids": {"type": "ARRAY", "items": _STR},
                    "source": _STR,
                },
                "required": ["ad_ids", "cap_usd"],
            },
        },
        "exclusions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "ad_id": _STR,
                    "scope_id": {"type": "STRING", "nullable": True},
                    "basis": {
                        "type": "STRING",
                        "enum": ["creative_requirement", "market_closed", "request_instruction"],
                    },
                    "reason": _STR,
                },
                "required": ["ad_id", "basis", "reason"],
            },
        },
        "options": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "name": _STR,
                    "lines": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "ad_id": _STR,
                                "scope_id": _STR,
                                "amount_usd": {"type": "NUMBER"},
                                "projected_outcomes": _NUM,
                                "projected_secondary_numerator": _NUM,
                                "projected_secondary_denominator": _NUM,
                            },
                            "required": ["ad_id", "scope_id", "amount_usd"],
                        },
                    },
                    "projected_secondary_numerator": _NUM,
                    "projected_secondary_denominator": _NUM,
                    "source": _STR,
                },
                "required": ["name", "lines"],
            },
        },
        "max_options": {"type": "INTEGER"},
        "per_line_secondary_limit_pct": _NUM,
        "projection_rule": {"type": "STRING", "enum": ["given", "historical_rate_floor"]},
        "options_objective": {"type": "STRING", "enum": ["max_outcomes", "max_net_value"], "nullable": True},
        "test": {
            "type": "OBJECT",
            "properties": {
                "requested": {"type": "BOOLEAN"},
                "per_arm_usd": _NUM,
                "arms": {"type": "INTEGER"},
                "fixed_fee_usd": _NUM,
                "slot_scope_id": {"type": "STRING", "nullable": True},
                "result_needed_by": {"type": "STRING", "nullable": True},
                "question": {"type": "STRING", "nullable": True},
            },
        },
        "reference_delivery_ids": {"type": "ARRAY", "items": _STR},
        "wants_creative_recommendation": {"type": "BOOLEAN"},
        "wants_proposed_test": {"type": "BOOLEAN"},
        "wants_completed_test_readout": {"type": "BOOLEAN"},
        "notes": {"type": "ARRAY", "items": _STR},
    },
    "required": [
        "mode",
        "exclusions",
        "unit_values",
        "shared_caps",
        "options",
        "test",
        "wants_creative_recommendation",
        "wants_proposed_test",
        "wants_completed_test_readout",
        "notes",
    ],
}


def creative_digest(card: dict[str, Any] | None) -> dict[str, Any] | None:
    if not card:
        return None
    keep = (
        "summary",
        "opening",
        "product_first_visible",
        "people",
        "setting",
        "product_details",
        "on_screen_text",
        "notable_details",
        "cta_moments",
        "scenes",
    )
    return {k: card[k] for k in keep if card.get(k)}


def evidence_pack(req: Request, tb: Toolbox, include_media: bool = True) -> dict[str, Any]:
    ads = []
    windows = tb.played_windows()
    for ad_id in tb.ads_in_play():
        d = tb.inspect_creative(ad_id)
        entry = {
            "ad_id": ad_id,
            "ad_copy": d["ad_copy"],
            "cta": d["cta"],
            "media_path": d["media_path"],
            "creative": creative_digest(d.get("creative_card")) if include_media else None,
        }
        if windows.get(ad_id):
            entry["played_windows"] = windows[ad_id]
        ads.append(entry)
    return {
        "request": {
            "case_id": req.case_id,
            "as_of": req.as_of,
            "decision_deadline": req.decision_deadline,
            "budget_usd": req.budget_usd,
            "objective": req.objective,
            "success_event": req.success_event,
            "outcome_value_usd": req.outcome_value_usd,
            "incentive_cost_usd": req.incentive_cost_usd,
            "secondary": f"{req.secondary_metric} {req.secondary_operator} {req.secondary_limit_pct:g}%",
            "question": req.question,
        },
        "scopes": tb.list_scopes(),
        "performance": tb.performance_table(),
        "ad_limits": [{k: v for k, v in r.items()} for r in tb.get_ad_limits()],
        "ads": ads,
        "completed_comparisons": [
            {
                "comparison_id": c["comparison_id"],
                "arms": [
                    {k: a[k] for k in ("arm_id", "delivery_id", "ad_id", "scope_id", "changed_element", "held_fixed")}
                    for a in c["arms"]
                ],
            }
            for c in tb.get_ab_tests()
        ],
    }


def llm_spec(req: Request, tb: Toolbox, llm: GeminiClient, pack: dict[str, Any]) -> PlanSpec:
    out = llm.generate_json(
        purpose="interpret_request", system=SYSTEM, prompt="EVIDENCE PACK (JSON):\n" + compact(pack), schema=SPEC_SCHEMA
    )
    out["unit_values"] = {u["ad_id"]: u["value_usd"] for u in out.get("unit_values") or []}
    out["test"] = {k: v for k, v in (out.get("test") or {}).items() if k in TestPlan.__dataclass_fields__}
    spec = PlanSpec.from_dict(out)
    spec.source = "llm"
    return spec


SOLVER_KNOWN = re.compile(
    r"pending|misses|miss the|fails? the|not eligible|ineligible|secondary|"
    r"rate|cap\b|limit of|zero spend|no spend room|confirmed outcomes",
    re.I,
)
REQUIREMENT_TERMS = re.compile(
    r"requires?|must|only approved|reserved for|needs? the|cannot be used|clearance|"
    r"handoff|approval|names the other|closed|hard stop|not satisfy|only presentation",
    re.I,
)
CHOICE_TERMS = re.compile(r"block|reservation|fixed booking|booking options|cannot be prorated|options?\b", re.I)


def _numbers(text: str) -> set[float]:
    return {float(x.replace(",", "")) for x in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", text)}


def ground_llm_spec(spec: PlanSpec, tb: Toolbox) -> list[str]:
    """Drop LLM terms that are not grounded in the request or an in-force limit note."""
    notes: list[str] = []
    q = tb.req.question
    in_force = [lim for lim in tb.get_ad_limits() if lim["effective_at_cutoff"]]
    source_text = q + " " + " ".join(lim["reason"] for lim in in_force)
    nums = _numbers(source_text)
    has_requirements = bool(REQUIREMENT_TERMS.search(source_text))

    kept = []
    for e in spec.exclusions:
        if SOLVER_KNOWN.search(e.reason or "") and not REQUIREMENT_TERMS.search(e.reason or ""):
            notes.append(f"dropped solver-known exclusion {e.ad_id}@{e.scope_id}")
        elif not has_requirements:
            notes.append(f"dropped ungrounded exclusion {e.ad_id}@{e.scope_id}: no requirement in request or notes")
        else:
            kept.append(e)
    spec.exclusions = kept

    uv = {}
    for ad, v in spec.unit_values.items():
        if v and v > 0 and float(v) in nums and "contribution" in source_text.lower():
            uv[ad] = v
        else:
            notes.append(f"dropped ungrounded unit value {ad}={v}")
    spec.unit_values = uv

    if "shared" not in q.lower():
        if spec.shared_caps:
            notes.append("dropped shared caps: request names no shared cap")
        spec.shared_caps = []
    else:
        spec.shared_caps = [c for c in spec.shared_caps if len(c.ad_ids) > 1 and float(c.cap_usd) in nums]

    if spec.min_confirmed_outcomes is not None and float(spec.min_confirmed_outcomes) not in _numbers(q):
        notes.append("dropped ungrounded minimum outcomes")
        spec.min_confirmed_outcomes = None

    if spec.mode == "fixed_options":
        grounded = CHOICE_TERMS.search(q) and all(float(ln.amount_usd) in nums for o in spec.options for ln in o.lines)
        if not grounded:
            notes.append("dropped fixed options: request offers no fixed blocks or amounts are not stated")
            spec.mode, spec.options = "greedy", []
    return notes


def _valid_ids(tb: Toolbox) -> tuple[set[str], set[str]]:
    cands = tb.candidates()
    return {c.ad_id for c in cands}, {c.scope_id for c in cands}


def _cap_key(caps: list[SharedCap]) -> list[tuple[list[str], float]]:
    return [(sorted(c.ad_ids), c.cap_usd) for c in caps]


def _single_line_options(options: list[BookingOption]) -> set[tuple[str, str, float]]:
    return {(o.lines[0].ad_id, o.lines[0].scope_id, o.lines[0].amount_usd) for o in options if len(o.lines) == 1}


def _adopt_rule_numbers(spec: PlanSpec, rules: PlanSpec, notes: list[str]) -> None:
    """Numeric terms the rule reader found verbatim override the model's reading."""
    if rules.min_confirmed_outcomes is not None and spec.min_confirmed_outcomes != rules.min_confirmed_outcomes:
        notes.append(f"min_confirmed_outcomes llm={spec.min_confirmed_outcomes} rules={rules.min_confirmed_outcomes}")
        spec.min_confirmed_outcomes = rules.min_confirmed_outcomes
    if rules.shared_caps:
        if _cap_key(spec.shared_caps) != _cap_key(rules.shared_caps):
            notes.append(
                f"shared_caps llm={[(s.ad_ids, s.cap_usd) for s in spec.shared_caps]} rules="
                f"{[(s.ad_ids, s.cap_usd) for s in rules.shared_caps]}"
            )
        spec.shared_caps = rules.shared_caps
    for ad, v in rules.unit_values.items():
        if spec.unit_values.get(ad) != v:
            notes.append(f"unit_value {ad} llm={spec.unit_values.get(ad)} rules={v}")
            spec.unit_values[ad] = v
    if rules.unit_values:
        spec.incentive_already_included = rules.incentive_already_included


def _adopt_rule_structure(spec: PlanSpec, rules: PlanSpec, notes: list[str]) -> None:
    """Fixed booking options and test pricing from the rule reader win when present."""
    if rules.mode == "fixed_options":
        if spec.mode != "fixed_options" or _single_line_options(spec.options) != {
            (o.lines[0].ad_id, o.lines[0].scope_id, o.lines[0].amount_usd) for o in rules.options
        }:
            notes.append("fixed options differ between llm and rules; rules used")
        spec.mode, spec.options, spec.max_options = "fixed_options", rules.options, rules.max_options
        spec.projection_rule = rules.projection_rule
    if rules.test.per_arm_usd is not None:
        spec.test.requested = True
        spec.test.per_arm_usd = rules.test.per_arm_usd
        if rules.test.fixed_fee_usd is not None:
            spec.test.fixed_fee_usd = rules.test.fixed_fee_usd
        spec.test.slot_scope_id = rules.test.slot_scope_id or spec.test.slot_scope_id
    if spec.test.per_arm_usd is not None and not spec.test.arms:
        spec.test.arms = 2


def merge(rules: PlanSpec, llm: PlanSpec | None, tb: Toolbox) -> tuple[PlanSpec, list[str]]:
    """LLM spec with verbatim numeric terms from the rule reader; returns disagreements."""
    if llm is None:
        return rules, ["llm unavailable; rule reading used"]
    ads, scopes = _valid_ids(tb)
    spec = llm
    notes = ground_llm_spec(spec, tb)
    spec.exclusions = [e for e in spec.exclusions if e.ad_id in ads and (e.scope_id in (None, *scopes))]
    spec.options = [
        o for o in spec.options if o.lines and all(ln.ad_id in ads and ln.scope_id in scopes for ln in o.lines)
    ]
    if spec.mode == "fixed_options" and not spec.options:
        notes.append("llm asked for fixed options but none were valid; using greedy")
        spec.mode = "greedy"
    _adopt_rule_numbers(spec, rules, notes)
    _adopt_rule_structure(spec, rules, notes)
    spec.reference_delivery_ids = sorted(set(spec.reference_delivery_ids) | set(rules.reference_delivery_ids))
    spec.source = "llm+rules"
    return spec, notes


def needs_llm_reading(req: Request, tb: Toolbox) -> bool:
    """True when the request or an in-force limit note carries terms only a reader can apply.

    The grounding check keeps an LLM term only if such text exists, so for requests without
    creative/handoff requirements, shared caps, signed contribution or fixed booking options the
    interpretation call cannot change the plan and is skipped (saves ~40% of calls).
    """
    q = req.question
    notes = " ".join(lim["reason"] for lim in tb.get_ad_limits() if lim["effective_at_cutoff"])
    text = q + " " + notes
    return bool(
        REQUIREMENT_TERMS.search(text)
        or CHOICE_TERMS.search(q)
        or "shared" in q.lower()
        or "contribution" in text.lower()
        or re.search(r"at least \d+ confirmed", q)
    )


def interpret(req: Request, tb: Toolbox, llm: GeminiClient | None, pack: dict[str, Any]) -> tuple[PlanSpec, list[str]]:
    rules = rule_spec(req, tb)
    if llm is None or not llm.available:
        return rules, ["llm unavailable; rule reading used"]
    if not needs_llm_reading(req, tb):
        return rules, ["no contractual or creative terms to interpret; rule reading used (LLM call skipped)"]
    try:
        spec = llm_spec(req, tb, llm, pack)
    except LLMError as exc:
        return rules, [f"llm interpretation failed: {exc}"]
    tb.trace.log("llm", "interpret_request", {"model": llm.model}, compact(spec.to_dict())[:2000])
    return merge(rules, spec, tb)
