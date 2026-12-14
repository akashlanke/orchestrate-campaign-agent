"""PlanSpec: the structured reading of a free-text marketing request.

The question text often carries terms that change the plan: a shared cap
across two ads, a minimum evidence threshold, signed per-unit contribution,
fixed booking blocks, a creative requirement for the placement, or test
pricing. The interpreter (LLM first, rules as fallback) turns those terms into
this typed object, and the solver executes it deterministically.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class SharedCap:
    ad_ids: list[str]
    cap_usd: float
    scope_ids: list[str] = field(default_factory=list)  # empty = all scopes of the request
    source: str = ""


@dataclass
class Exclusion:
    ad_id: str
    scope_id: str | None = None
    reason: str = ""
    basis: str = "request_instruction"


@dataclass
class OptionLine:
    ad_id: str
    scope_id: str
    amount_usd: float
    projected_outcomes: float | None = None
    projected_secondary_numerator: float | None = None
    projected_secondary_denominator: float | None = None


@dataclass
class BookingOption:
    name: str
    lines: list[OptionLine]
    projected_secondary_numerator: float | None = None
    projected_secondary_denominator: float | None = None
    source: str = ""


@dataclass
class TestPlan:
    requested: bool = False
    per_arm_usd: float | None = None
    arms: int = 2
    fixed_fee_usd: float | None = None
    slot_scope_id: str | None = None
    result_needed_by: str | None = None
    delivery_days: int | None = None
    reporting_days: int | None = None
    question: str | None = None


@dataclass
class PlanSpec:
    mode: str = "greedy"  # greedy | fixed_options
    min_confirmed_outcomes: int | None = None
    unit_values: dict[str, float] = field(default_factory=dict)  # ad_id -> contribution per outcome
    incentive_already_included: bool = False
    shared_caps: list[SharedCap] = field(default_factory=list)
    exclusions: list[Exclusion] = field(default_factory=list)
    options: list[BookingOption] = field(default_factory=list)
    max_options: int = 1
    per_line_secondary_limit_pct: float | None = None
    projection_rule: str = "given"  # given | historical_rate_floor
    options_objective: str | None = None  # max_outcomes | max_net_value
    test: TestPlan = field(default_factory=TestPlan)
    reference_delivery_ids: list[str] = field(default_factory=list)
    wants_creative_recommendation: bool = False
    wants_proposed_test: bool = False
    wants_completed_test_readout: bool = False
    notes: list[str] = field(default_factory=list)
    source: str = "rules"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> PlanSpec:
        d = dict(d)

        def pick(cls_, x):
            return cls_(**{k: v for k, v in x.items() if k in cls_.__dataclass_fields__})

        d["shared_caps"] = [pick(SharedCap, x) for x in d.get("shared_caps") or [] if x.get("ad_ids")]
        d["exclusions"] = [pick(Exclusion, x) for x in d.get("exclusions") or [] if x.get("ad_id")]
        d["options"] = [
            BookingOption(
                **{
                    **{k: v for k, v in o.items() if k in BookingOption.__dataclass_fields__},
                    "lines": [pick(OptionLine, ln) for ln in o.get("lines") or []],
                }
            )
            for o in d.get("options") or []
        ]
        d["test"] = TestPlan(**(d.get("test") or {}))
        known = cls.__dataclass_fields__
        return cls(**{k: v for k, v in d.items() if k in known})
