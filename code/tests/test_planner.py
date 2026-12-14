"""Unit tests for the allocation solvers on synthetic placements: python3 -m unittest discover -s code/tests"""

import unittest

from helpers import candidate, request

from campaign_agent.planner import build_plan, efficiency, rank
from campaign_agent.spec import BookingOption, Exclusion, OptionLine, PlanSpec, SharedCap


def funded(plan):
    return [(a.candidate.ad_id, a.candidate.scope_id, a.amount_usd, a.binding) for a in plan.allocations]


class TestRanking(unittest.TestCase):
    def test_cheapest_cost_per_outcome_first(self):
        req = request()
        cheap, dear = candidate("ad_1", "s1", spend=100, outcomes=20), candidate("ad_2", "s1", spend=100, outcomes=5)
        self.assertEqual([c.ad_id for c in rank(req, [dear, cheap])], ["ad_1", "ad_2"])

    def test_blocked_placements_are_not_ranked(self):
        req = request()
        cands = [
            candidate("ad_1", "s1", eligible=False),
            candidate("ad_2", "s1", secondary_ok=False),
            candidate("ad_3", "s1", secondary_pending=True),
            candidate("ad_4", "s1", outcomes=None),
            candidate("ad_5", "s1"),
        ]
        self.assertEqual([c.ad_id for c in rank(req, cands)], ["ad_5"])

    def test_net_value_uses_value_minus_incentive(self):
        req = request(objective="net_value", outcome_value_usd=12.0, incentive_cost_usd=2.0)
        c = candidate("ad_1", "s1", spend=50, outcomes=10)
        self.assertAlmostEqual(efficiency(req, c), (10 * (12 - 2) - 50) / 50)

    def test_negative_net_value_is_blocked(self):
        req = request(objective="net_value", outcome_value_usd=3.0)
        plan = build_plan(req, [candidate("ad_1", "s1", spend=100, outcomes=10)])
        self.assertEqual(plan.allocations, [])
        self.assertEqual(plan.excluded[("ad_1", "s1")], "non-positive net value")


class TestGreedy(unittest.TestCase):
    def test_whole_budget_goes_to_best_placement(self):
        plan = build_plan(request(budget_usd=80), [candidate("ad_1", "s1")])
        self.assertEqual(funded(plan), [("ad_1", "s1", 80.0, "budget")])
        self.assertEqual(plan.unallocated_usd, 0)

    def test_scope_cap_spills_to_next_placement(self):
        cands = [candidate("ad_1", "s1", outcomes=20, cap=30), candidate("ad_2", "s2", outcomes=10)]
        plan = build_plan(request(budget_usd=100), cands)
        self.assertEqual(funded(plan), [("ad_1", "s1", 30.0, "scope_cap"), ("ad_2", "s2", 70.0, "budget")])

    def test_scope_cap_is_shared_by_ads_in_the_scope(self):
        cands = [candidate("ad_1", "s1", outcomes=20, cap=50), candidate("ad_2", "s1", outcomes=10, cap=50)]
        plan = build_plan(request(budget_usd=100), cands)
        self.assertEqual(sum(a.amount_usd for a in plan.allocations), 50)
        self.assertEqual(plan.unallocated_usd, 50)
        self.assertEqual(plan.headroom["s1"], 0)

    def test_ad_limit_binds(self):
        plan = build_plan(request(budget_usd=100), [candidate("ad_1", "s1", ad_limit=40)])
        self.assertEqual(funded(plan), [("ad_1", "s1", 40.0, "ad_limit")])
        self.assertEqual(plan.unallocated_usd, 60)

    def test_remaining_capacity_converts_to_dollars(self):
        # 10 outcomes on $100 -> $10 per outcome; 3 outcomes of capacity -> $30
        plan = build_plan(request(budget_usd=100), [candidate("ad_1", "s1", ad_limit=90, capacity=3)])
        self.assertEqual(funded(plan), [("ad_1", "s1", 30.0, "capacity")])

    def test_shared_cap_across_ads(self):
        cands = [
            candidate("ad_1", "s1", outcomes=20),
            candidate("ad_2", "s2", outcomes=15),
            candidate("ad_3", "s3", outcomes=5),
        ]
        spec = PlanSpec(shared_caps=[SharedCap(["ad_1", "ad_2"], 60)])
        plan = build_plan(request(budget_usd=100), cands, spec)
        self.assertEqual(funded(plan), [("ad_1", "s1", 60.0, "shared_cap"), ("ad_3", "s3", 40.0, "budget")])

    def test_amounts_are_whole_dollars(self):
        plan = build_plan(request(budget_usd=99.6), [candidate("ad_1", "s1")])
        self.assertEqual(funded(plan), [("ad_1", "s1", 99.0, "budget")])
        self.assertAlmostEqual(plan.unallocated_usd, 0.6)

    def test_exclusion_from_request_terms(self):
        spec = PlanSpec(exclusions=[Exclusion("ad_1", None, "creative lacks the required disclosure")])
        plan = build_plan(request(), [candidate("ad_1", "s1", outcomes=50), candidate("ad_2", "s1")], spec)
        self.assertEqual([a.candidate.ad_id for a in plan.allocations], ["ad_2"])
        self.assertEqual(plan.excluded[("ad_1", "s1")], "creative lacks the required disclosure")

    def test_minimum_confirmed_outcomes(self):
        spec = PlanSpec(min_confirmed_outcomes=8)
        plan = build_plan(request(), [candidate("ad_1", "s1", spend=10, outcomes=5), candidate("ad_2", "s1")], spec)
        self.assertEqual([a.candidate.ad_id for a in plan.allocations], ["ad_2"])

    def test_zero_budget_funds_nothing(self):
        plan = build_plan(request(budget_usd=0), [candidate("ad_1", "s1")])
        self.assertEqual((plan.allocations, plan.unallocated_usd), ([], 0))


class TestFixedOptions(unittest.TestCase):
    def option(self, ad, scope, amount, **kw):
        return BookingOption(f"{ad} block", [OptionLine(ad, scope, amount, **kw)])

    def test_best_feasible_option_is_booked_whole(self):
        cands = [candidate("ad_1", "s1", outcomes=10), candidate("ad_2", "s2", outcomes=30)]
        spec = PlanSpec(mode="fixed_options", options=[self.option("ad_1", "s1", 100), self.option("ad_2", "s2", 100)])
        plan = build_plan(request(budget_usd=100), cands, spec)
        self.assertEqual(funded(plan), [("ad_2", "s2", 100.0, "option")])

    def test_option_over_budget_or_cap_is_infeasible(self):
        cands = [candidate("ad_1", "s1", cap=50), candidate("ad_2", "s2")]
        spec = PlanSpec(mode="fixed_options", options=[self.option("ad_1", "s1", 80), self.option("ad_2", "s2", 150)])
        plan = build_plan(request(budget_usd=100), cands, spec)
        self.assertEqual(plan.allocations, [])
        self.assertEqual(plan.unallocated_usd, 100)
        reasons = {r.option.name: r.reasons for r in plan.option_results}
        self.assertIn("s1 cap $50 is below $80", reasons["ad_1 block"])
        self.assertIn("costs $150, above the $100 budget", reasons["ad_2 block"])

    def test_option_without_delivery_record(self):
        spec = PlanSpec(mode="fixed_options", options=[self.option("ad_9", "s1", 50)])
        plan = build_plan(request(), [candidate("ad_1", "s1")], spec)
        self.assertEqual(plan.option_results[0].reasons, ["ad_9 has no delivery record in s1"])

    def test_projected_secondary_must_meet_limit(self):
        opt = BookingOption(
            "block",
            [OptionLine("ad_1", "s1", 100)],
            projected_secondary_numerator=8,
            projected_secondary_denominator=100,
        )
        plan = build_plan(request(), [candidate("ad_1", "s1")], PlanSpec(mode="fixed_options", options=[opt]))
        self.assertFalse(plan.option_results[0].feasible)
        self.assertIn("misses the 5% limit", plan.option_results[0].reasons[0])

    def test_projection_floors_historical_rate(self):
        # 7 outcomes on $100, $50 block -> floor(3.5) = 3 projected outcomes
        spec = PlanSpec(mode="fixed_options", options=[self.option("ad_1", "s1", 50)])
        plan = build_plan(request(), [candidate("ad_1", "s1", outcomes=7)], spec)
        self.assertEqual(plan.option_results[0].projected_outcomes, 3)


if __name__ == "__main__":
    unittest.main()
