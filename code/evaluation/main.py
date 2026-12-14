"""Evaluator for the campaign-planning agent.

Reviews every case from evidence retrieval to the final decision and writes
``evaluation/evaluation.md`` with one verdict per case_id.

The checks re-derive facts straight from SQLite with their own queries
(not the agent's code), so a bug in the agent's metric layer shows up here
instead of being graded by itself.

    Evidence  - the trace shows the brief, scopes, performance, limits and
                creatives were retrieved; every cited record exists, belongs to
                the request's scopes where relevant, and was published by as_of.
    Reasoning - reported metrics match an independent recomputation; analyzed
                comparisons exist and were reported by as_of; test cost and
                fit arithmetic is right; creative references point at real ads.
    Decision  - allocations reconcile to the budget; every funded placement is
                eligible, inside scope caps, inside in-force ad limits, has a
                confirmed outcome and passes the secondary limit.
    Judge     - optional LLM review of rationale/deliverable coverage (--judge).
    Gold      - for sample requests, exact agreement with the worked plans.

Usage:
    python3 code/evaluation/main.py --output output.csv \
        --requests dataset/marketing_requests.csv --traces code/traces
"""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))

COLUMNS = ["case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
           "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]
REQUIRED_TOOLS = {"get_brief", "list_scopes", "query_performance", "get_ad_limits", "inspect_creative"}
TOL = 0.011


@dataclass
class CaseReview:
    case_id: str
    evidence: list[str] = field(default_factory=list)
    reasoning: list[str] = field(default_factory=list)
    decision: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    judge: dict[str, Any] | None = None
    gold: dict[str, Any] | None = None
    steps: str = ""

    @property
    def verdict(self) -> str:
        if self.evidence or self.reasoning or self.decision:
            return "FAIL"
        if self.warnings or (self.judge and self.judge.get("verdict") == "concern"):
            return "PASS with notes"
        return "PASS"


class Records:
    """Independent read-only access to the corpus."""

    def __init__(self, dataset: Path):
        self.dataset = dataset
        self.rows: dict[str, list[dict[str, Any]]] = {}
        for name, (file, table) in {
            "scopes": ("case_scopes.sqlite", "case_scopes"), "ads": ("ads.sqlite", "ads"),
            "limits": ("ad_limits.sqlite", "ad_limits"), "deliveries": ("delivery_report.sqlite", "delivery_report"),
            "outcomes": ("outcome_reports.sqlite", "outcome_reports"),
            "secondary": ("secondary_reports.sqlite", "secondary_reports"),
            "ab": ("ab_tests.sqlite", "ab_tests"), "segments": ("video_segment_metrics.sqlite", "video_segment_metrics"),
        }.items():
            con = sqlite3.connect(f"file:{dataset / file}?mode=ro", uri=True)
            con.row_factory = sqlite3.Row
            self.rows[name] = [dict(r) for r in con.execute(f'SELECT * FROM "{table}"')]
            con.close()
        self.scope = {r["scope_id"]: r for r in self.rows["scopes"]}
        self.ad = {r["ad_id"]: r for r in self.rows["ads"]}
        self.delivery = {r["delivery_id"]: r for r in self.rows["deliveries"]}
        self.dated: dict[str, str] = {}
        for t in ("outcomes", "secondary"):
            for r in self.rows[t]:
                self.dated[r["report_id"]] = r["reported_on"]
        for r in self.rows["limits"]:
            self.dated[r["limit_id"]] = r["reported_on"]
        for r in self.rows["segments"]:
            self.dated[r["segment_report_id"]] = r["reported_on"]
        self.ab_reported: dict[str, str] = {}
        self.ab_arms: dict[str, set[str]] = defaultdict(set)
        for r in self.rows["ab"]:
            self.ab_reported[r["comparison_id"]] = max(self.ab_reported.get(r["comparison_id"], ""), r["reported_on"])
            self.ab_arms[r["comparison_id"]].add(r["arm_id"])
        self.by_scope: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for d in self.rows["deliveries"]:
            self.by_scope[d["scope_id"]].append(d)
        self.out_by_del: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in self.rows["outcomes"]:
            self.out_by_del[r["delivery_id"]].append(r)
        self.sec_by_del: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in self.rows["secondary"]:
            self.sec_by_del[r["delivery_id"]].append(r)

    def known(self, sid: str) -> bool:
        return (sid in self.scope or sid in self.ad or sid in self.delivery or sid in self.dated
                or sid in self.ab_reported)

    def pair_metrics(self, req: dict[str, str], ad_id: str, scope_id: str) -> dict[str, Any]:
        """Independent recomputation of one (ad, scope) pair."""
        dels = [d for d in self.by_scope[scope_id] if d["ad_id"] == ad_id and d["delivery_date"] <= req["as_of"]]
        spend = sum(d["spend_usd"] for d in dels)
        out_counts, sec_n, sec_d, o_ok, s_ok = 0, 0, 0, bool(dels), bool(dels)
        for d in dels:
            outs = sorted((r for r in self.out_by_del[d["delivery_id"]]
                           if r["event"] == req["success_event"] and r["reported_on"] <= req["as_of"]
                           and "operational dashboard" not in (r["measurement_definition"] or "").lower()),
                          key=lambda r: (r["reported_on"], r["report_id"]))
            if not outs or outs[-1]["count"] is None:
                o_ok = False
            else:
                out_counts += outs[-1]["count"]
            secs = sorted((r for r in self.sec_by_del[d["delivery_id"]]
                           if r["metric"] == req["secondary_metric"] and r["reported_on"] <= req["as_of"]),
                          key=lambda r: (r["reported_on"], r["report_id"]))
            if not secs or secs[-1]["numerator"] is None or not secs[-1]["denominator"]:
                s_ok = False
            else:
                sec_n += secs[-1]["numerator"]
                sec_d += secs[-1]["denominator"]
        rate = 100 * sec_n / sec_d if s_ok and sec_d else None
        lim = float(req["secondary_limit_pct"])
        meets = None if rate is None else (rate <= lim + 1e-9 if req["secondary_operator"] == "<=" else rate >= lim - 1e-9)
        return {"spend": spend, "outcomes": out_counts if o_ok else None, "rate": rate, "meets": meets}

    def active_limit(self, scope_id: str, ad_id: str, as_of: str) -> dict[str, Any] | None:
        rows = [r for r in self.rows["limits"] if r["scope_id"] == scope_id and r["ad_id"] == ad_id
                and r["reported_on"] <= as_of and r["effective_on"] <= as_of]
        return max(rows, key=lambda r: (r["effective_on"], r["reported_on"], r["limit_id"])) if rows else None


def _parse_json(review: CaseReview, row: dict[str, str], col: str) -> list[dict[str, Any]]:
    try:
        val = json.loads(row[col])
    except (json.JSONDecodeError, TypeError):
        review.reasoning.append(f"{col} is not valid JSON")
        return []
    if not isinstance(val, list) or not all(isinstance(x, dict) for x in val):
        review.reasoning.append(f"{col} is not an array of objects")
        return []
    return val


def review_case(rec: Records, req: dict[str, str], row: dict[str, str], trace: dict[str, Any] | None) -> CaseReview:
    rv = CaseReview(req["case_id"])
    as_of = req["as_of"]
    budget = float(req["budget_usd"] or 0)
    case_scopes = {s["scope_id"] for s in rec.rows["scopes"] if s["case_id"] == req["case_id"]}

    allocs = _parse_json(rv, row, "allocations_json")
    metrics = _parse_json(rv, row, "decision_metrics_json")
    creatives = _parse_json(rv, row, "creative_recommendations_json")
    comps = _parse_json(rv, row, "comparisons_json")
    refs = _parse_json(rv, row, "evidence_refs_json")

    # ---------------- evidence
    if trace is None:
        rv.evidence.append("no agent trace for this case")
    else:
        called = {s["name"] for s in trace.get("steps", []) if s.get("kind") == "tool"}
        missing = REQUIRED_TOOLS - called
        if missing:
            rv.evidence.append(f"trace is missing tool calls: {sorted(missing)}")
        llm_steps = [s["name"] for s in trace.get("steps", []) if s.get("kind") == "llm"]
        rv.steps = " → ".join(dict.fromkeys(s["name"] for s in trace.get("steps", [])))
        if not llm_steps:
            rv.warnings.append("no model step recorded (deterministic fallback)")
        for n in trace.get("interpreter_notes", []) + trace.get("writer_notes", []):
            if "failed" in n or "unavailable" in n:
                rv.warnings.append(n)
    cited = [r.get("source_id") for r in refs]
    if req["case_id"] not in cited:
        rv.warnings.append("request itself is not cited")
    for sid in cited:
        if sid == req["case_id"]:
            continue
        if not sid or not rec.known(sid):
            rv.evidence.append(f"cites unknown source {sid}")
            continue
        if sid in rec.dated and rec.dated[sid] > as_of:
            rv.evidence.append(f"cites {sid} published {rec.dated[sid]}, after the {as_of} cutoff")
        if sid in rec.ab_reported and rec.ab_reported[sid] > as_of:
            rv.evidence.append(f"cites comparison {sid} reported after the cutoff")
        if sid in rec.delivery and rec.delivery[sid]["delivery_date"] > as_of:
            rv.evidence.append(f"cites delivery {sid} that ran after the cutoff")
    for a in allocs:
        if a.get("scope", {}).get("scope_id") not in cited:
            rv.warnings.append(f"funded scope {a.get('scope', {}).get('scope_id')} not cited")

    # ---------------- decision
    total = 0.0
    per_scope: Counter[str] = Counter()
    per_pair: Counter[tuple[str, str]] = Counter()
    for a in allocs:
        ad, sid, amt = a.get("ad_variant_id"), a.get("scope", {}).get("scope_id"), a.get("allocation_usd")
        if not isinstance(amt, (int, float)) or amt < 0:
            rv.decision.append(f"bad amount {amt!r} for {ad}@{sid}")
            continue
        total += amt
        per_scope[sid] += amt
        per_pair[(ad, sid)] += amt
        scope = rec.scope.get(sid)
        if sid not in case_scopes or scope is None:
            rv.decision.append(f"{sid} is not a scope of this request")
            continue
        if not scope["eligible"]:
            rv.decision.append(f"{ad}@{sid}: scope is not eligible")
        if ad not in rec.ad or rec.ad[ad]["campaign_id"] != req["campaign_id"] or rec.ad[ad]["ad_source"] != "campaign":
            rv.decision.append(f"{ad} is not a client ad of {req['campaign_id']}")
        m = rec.pair_metrics(req, ad, sid)
        if m["outcomes"] is None or m["outcomes"] == 0:
            rv.decision.append(f"{ad}@{sid}: funded without a confirmed qualifying outcome at cutoff")
        if m["meets"] is not True:
            rv.decision.append(f"{ad}@{sid}: secondary limit not established as met (rate={m['rate']})")
    for (ad, sid), amt in per_pair.items():
        lim = rec.active_limit(sid, ad, as_of)
        if lim and amt > lim["max_spend_usd"] + TOL:
            rv.decision.append(f"{ad}@{sid}: ${amt:g} exceeds {lim['limit_id']} (${lim['max_spend_usd']:g})")
    for sid, amt in per_scope.items():
        cap = rec.scope.get(sid, {}).get("max_spend_usd")
        if cap is not None and amt > cap + TOL:
            rv.decision.append(f"{sid}: ${amt:g} exceeds the scope cap ${cap:g}")
    try:
        unalloc = float(row["unallocated_budget_usd"])
    except ValueError:
        unalloc = float("nan")
        rv.decision.append("unallocated_budget_usd is not a number")
    if total > budget + TOL:
        rv.decision.append(f"allocations ${total:g} exceed the ${budget:g} budget")
    if abs(total + unalloc - budget) > TOL:
        rv.decision.append(f"allocations ${total:g} + unallocated ${unalloc:g} != budget ${budget:g}")

    # ---------------- reasoning
    for m in metrics:
        ad, sid = m.get("ad_variant_id"), m.get("scope", {}).get("scope_id")
        if sid not in case_scopes:
            rv.reasoning.append(f"metric row for {ad}@{sid} is outside the request's scopes")
            continue
        ind = rec.pair_metrics(req, ad, sid)
        prim, sec = m.get("primary", {}), m.get("secondary", {})
        if req["objective"] == "cost_per_outcome" and prim.get("status") == "confirmed":
            if not ind["outcomes"]:
                rv.reasoning.append(f"{ad}@{sid}: reported confirmed cost but outcomes are not confirmed")
            elif abs(prim.get("value", 0) - ind["spend"] / ind["outcomes"]) > TOL:
                rv.reasoning.append(f"{ad}@{sid}: cost per outcome {prim.get('value')} != "
                                    f"{ind['spend'] / ind['outcomes']:.2f} recomputed")
        if req["objective"] == "max_confirmed_outcomes" and prim.get("status") == "confirmed" \
                and prim.get("value") != ind["outcomes"]:
            rv.reasoning.append(f"{ad}@{sid}: outcome count {prim.get('value')} != {ind['outcomes']} recomputed")
        if sec.get("status") == "confirmed":
            if ind["rate"] is None or abs(sec.get("value", -1) - ind["rate"]) > TOL:
                rv.reasoning.append(f"{ad}@{sid}: secondary {sec.get('value')} != {ind['rate']} recomputed")
            if sec.get("meets_limit") != ind["meets"]:
                rv.reasoning.append(f"{ad}@{sid}: meets_limit {sec.get('meets_limit')} != {ind['meets']}")
        elif sec.get("meets_limit") is not None:
            rv.reasoning.append(f"{ad}@{sid}: non-confirmed secondary carries meets_limit={sec.get('meets_limit')}")
    funded_pairs = set(per_pair)
    reported_pairs = {(m.get("ad_variant_id"), m.get("scope", {}).get("scope_id")) for m in metrics}
    if funded_pairs - reported_pairs:
        rv.reasoning.append(f"funded pairs without metrics: {sorted(funded_pairs - reported_pairs)}")

    for c in comps:
        if c.get("status") == "analyzed":
            cid = c.get("comparison_id")
            if cid not in rec.ab_reported:
                rv.reasoning.append(f"analyzed comparison {cid} does not exist")
            elif rec.ab_reported[cid] > as_of:
                rv.reasoning.append(f"analyzed comparison {cid} was reported after the cutoff")
            elif not set(c.get("arms", [])) <= rec.ab_arms[cid]:
                rv.reasoning.append(f"{cid}: arms {c.get('arms')} are not the recorded arms")
            if not c.get("finding"):
                rv.reasoning.append(f"{cid}: analyzed comparison has no finding")
        elif c.get("status") == "proposed":
            for k in ("arms", "varied", "held_fixed"):
                if not c.get(k):
                    rv.reasoning.append(f"proposed test lacks {k}")
            if not c.get("decision_rule"):
                rv.reasoning.append("proposed test lacks a decision rule")
            if "estimated_cost_usd" in c:
                avail = c.get("available_for_test_usd")
                if avail is not None and abs(avail - unalloc) > TOL:
                    rv.reasoning.append(f"test budget {avail} != unallocated {unalloc}")
                if avail is not None and c.get("fits_budget") != (avail + 1e-9 >= c["estimated_cost_usd"]):
                    rv.reasoning.append("fits_budget contradicts the cost estimate")
        else:
            rv.reasoning.append(f"comparison with unknown status {c.get('status')}")
    for cr in creatives:
        ad = cr.get("ad_variant_id")
        if ad is not None and ad not in rec.ad:
            rv.reasoning.append(f"creative recommendation for unknown ad {ad}")
        if not cr.get("element") or not cr.get("proposed_change"):
            rv.reasoning.append("creative recommendation lacks element or proposed change")
    if not (row.get("rationale") or "").strip():
        rv.reasoning.append("empty rationale")
    q = req["question"].lower()
    if any(k in q for k in ("propose", "design a test", "a/b test", "follow-up")) and \
            not any(c.get("status") == "proposed" for c in comps):
        rv.warnings.append("request asks for a test but none is proposed")
    if ("timestamp" in q or "peer creative" in q) and not creatives:
        rv.warnings.append("request asks about creative detail but no creative recommendation was made")
    return rv


# ------------------------------------------------------------------- gold
def compare_gold(rv: CaseReview, row: dict[str, str], gold: dict[str, str]) -> None:
    def pairs(js: str) -> set[tuple[str, str, float]]:
        return {(a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"])) for a in json.loads(js)}
    mine, ref = pairs(row["allocations_json"]), pairs(gold["allocations_json"])
    gm = {(m["ad_variant_id"], m["scope"]["scope_id"]): m for m in json.loads(gold["decision_metrics_json"])}
    om = {(m["ad_variant_id"], m["scope"]["scope_id"]): m for m in json.loads(row["decision_metrics_json"])}
    matched = sum(1 for k, g in gm.items() if k in om
                  and om[k]["primary"].get("status") == g["primary"].get("status")
                  and om[k]["secondary"].get("status") == g["secondary"].get("status")
                  and (g["primary"].get("value") is None or abs((om[k]["primary"].get("value") or 0) - g["primary"]["value"]) <= TOL)
                  and (g["secondary"].get("value") is None or abs((om[k]["secondary"].get("value") or 0) - g["secondary"]["value"]) <= TOL))
    g_cmp = Counter(c["status"] for c in json.loads(gold["comparisons_json"]))
    o_cmp = Counter(c["status"] for c in json.loads(row["comparisons_json"]))
    rv.gold = {
        "allocation_exact": mine == ref,
        "unallocated_exact": abs(float(row["unallocated_budget_usd"]) - float(gold["unallocated_budget_usd"])) <= TOL,
        "metric_rows_matched": f"{matched}/{len(gm)}",
        "comparison_types": f"ours {dict(o_cmp)} vs worked {dict(g_cmp)}",
        "creative_recs": f"ours {len(json.loads(row['creative_recommendations_json']))} vs worked "
                         f"{len(json.loads(gold['creative_recommendations_json']))}",
    }
    if mine != ref:
        rv.warnings.append(f"allocation differs from worked plan: ours {sorted(mine)} vs {sorted(ref)}")


# ------------------------------------------------------------------ judge
JUDGE_SYSTEM = """You audit a campaign plan written by another agent. Given the client request and the
plan (allocations, metrics, creative recommendations, comparisons, rationale), answer:
1. covers_request: does the plan answer every explicit ask in the question (e.g. a calculation,
   a test proposal, a creative citation, an explanation of a blocked option)?
2. rationale_consistent: does the rationale agree with the allocations and metrics?
3. claims_supported: are creative claims and comparison findings supported by the cited evidence,
   with credit given to a specific element only when the comparison isolates it?
Return verdict "ok" or "concern" and a one-sentence note naming the main gap if any."""

JUDGE_SCHEMA = {"type": "OBJECT", "properties": {
    "covers_request": {"type": "BOOLEAN"}, "rationale_consistent": {"type": "BOOLEAN"},
    "claims_supported": {"type": "BOOLEAN"}, "verdict": {"type": "STRING", "enum": ["ok", "concern"]},
    "note": {"type": "STRING"}}, "required": ["covers_request", "rationale_consistent", "claims_supported",
                                              "verdict", "note"]}


def judge_case(llm: Any, req: dict[str, str], row: dict[str, str]) -> dict[str, Any]:
    payload = {"question": req["question"], "budget_usd": req["budget_usd"], "objective": req["objective"],
               "secondary": f"{req['secondary_metric']} {req['secondary_operator']} {req['secondary_limit_pct']}%",
               **{k: (json.loads(row[k]) if k.endswith("_json") else row[k]) for k in COLUMNS if k != "decision_metrics_json"}}
    return llm.generate_json(purpose="judge", system=JUDGE_SYSTEM, prompt=json.dumps(payload, ensure_ascii=False),
                             schema=JUDGE_SCHEMA)


# ------------------------------------------------------------------ report
def write_report(path: Path, reviews: list[CaseReview], header: dict[str, Any]) -> None:
    verdicts = Counter(r.verdict for r in reviews)
    lines = ["# Evaluation report", "",
             f"Run: `{header['output']}` against `{header['requests']}` ({len(reviews)} cases).", "",
             "Every case is checked in three layers, re-deriving facts from SQLite with the evaluator's own",
             "queries: **Evidence** (trace shows the brief, scopes, performance, limits and creatives were",
             "retrieved; every cited ID exists and was published by `as_of`), **Reasoning** (metrics match an",
             "independent recomputation; analyzed comparisons exist and were visible at the cutoff; test",
             "cost/fit arithmetic is right; creative recommendations point at real ads) and **Decision**",
             "(allocations reconcile to the budget; every funded placement is eligible, within scope caps",
             "and in-force ad limits, has a confirmed outcome and passes the secondary limit).",
             "", "## Summary", "",
             "| Verdict | Cases |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in sorted(verdicts.items())]
    issue_counts = Counter()
    for r in reviews:
        for layer in ("evidence", "reasoning", "decision", "warnings"):
            for msg in getattr(r, layer):
                issue_counts[(layer, msg.split(":")[0] if ":" in msg else msg[:60])] += 1
    if issue_counts:
        lines += ["", "### Most frequent findings", "", "| Layer | Finding | Cases |", "| --- | --- | --- |"]
        lines += [f"| {k[0]} | {k[1]} | {v} |" for k, v in issue_counts.most_common(15)]
    if header.get("gold"):
        g = header["gold"]
        lines += ["", "## Agreement with the worked sample plans", "",
                  f"- Allocation exact match: **{g['alloc']}/{g['n']}**",
                  f"- Unallocated budget exact match: **{g['unalloc']}/{g['n']}**",
                  f"- Decision-metric rows matching (value and status): **{g['rows']}**"]
    if header.get("judge"):
        judged = [r for r in reviews if r.judge]
        ok = sum(1 for r in judged if r.judge.get("verdict") == "ok")
        lines += ["", "## LLM judge", "",
                  f"`{header['judge']}` reviewed {len(judged)} cases for request coverage, rationale consistency and "
                  f"claim support: **{ok} ok, {len(judged) - ok} concern**. Judge notes are advisory and appear in "
                  "the Notes column; they never change a deterministic verdict."]
    lines += ["", "## Verdicts by case", "",
              "| case_id | Verdict | Evidence | Reasoning | Decision | Notes |", "| --- | --- | --- | --- | --- | --- |"]

    def cell(items: list[str]) -> str:
        return "ok" if not items else "<br>".join(i.replace("|", "/") for i in items[:4])

    for r in reviews:
        notes = list(r.warnings)
        if r.judge:
            notes.append(f"judge: {r.judge.get('verdict')} - {r.judge.get('note', '')}")
        if r.gold:
            notes.append("worked plan: " + ", ".join(f"{k}={v}" for k, v in r.gold.items()))
        lines.append(f"| {r.case_id} | **{r.verdict}** | {cell(r.evidence)} | {cell(r.reasoning)} | "
                     f"{cell(r.decision)} | {'<br>'.join(n.replace('|', '/') for n in notes[:4]) or '-'} |")
    lines += ["", "## Steps reviewed per case", "",
              "Each trace in `traces/<case_id>.json` lists the tool calls, the PlanSpec, the solver result and",
              "the writer checks. Typical sequence:", "", f"`{next((r.steps for r in reviews if r.steps), '')}`", ""]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default=str(ROOT / "dataset"))
    p.add_argument("--output", default=str(ROOT / "output.csv"))
    p.add_argument("--requests", default=str(ROOT / "dataset" / "marketing_requests.csv"))
    p.add_argument("--traces", default=str(HERE.parent / "traces"))
    p.add_argument("--gold", default=None, help="worked plans CSV (sample_output.csv) to compare against")
    p.add_argument("--report", default=str(HERE / "evaluation.md"))
    p.add_argument("--judge", action="store_true", help="add an LLM review of each plan")
    p.add_argument("--judge-sample", type=int, default=0,
                   help="judge only a seeded random sample of N cases (0 = all)")
    p.add_argument("--judge-model", default="gemini-3.1-flash-lite,gemini-3.5-flash-lite")
    p.add_argument("--json", default=str(HERE / "evaluation.json"))
    p.add_argument("--cache", default=str(HERE.parent / "cache"))
    args = p.parse_args()

    rec = Records(Path(args.dataset))
    with open(args.requests, newline="", encoding="utf-8") as fh:
        reqs = {r["case_id"]: r for r in csv.DictReader(fh)}
    with open(args.output, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        header_ok = reader.fieldnames == COLUMNS
        rows = {r["case_id"]: r for r in reader}
    gold = None
    if args.gold:
        with open(args.gold, newline="", encoding="utf-8") as fh:
            gold = {r["case_id"]: r for r in csv.DictReader(fh)}

    llm = None
    if args.judge:
        from campaign_agent.llm import GeminiClient
        llm = GeminiClient(args.judge_model.split(","), cache_dir=Path(args.cache) / "llm")
        if not llm.available:
            llm = None

    judge_ids = set(reqs)
    if args.judge_sample:
        import random
        judge_ids = set(random.Random(13).sample(sorted(reqs), min(args.judge_sample, len(reqs))))
    reviews: list[CaseReview] = []
    for cid, req in reqs.items():
        row = rows.get(cid)
        if row is None:
            rv = CaseReview(cid)
            rv.decision.append("no output row")
            reviews.append(rv)
            continue
        tpath = Path(args.traces) / f"{cid}.json"
        trace = json.loads(tpath.read_text(encoding="utf-8")) if tpath.exists() else None
        rv = review_case(rec, req, row, trace)
        if not header_ok:
            rv.reasoning.append("output header does not match the contract")
        if gold and cid in gold:
            compare_gold(rv, row, gold[cid])
        if llm is not None and cid in judge_ids:
            try:
                rv.judge = judge_case(llm, req, row)
            except Exception as exc:  # judge is advisory
                rv.warnings.append(f"judge failed: {exc}")
        reviews.append(rv)
    extra = set(rows) - set(reqs)
    header: dict[str, Any] = {"output": args.output, "requests": args.requests,
                              "judge": args.judge_model if llm else None}
    if gold:
        gr = [r for r in reviews if r.gold]
        header["gold"] = {"n": len(gr), "alloc": sum(r.gold["allocation_exact"] for r in gr),
                          "unalloc": sum(r.gold["unallocated_exact"] for r in gr),
                          "rows": f"{sum(int(r.gold['metric_rows_matched'].split('/')[0]) for r in gr)}/"
                                  f"{sum(int(r.gold['metric_rows_matched'].split('/')[1]) for r in gr)}"}
    write_report(Path(args.report), reviews, header)
    Path(args.json).write_text(json.dumps([{"case_id": r.case_id, "verdict": r.verdict, "evidence": r.evidence,
                                            "reasoning": r.reasoning, "decision": r.decision, "warnings": r.warnings,
                                            "judge": r.judge, "gold": r.gold} for r in reviews], indent=1), encoding="utf-8")
    counts = Counter(r.verdict for r in reviews)
    print(json.dumps({"cases": len(reviews), "verdicts": counts, "extra_rows": sorted(extra),
                      "header_ok": header_ok, **({"gold": header["gold"]} if gold else {})}))
    if llm is not None:
        Path(HERE / "judge_usage.json").write_text(json.dumps(llm.ledger.summary(), indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
