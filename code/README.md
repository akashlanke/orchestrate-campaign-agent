# Campaign Allocation Agent — HackerRank Orchestrate, December 2026

An agent that answers *"Are the campaigns working?"* for 30 client campaigns. For each
request it decides which ads to fund, where, and how much. It also recommends creative edits
and A/B tests, and it cites every record behind each number.

```
request ─► tools ─► interpreter (LLM + rules) ─► solver ─► writer (LLM) ─► critic ─► revise ─► verifier ─► row + trace
             │            │                        │              │
             │            └─ PlanSpec              └─ Plan        └─ creative recs, comparisons, rationale
             └─ brief · scopes · point-in-time performance · ad limits · creative cards (VLM) · A/B arms · video segments
```

## Design in one paragraph

LLMs are good at reading contract language and looking at creatives. Code is better at
arithmetic and time cut-offs. The agent splits the work along that line:

* **Tools** (`campaign_agent/tools.py`) pull each piece of evidence through the `as_of` cutoff
  and keep the source ID of every number. Every call is logged to the per-case trace.
* **Creative inspector** (`creative.py`) sends each image or video once to a vision-language
  model (Gemini). The result is cached as a *creative card*: opening scene, product visibility,
  on-screen text with timestamps, framing, and notable details.
* **Interpreter** (`interpreter.py`) reads the question, the signed limit notes and the
  creative cards, and outputs a typed **PlanSpec**. A PlanSpec holds:
  * shared caps
  * minimum evidence thresholds
  * signed per-unit contribution
  * indivisible booking blocks or fixed options
  * creative or placement exclusions (for example, "the slot needs the white SKU still")
  * test pricing

  A small rule reader extracts the contract numbers that use fixed wording. The merge step
  keeps those verbatim numbers and logs any disagreement with the LLM.
* **Solver** (`planner.py`) is deterministic. Greedy mode funds placements in order of
  efficiency (outcomes per dollar, or net value per dollar). Each placement is capped by the
  smallest of the remaining budget, the scope cap, any shared cap, and the ad limit in force at
  the cutoff. A placement's return per dollar stays constant and the caps are independent, so
  this fill order is optimal. Fixed-options mode projects each block and checks caps and the
  secondary limit (historical, or projected when the request gives counts). It then books the
  best feasible block whole, or none.
* **Grounding verifier** (`interpreter.ground_llm_spec`) keeps an LLM term only if the request
  or an in-force limit note states it. Numbers must appear verbatim. Exclusions must rest on a
  stated requirement, not on facts the solver already knows (pending reports, failed limits).
* **Played-window inspection.** Several ads cut different windows from one master video. For
  each delivery with segment data, the agent cuts the window that actually played with
  `ffmpeg` and inspects that clip, so creative requirements are judged on what viewers saw.
* **Writer** (`writer.py`) does two kinds of work:
  * **Computed directly:** allocations, decision metrics, evidence citations, A/B arm readouts,
    and test cost and fit.
  * **Written by the LLM:** creative recommendations, comparison findings and designs, and the
    rationale.

  Each LLM draft passes `verify_llm_sections`. That step drops unknown IDs and arms, and
  overwrites test numbers with the computed values. If the rationale contradicts the solver
  (it funds an ad the plan does not), a rationale built from the solver's facts replaces it.
* **Self-review (critic → revise).** A critic model checks every draft against the question.
  It looks for explicit asks left unanswered (a count, a calculation, the breakdown that
  matters, whether a reference extract is a valid benchmark, the go-live timestamp, a test
  design) and for contradictions with the numbers. When it finds gaps, the writer revises with
  that feedback, for up to two rounds, and each revision passes the same verifier. The
  allocation never changes. In blind pairwise comparisons, one revision beat the first draft
  99–15 (120 cases), and a second round beat one round 71–48 (127 changed cases).

### Rules the metric layer enforces

* Only reports with `reported_on <= as_of` exist. A later report for the same delivery and
  event replaces an earlier one. A signed reconciliation therefore replaces a cumulative
  snapshot, and the latest reconciliation replaces a dashboard number.
* `count = NULL` with a `settles_on` date means **pending**. Pending data cannot fund a
  placement, and the plan says when it settles.
* The primary metric uses only the request's `success_event`. Funnel events (installs, form
  submits, planning-deck credits) are context and are never counted as outcomes.
* The secondary rate is `numerator / denominator` from the latest visible review. A placement
  is funded only when that rate is confirmed **and** passes the request's operator and limit.
  The operator can be `<=` or `>=`, and a value exactly at the limit passes.
* Ad limits apply only when both published and effective by `as_of`. "Next booking" notes are
  ignored until they take effect.
* Only eligible scopes of the request can take money. Archive, peer and other-market scopes
  are evidence only.

### How comparisons are used

* **Completed A/B tests** (`ab_tests.sqlite`) are read only when they were reported by `as_of`.
  Both arms are pooled across their deliveries, and the following are computed for each arm:
  * spend
  * qualifying outcomes
  * cost per outcome
  * secondary rate and whether it meets the limit

  The writer reports both arms and states what changed. It credits a single element only when
  the arm notes say everything else was held fixed. It then says whether the result changes
  today's allocation.
* **Proposed tests** name the arms, what varies, what stays fixed, and a decision rule on the
  primary metric plus the secondary limit. When the request prices a test, the cost is
  `arms × per-arm media + fees`. The system compares that cost with the money left after the
  rollout and reports `estimated_cost_usd`, `available_for_test_usd` and `fits_budget`. Today's
  allocation never depends on a proposed test.
* **Peer ads** provide creative ideas only. Peer performance is used as a benchmark only when
  the goal, audience and measurement window match.

## Models

| Role | Default chain (first model that has quota wins) |
| --- | --- |
| Creative inspection (VLM, images and video clips) | `gemini-3.5-flash` → `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` |
| Request interpretation | `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → `gemma-4-26b-a4b-it` |
| Plan writing and revision | `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → `gemma-4-26b-a4b-it` |
| Self-review critic | `gemini-3.1-flash-lite` → `gemini-3.5-flash-lite` → `gemma-4-26b-a4b-it` |
| Evaluator judge (optional) | `gemini-3.1-flash-lite` → `gemini-3.5-flash-lite` |

The submitted run used Google AI Studio **free-tier** quotas only. The client has a per-model
rate limiter and detects daily-quota errors. It rotates across `model × API key` pairs, so
interpretation and writing draw on separate quotas. The interpretation call is **routed**: it
runs only when the request or an in-force limit note contains contractual or creative terms.
Without such terms the grounding check would discard anything the model added, so the call
could not change the plan.

## Setup

Requires Python 3.10+ and `ffmpeg`, which cuts the played window of a video. Only the standard
library is used, so there is nothing to `pip install`.

```bash
export GEMINI_API_KEY=...                  # or GEMINI_API_KEYS=key1,key2 to rotate free-tier projects
```

## Reproduce `output.csv`

From the repository root:

```bash
python3 code/main.py                                  # 500 scored requests -> ./output.csv, traces -> code/traces/
python3 code/evaluation/main.py                       # verdicts -> code/evaluation/evaluation.md
python3 code/evaluation/usage_report.py               # tokens & cost -> code/evaluation/usage_report.md
```

Useful flags:

| Flag | Effect |
| --- | --- |
| `--requests dataset/sample_marketing_requests.csv --out code/runs/sample_output.csv` | run the 37 worked samples |
| `--cases case_01 case_32` | run selected cases |
| `--offline` | no model calls: the rule reader and template writer only (the allocation is unchanged in most cases) |
| `--workers 8` | parallel requests |

To check the samples against the worked plans:

```bash
python3 code/main.py --requests dataset/sample_marketing_requests.csv --out code/runs/sample_output.csv --traces code/runs/sample_traces
python3 code/evaluation/main.py --output code/runs/sample_output.csv --requests dataset/sample_marketing_requests.csv \
    --traces code/runs/sample_traces --gold dataset/sample_output.csv --report code/runs/sample_evaluation.md
```

## Evaluator

`code/evaluation/main.py` reviews every scored case. It re-derives facts from SQLite with its
own queries, so it does not grade the agent with the agent's code.

| Layer | Checks |
| --- | --- |
| Evidence | The trace shows the brief, scopes, performance, limits and creatives were retrieved. Every cited ID exists. No cited record was published or delivered after `as_of`. |
| Reasoning | Every confirmed metric matches an independent recomputation, including `meets_limit`. Analyzed comparisons exist, were visible at the cutoff, and use recorded arm IDs. Proposed tests have arms, what varies, what stays fixed, and a decision rule. Test cost and fit arithmetic is consistent. Creative recommendations point at real ads. |
| Decision | Allocations plus the unallocated budget equal the request budget. Every funded placement belongs to the request, is eligible, stays within scope caps and in-force ad limits, has confirmed outcomes, and passes the secondary limit. |
| Judge (`--judge`) | Optional LLM review of request coverage, rationale consistency and claim support. |
| Gold (`--gold`) | Exact agreement with the 37 worked sample plans on allocations, unallocated budget, and metric values and statuses. |

Results:

- **Worked samples** (`evaluation/sample_evaluation.md`): 37/37 allocations, 37/37
  unallocated amounts and 270/270 decision-metric rows match exactly.
- **Scored requests** (`evaluation/evaluation.md`): all 500 cases pass the evidence, reasoning
  and decision checks.

## Repository layout

```
code/
├── main.py                     CLI: run the agent, write output.csv, traces and usage
├── campaign_agent/
│   ├── data.py                 dataset loader and indexes
│   ├── metrics.py              point-in-time primary/secondary reconstruction
│   ├── planner.py              greedy and fixed-option solvers
│   ├── spec.py                 PlanSpec (typed request terms)
│   ├── interpreter.py          LLM + rule reader -> PlanSpec
│   ├── creative.py             VLM creative cards (cached)
│   ├── tools.py                evidence tools + trace
│   ├── writer.py               output rendering, LLM writer, verifier, templates
│   ├── agent.py                per-request orchestration
│   └── llm.py                  Gemini REST client, cache, usage ledger
├── evaluation/
│   ├── main.py                 evaluator
│   ├── usage_report.py         builds usage_report.md from the run ledger
│   ├── evaluation.md           verdict per scored case
│   ├── sample_evaluation.md    agreement with the 37 worked plans
│   └── usage_report.md         tokens and cost for the submitted run
├── scripts/package_submission.py   builds code.zip and chat_transcript.zip (with a secret scan)
├── cache/creative_cards.json   VLM creative cards used by the run
├── traces/                     one JSON trace per scored case
└── tests/                      unit tests for metrics and solver
```

## Reproducibility and nondeterminism

* All metrics, allocations, unallocated amounts and test arithmetic are deterministic.
* Model calls use `temperature=0` and JSON-schema output, and are cached by content hash in
  `code/cache/llm/`. A rerun with the cache is byte-identical and costs nothing. A rerun
  without the cache can change the wording of rationales, findings and creative briefs.
  Allocations can change only where the LLM's reading of a creative requirement or a fixed
  option differs. The rule reader still pins every contract number that uses fixed wording.
* If the model is unavailable, the agent still produces a valid plan through the rule reader
  and the template writer. The trace records this fallback.

## Cost

See `evaluation/usage_report.md`. It lists every model call by purpose (creative inspection,
request interpretation, plan writing, judge) with token counts and the estimated cost at list
prices.
