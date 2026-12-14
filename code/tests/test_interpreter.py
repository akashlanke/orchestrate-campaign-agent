"""Unit tests for the rule reader and the grounding of model-read terms."""

import unittest

from helpers import request

from campaign_agent.interpreter import ground_llm_spec, merge, rule_spec
from campaign_agent.spec import BookingOption, Exclusion, OptionLine, PlanSpec, SharedCap


class StubToolbox:
    """Just the Toolbox calls the interpreter makes, backed by fixed rows."""

    def __init__(self, req, limits=(), scopes=(), ads=("ad_1", "ad_2")):
        self.req = req
        self._limits = list(limits)
        self._scopes = list(scopes) or [{"scope_id": "s1", "region": "North", "eligible": True}]
        self._ads = list(ads)

    def get_ad_limits(self):
        return self._limits

    def list_scopes(self):
        return self._scopes

    def candidates(self):
        from helpers import candidate

        return [candidate(a, s["scope_id"]) for a in self._ads for s in self._scopes]


def read(question, **kw):
    req = request(question=question, **kw)
    return rule_spec(req, StubToolbox(req))


class TestRuleReader(unittest.TestCase):
    def test_minimum_confirmed_outcomes(self):
        self.assertEqual(read("Require at least 12 confirmed outcomes per placement.").min_confirmed_outcomes, 12)

    def test_shared_cap_takes_latest_term_effective_by_cutoff(self):
        q = (
            "A shared cap covers ad_1 and ad_2 together. The shared cap published and effective on 2026-01-10 was "
            "$80. The shared cap published and effective on 2026-02-20 is $105. The shared cap published and "
            "effective on 2026-04-01 is $300."
        )
        spec = read(q, as_of="2026-03-01")
        self.assertEqual([(c.ad_ids, c.cap_usd) for c in spec.shared_caps], [(["ad_1", "ad_2"], 105.0)])

    def test_contribution_terms_only_when_effective(self):
        q = "The contribution terms published and effective on 2026-02-01 are $9.20 per qualifying order for ad_1. "
        self.assertEqual(read(q, as_of="2026-03-01").unit_values, {"ad_1": 9.2})
        self.assertEqual(read(q, as_of="2026-01-15").unit_values, {})

    def test_test_pricing_and_slot(self):
        req = request(
            question="Propose a test slot in North using at least $40 of media per arm plus a one-time $15 setup fee."
        )
        spec = rule_spec(req, StubToolbox(req))
        self.assertTrue(spec.test.requested)
        self.assertEqual((spec.test.per_arm_usd, spec.test.fixed_fee_usd, spec.test.slot_scope_id), (40, 15, "s1"))
        self.assertTrue(spec.wants_proposed_test)

    def test_indivisible_block_from_limit_note(self):
        req = request(question="Book one complete block only.")
        limits = [
            {
                "limit_id": "lim_1",
                "ad_id": "ad_1",
                "scope_id": "s1",
                "max_spend_usd": 150,
                "effective_at_cutoff": True,
                "reason": "Indivisible $150 booking. Contribution is $9.20.",
            },
            {
                "limit_id": "lim_2",
                "ad_id": "ad_2",
                "scope_id": "s1",
                "max_spend_usd": 90,
                "effective_at_cutoff": False,
                "reason": "Indivisible $90 booking.",
            },
        ]
        spec = rule_spec(req, StubToolbox(req, limits=limits))
        self.assertEqual(spec.mode, "fixed_options")
        self.assertEqual([(o.lines[0].ad_id, o.lines[0].amount_usd) for o in spec.options], [("ad_1", 150.0)])
        self.assertEqual(spec.unit_values, {"ad_1": 9.2})

    def test_intents(self):
        spec = read("Which opening shot should the next edit change?")
        self.assertTrue(spec.wants_creative_recommendation)
        self.assertFalse(spec.wants_completed_test_readout)


class TestGrounding(unittest.TestCase):
    def test_drops_terms_not_stated_in_request(self):
        req = request(question="Allocate the budget.")
        spec = PlanSpec(
            unit_values={"ad_1": 50.0},
            shared_caps=[SharedCap(["ad_1", "ad_2"], 70)],
            min_confirmed_outcomes=5,
            exclusions=[Exclusion("ad_1", None, "looks weak")],
            mode="fixed_options",
            options=[BookingOption("x", [OptionLine("ad_1", "s1", 100)])],
        )
        notes = ground_llm_spec(spec, StubToolbox(req))
        self.assertEqual(
            (spec.unit_values, spec.shared_caps, spec.min_confirmed_outcomes, spec.exclusions), ({}, [], None, [])
        )
        self.assertEqual((spec.mode, spec.options), ("greedy", []))
        self.assertEqual(len(notes), 5)

    def test_keeps_exclusion_backed_by_a_requirement(self):
        req = request(question="The client must only use approved creatives with the legal line.")
        spec = PlanSpec(exclusions=[Exclusion("ad_1", None, "missing the required legal line")])
        ground_llm_spec(spec, StubToolbox(req))
        self.assertEqual(len(spec.exclusions), 1)

    def test_drops_exclusion_the_solver_already_handles(self):
        req = request(question="The client must only use approved creatives.")
        spec = PlanSpec(exclusions=[Exclusion("ad_1", None, "secondary metric is pending")])
        ground_llm_spec(spec, StubToolbox(req))
        self.assertEqual(spec.exclusions, [])


class TestMerge(unittest.TestCase):
    def test_rule_numbers_override_model(self):
        req = request(question="Require at least 12 confirmed outcomes. Book one complete block only.")
        tb = StubToolbox(req)
        rules = rule_spec(req, tb)
        model = PlanSpec(min_confirmed_outcomes=10, source="llm")
        spec, notes = merge(rules, model, tb)
        self.assertEqual(spec.min_confirmed_outcomes, 12)
        # 10 is not in the request, so grounding drops it before the rule reading is applied
        self.assertEqual(notes[:2], ["dropped ungrounded minimum outcomes", "min_confirmed_outcomes llm=None rules=12"])
        self.assertEqual(spec.source, "llm+rules")

    def test_without_model_rules_are_used(self):
        req = request()
        tb = StubToolbox(req)
        rules = rule_spec(req, tb)
        spec, notes = merge(rules, None, tb)
        self.assertIs(spec, rules)
        self.assertEqual(notes, ["llm unavailable; rule reading used"])


if __name__ == "__main__":
    unittest.main()
