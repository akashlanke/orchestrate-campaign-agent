"""Small builders for synthetic requests and candidates, so solver tests do not depend on the dataset."""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))

from campaign_agent.data import Request
from campaign_agent.metrics import CONFIRMED, PENDING, Candidate, Outcome, Secondary

BASE_REQUEST = Request(
    case_id="case_t",
    campaign_id="camp_t",
    question="Allocate the budget.",
    as_of="2026-03-01",
    decision_deadline="2026-03-05",
    budget_usd=100.0,
    objective="cost_per_outcome",
    success_event="purchase",
    outcome_value_usd=None,
    incentive_cost_usd=None,
    secondary_metric="refund_rate",
    secondary_operator="<=",
    secondary_limit_pct=5.0,
)


def request(**changes: object) -> Request:
    return replace(BASE_REQUEST, **changes)


def candidate(
    ad: str,
    scope: str,
    *,
    spend: float = 100.0,
    outcomes: int | None = 10,
    cap: float | None = None,
    eligible: bool = True,
    secondary_ok: bool = True,
    secondary_pending: bool = False,
    ad_limit: float | None = None,
    capacity: int | None = None,
) -> Candidate:
    """A placement with `outcomes` confirmed results on `spend` dollars."""
    sec_status = PENDING if secondary_pending else CONFIRMED
    limit = None
    if ad_limit is not None:
        limit = {
            "limit_id": f"lim_{ad}_{scope}",
            "max_spend_usd": ad_limit,
            "reason": "test limit",
            "remaining_capacity": capacity,
        }
    return Candidate(
        ad_id=ad,
        scope={"scope_id": scope, "eligible": eligible, "max_spend_usd": cap, "region": "Testland"},
        deliveries=[],
        spend_usd=spend,
        outcome=Outcome(CONFIRMED if outcomes is not None else PENDING, outcomes, None),
        secondary=Secondary(sec_status, 1, 100, 1.0, secondary_ok if not secondary_pending else None, None),
        ad_limit=limit,
    )
