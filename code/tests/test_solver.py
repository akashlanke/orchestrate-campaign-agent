"""Regression tests for the deterministic core: python3 -m unittest discover -s code/tests"""

import csv
import json
import sys
import unittest
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
DATASET = CODE.parent / "dataset"
sys.path.insert(0, str(CODE))

from campaign_agent.creative import CreativeInspector  # noqa: E402
from campaign_agent.data import DataStore, load_requests  # noqa: E402
from campaign_agent.interpreter import rule_spec  # noqa: E402
from campaign_agent.metrics import CONFIRMED, PENDING, build_candidates  # noqa: E402
from campaign_agent.planner import build_plan  # noqa: E402
from campaign_agent.tools import Toolbox, Trace  # noqa: E402

DS = DataStore(DATASET)
SAMPLES = {r.case_id: r for r in load_requests(DATASET / "sample_marketing_requests.csv")}
SCORED = {r.case_id: r for r in load_requests(DATASET / "marketing_requests.csv")}


def plan_for(req):
    tb = Toolbox(DS, req, CreativeInspector(DS, None, "/nonexistent/cards.json"), Trace(req.case_id))
    return build_plan(req, tb.candidates(), rule_spec(req, tb))


class TestSamples(unittest.TestCase):
    def test_allocations_match_worked_plans(self):
        with open(DATASET / "sample_output.csv", newline="", encoding="utf-8") as fh:
            gold = {r["case_id"]: r for r in csv.DictReader(fh)}
        for cid, req in SAMPLES.items():
            with self.subTest(case=cid):
                plan = plan_for(req)
                mine = sorted((a.candidate.ad_id, a.candidate.scope_id, a.amount_usd) for a in plan.allocations)
                ref = sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"]))
                             for a in json.loads(gold[cid]["allocations_json"]))
                self.assertEqual(mine, ref)
                self.assertAlmostEqual(plan.unallocated_usd, float(gold[cid]["unallocated_budget_usd"]))


class TestCutoff(unittest.TestCase):
    def test_pending_secondary_blocks_funding(self):
        req = SAMPLES["case_01"]
        c = {(c.ad_id, c.scope_id): c for c in build_candidates(DS, req)}[("ad_12", "scope_29")]
        self.assertEqual(c.outcome.status, CONFIRMED)
        self.assertEqual(c.secondary.status, PENDING)  # the 0/28 review is published after as_of
        self.assertIsNotNone(c.fundable_reason)

    def test_ad_limit_effective_on_cutoff(self):
        req = SAMPLES["case_01"]
        c = {(c.ad_id, c.scope_id): c for c in build_candidates(DS, req)}[("ad_12", "scope_110")]
        self.assertEqual(c.ad_limit["limit_id"], "ad-limit_01")


class TestRequestTerms(unittest.TestCase):
    def test_shared_cap_uses_latest_effective_term(self):
        plan = plan_for(SCORED["case_207"])
        self.assertEqual(sum(a.amount_usd for a in plan.allocations), 105)

    def test_indivisible_block_booked_whole(self):
        plan = plan_for(SCORED["case_54"])
        self.assertEqual([(a.candidate.ad_id, a.amount_usd) for a in plan.allocations], [("ad_41", 150.0)])

    def test_reservation_uses_signed_contribution_minus_incentive(self):
        plan = plan_for(SCORED["case_59"])
        best = max((r for r in plan.option_results if r.feasible), key=lambda r: r.net_value)
        self.assertEqual(best.option.lines[0].ad_id, "ad_101")
        self.assertAlmostEqual(best.net_value, 21 * (9.20 - 0.55) - 135, places=2)


if __name__ == "__main__":
    unittest.main()
