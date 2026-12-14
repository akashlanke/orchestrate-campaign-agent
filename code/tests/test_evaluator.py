"""The evaluator must catch broken plans: each test breaks one worked sample row and expects the right finding."""

import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
DATASET = CODE.parent / "dataset"
_spec = importlib.util.spec_from_file_location("evaluator", CODE / "evaluation" / "main.py")
evaluator = importlib.util.module_from_spec(_spec)
sys.modules["evaluator"] = evaluator  # dataclasses look their module up here
_spec.loader.exec_module(evaluator)
Records, review_case = evaluator.Records, evaluator.review_case

REC = Records(DATASET)
with open(DATASET / "sample_marketing_requests.csv", newline="", encoding="utf-8") as fh:
    REQS = {r["case_id"]: r for r in csv.DictReader(fh)}
with open(DATASET / "sample_output.csv", newline="", encoding="utf-8") as fh:
    GOLD = {r["case_id"]: r for r in csv.DictReader(fh)}
FULL_TRACE = {"steps": [{"kind": "tool", "name": n} for n in
                        ("get_brief", "list_scopes", "query_performance", "get_ad_limits", "inspect_creative")]
              + [{"kind": "llm", "name": "interpret"}]}
FUNDED = next(cid for cid, r in GOLD.items() if json.loads(r["allocations_json"]))


def review(row, trace=FULL_TRACE, cid=FUNDED):
    return review_case(REC, REQS[cid], row, trace)


def edit(cid=FUNDED, **cols):
    row = dict(GOLD[cid])
    for k, v in cols.items():
        row[k] = v if isinstance(v, str) else json.dumps(v)
    return row


class TestEvaluator(unittest.TestCase):
    def test_worked_plans_have_no_failures(self):
        for cid in GOLD:
            with self.subTest(case=cid):
                rv = review(GOLD[cid], cid=cid)
                self.assertEqual((rv.evidence, rv.decision, rv.reasoning), ([], [], []))

    def test_missing_trace_is_an_evidence_failure(self):
        self.assertEqual(review(GOLD[FUNDED], trace=None).evidence, ["no agent trace for this case"])

    def test_missing_tool_calls(self):
        rv = review(GOLD[FUNDED], trace={"steps": [{"kind": "tool", "name": "get_brief"}]})
        self.assertIn("trace is missing tool calls", rv.evidence[0])
        self.assertEqual(rv.verdict, "FAIL")

    def test_unknown_citation(self):
        refs = [*json.loads(GOLD[FUNDED]["evidence_refs_json"]), {"source_id": "report_does_not_exist", "detail": ""}]
        self.assertIn("cites unknown source report_does_not_exist", review(edit(evidence_refs_json=refs)).evidence)

    def test_overspend_breaks_reconciliation(self):
        allocs = json.loads(GOLD[FUNDED]["allocations_json"])
        allocs[0]["allocation_usd"] += 10_000
        rv = review(edit(allocations_json=allocs))
        self.assertTrue(any("exceed" in d for d in rv.decision), rv.decision)
        self.assertTrue(any("!= budget" in d for d in rv.decision), rv.decision)

    def test_wrong_unallocated_amount(self):
        unalloc = float(GOLD[FUNDED]["unallocated_budget_usd"]) + 5
        rv = review(edit(unallocated_budget_usd=f"{unalloc}"))
        self.assertTrue(any("!= budget" in d for d in rv.decision), rv.decision)

    def test_funding_outside_the_request_scopes(self):
        allocs = json.loads(GOLD[FUNDED]["allocations_json"])
        allocs[0]["scope"]["scope_id"] = "scope_not_in_this_case"
        rv = review(edit(allocations_json=allocs))
        self.assertIn("scope_not_in_this_case is not a scope of this request", rv.decision)

    def test_wrong_metric_value_is_a_reasoning_failure(self):
        metrics = json.loads(GOLD[FUNDED]["decision_metrics_json"])
        row = next(m for m in metrics if m["secondary"].get("status") == "confirmed")
        row["secondary"]["value"] += 1
        rv = review(edit(decision_metrics_json=metrics))
        self.assertTrue(any("recomputed" in r for r in rv.reasoning), rv.reasoning)

    def test_invalid_json_column(self):
        self.assertIn("comparisons_json is not valid JSON", review(edit(comparisons_json="{oops")).reasoning)

    def test_empty_rationale(self):
        self.assertIn("empty rationale", review(edit(rationale="  ")).reasoning)


if __name__ == "__main__":
    unittest.main()
