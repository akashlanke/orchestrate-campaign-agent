# Evaluation report

Run: `code/runs/sample_output.csv` against `dataset/sample_marketing_requests.csv` (37 cases).

Every case is checked in three layers, re-deriving facts from SQLite with the evaluator's own
queries: **Evidence** (trace shows the brief, scopes, performance, limits and creatives were
retrieved; every cited ID exists and was published by `as_of`), **Reasoning** (metrics match an
independent recomputation; analyzed comparisons exist and were visible at the cutoff; test
cost/fit arithmetic is right; creative recommendations point at real ads) and **Decision**
(allocations reconcile to the budget; every funded placement is eligible, within scope caps
and in-force ad limits, has a confirmed outcome and passes the secondary limit).

## Summary

| Verdict | Cases |
| --- | --- |
| PASS | 36 |
| PASS with notes | 1 |

### Most frequent findings

| Layer | Finding | Cases |
| --- | --- | --- |
| warnings | request asks about creative detail but no creative recommend | 1 |

## Agreement with the worked sample plans

- Allocation exact match: **37/37**
- Unallocated budget exact match: **37/37**
- Decision-metric rows matching (value and status): **270/270**

## Verdicts by case

| case_id | Verdict | Evidence | Reasoning | Decision | Notes |
| --- | --- | --- | --- | --- | --- |
| case_01 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=4/4, comparison_types=ours {'analyzed': 1, 'proposed': 1} vs worked {'analyzed': 1, 'proposed': 1}, creative_recs=ours 1 vs worked 1 |
| case_02 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=10/10, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_03 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=10/10, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_04 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=10/10, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_05 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=10/10, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_06 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_07 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_08 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=10/10, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_09 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 2 vs worked 0 |
| case_10 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_11 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_12 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_13 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_14 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=10/10, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_15 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_16 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_17 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_18 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_19 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_20 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=10/10, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_21 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_22 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_23 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=10/10, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_24 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_25 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_26 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_27 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_28 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {'proposed': 1} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_29 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_30 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {'proposed': 1} vs worked {'proposed': 1}, creative_recs=ours 0 vs worked 1 |
| case_31 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=8/8, comparison_types=ours {'proposed': 1} vs worked {}, creative_recs=ours 1 vs worked 0 |
| case_32 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=2/2, comparison_types=ours {'analyzed': 1, 'proposed': 1} vs worked {'analyzed': 1, 'proposed': 1}, creative_recs=ours 1 vs worked 1 |
| case_33 | **PASS with notes** | ok | ok | ok | request asks about creative detail but no creative recommendation was made<br>worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=1/1, comparison_types=ours {'proposed': 1} vs worked {'proposed': 1}, creative_recs=ours 0 vs worked 1 |
| case_34 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=1/1, comparison_types=ours {'proposed': 1} vs worked {'proposed': 1}, creative_recs=ours 1 vs worked 1 |
| case_35 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=2/2, comparison_types=ours {} vs worked {}, creative_recs=ours 0 vs worked 0 |
| case_636 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=2/2, comparison_types=ours {'proposed': 1} vs worked {'proposed': 1}, creative_recs=ours 0 vs worked 1 |
| case_637 | **PASS** | ok | ok | ok | worked plan: allocation_exact=True, unallocated_exact=True, metric_rows_matched=2/2, comparison_types=ours {'proposed': 1} vs worked {'proposed': 1}, creative_recs=ours 0 vs worked 1 |

## Steps reviewed per case

Each trace in `traces/<case_id>.json` lists the tool calls, the PlanSpec, the solver result and
the writer checks. Typical sequence:

`get_brief → query_performance → played_windows → inspect_creative → list_scopes → get_ad_limits → get_ab_tests → plan_spec → solver → get_video_segments → write_plan → verify_writer`

