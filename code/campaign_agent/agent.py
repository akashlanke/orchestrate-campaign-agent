"""Per-request orchestration.

request ─► tools (brief, scopes, performance, limits, creatives, A/B, segments)
        ─► interpreter (LLM + rule reader)  ─► PlanSpec
        ─► solver (deterministic)          ─► Plan
        ─► writer (LLM, verified)          ─► output row + trace
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .creative import CreativeInspector
from .data import DataStore, Request
from .interpreter import creative_digest, evidence_pack, interpret
from .llm import GeminiClient, LLMError
from .planner import build_plan
from .tools import Toolbox, Trace, compact
from .writer import (
    ab_readouts,
    allocations_json,
    critique,
    decision_metrics_json,
    evidence_refs,
    fallback_sections,
    llm_sections,
    test_feasibility,
    verify_llm_sections,
)

OUTPUT_COLUMNS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]


@dataclass
class Result:
    row: dict[str, str]
    trace: dict[str, Any]


class CampaignAgent:
    def __init__(
        self,
        ds: DataStore,
        llm: GeminiClient | None,
        inspector: CreativeInspector,
        self_review: bool = True,
        max_revisions: int = 2,
    ):
        self.ds, self.llm, self.inspector, self.self_review = ds, llm, inspector, self_review
        self.max_revisions = max_revisions

    def run(self, req: Request) -> Result:
        t0 = time.time()
        trace = Trace(req.case_id)
        tb = Toolbox(self.ds, req, self.inspector, trace)
        tb.get_brief()
        pack = evidence_pack(req, tb)
        pack["brief"] = tb.get_brief()["brief_markdown"]

        spec, interp_notes = interpret(req, tb, self.llm, pack)
        trace.log("decision", "plan_spec", {}, compact(spec.to_dict())[:3000], notes=interp_notes)

        cands = tb.candidates()
        plan = build_plan(req, cands, spec)
        trace.log(
            "decision",
            "solver",
            {"mode": spec.mode},
            compact([(a.candidate.ad_id, a.candidate.scope_id, a.amount_usd, a.binding) for a in plan.allocations]),
            unallocated=plan.unallocated_usd,
        )

        readouts = ab_readouts(req, tb)
        segments = tb.get_video_segments()
        test_numbers = test_feasibility(req, spec, plan)
        peers = (
            [
                {
                    **tb.inspect_creative(a),
                    "creative_card": creative_digest(tb.inspect_creative(a).get("creative_card")),
                }
                for a in tb.peer_ads()
            ]
            if (spec.wants_creative_recommendation or spec.reference_delivery_ids)
            else []
        )
        references = [r for d in spec.reference_delivery_ids if (r := tb.get_delivery(d))]

        sections: dict[str, Any] | None = None
        write_notes: list[str] = []
        if self.llm is not None and self.llm.available:
            try:
                draft = llm_sections(
                    req, self.llm, pack, plan, spec, readouts, segments, test_numbers, peers, references
                )
                trace.log("llm", "write_plan", {"model": self.llm.model}, compact(draft)[:3000])
                sections, write_notes = verify_llm_sections(draft, tb, readouts, test_numbers, plan)
                current = draft
                for round_no in range(1, self.max_revisions + 1 if self.self_review else 1):
                    review = critique(req, self.llm, plan, sections)
                    trace.log("llm", "self_review", {"round": round_no}, compact(review)[:1500])
                    if not (review.get("needs_revision") and review.get("gaps")):
                        break
                    revised = llm_sections(
                        req,
                        self.llm,
                        pack,
                        plan,
                        spec,
                        readouts,
                        segments,
                        test_numbers,
                        peers,
                        references,
                        feedback=review["gaps"][:6],
                        previous=current,
                    )
                    trace.log("llm", "revise_plan", {"round": round_no}, compact(revised)[:3000])
                    sections, write_notes = verify_llm_sections(revised, tb, readouts, test_numbers, plan)
                    write_notes.append(f"revised after self-review round {round_no} ({len(review['gaps'])} gaps)")
                    current = revised
            except LLMError as exc:
                write_notes.append(f"writer failed: {exc}")
        if sections is None:
            sections = fallback_sections(req, plan, spec, readouts, test_numbers)
            write_notes.append("template writer used")
        trace.log("decision", "verify_writer", {}, "ok", notes=write_notes)

        extra = list(sections["extra_evidence"])
        for c in sections["comparisons"]:
            if c.get("comparison_id"):
                extra.append({"source_id": c["comparison_id"], "detail": "Completed comparison used in the readout."})
        for r in sections["creative_recommendations"]:
            if r.get("source_id"):
                extra.append(
                    {
                        "source_id": r["source_id"],
                        "detail": f"Basis for the {r['element']} recommendation: "
                        f"{r.get('reference') or r['proposed_change']}",
                    }
                )
        row = {
            "case_id": req.case_id,
            "allocations_json": _j(allocations_json(plan)),
            "unallocated_budget_usd": _money(plan.unallocated_usd),
            "decision_metrics_json": _j(decision_metrics_json(req, cands, plan, spec)),
            "creative_recommendations_json": _j(sections["creative_recommendations"]),
            "comparisons_json": _j(sections["comparisons"]),
            "evidence_refs_json": _j(evidence_refs(req, cands, plan, spec, extra)),
            "rationale": sections["rationale"].replace("\n", " "),
        }
        trace_doc = {
            "case_id": req.case_id,
            "campaign_id": req.campaign_id,
            "as_of": req.as_of,
            "elapsed_s": round(time.time() - t0, 2),
            "spec": spec.to_dict(),
            "interpreter_notes": interp_notes,
            "writer_notes": write_notes,
            "plan": {
                "allocations": json.loads(row["allocations_json"]),
                "unallocated_usd": plan.unallocated_usd,
                "excluded": {f"{k[0]}@{k[1]}": v for k, v in plan.excluded.items()},
                "option_results": [
                    {
                        "name": r.option.name,
                        "feasible": r.feasible,
                        "reasons": r.reasons,
                        "projected_outcomes": r.projected_outcomes,
                        "net_value": r.net_value,
                    }
                    for r in plan.option_results
                ],
            },
            "steps": trace.steps,
        }
        return Result(row, trace_doc)


def _j(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def _money(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:.2f}"


def save_trace(trace: dict[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{trace['case_id']}.json").write_text(json.dumps(trace, ensure_ascii=False, indent=1), encoding="utf-8")
