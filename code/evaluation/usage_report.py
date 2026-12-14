"""Build evaluation/usage_report.md from the run ledger written by code/main.py.

python3 code/evaluation/usage_report.py --usage code/runs/usage.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from campaign_agent.llm import PRICES


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--usage", default=str(HERE.parent / "runs" / "usage.json"))
    p.add_argument("--judge-usage", default=str(HERE / "judge_usage.json"))
    p.add_argument("--out", default=str(HERE / "usage_report.md"))
    p.add_argument(
        "--cache-dir",
        default=str(HERE.parent / "cache" / "llm"),
        help="response cache, used to account for creative cards built before the run",
    )
    args = p.parse_args()

    run = json.loads(Path(args.usage).read_text(encoding="utf-8"))
    if args.cache_dir and Path(args.cache_dir).exists():
        # whole-asset creative cards are built once (before the run) and read from
        # cache/creative_cards.json, so add their original calls from the response cache
        have = {p for m in run["models"].values() for p in m["by_purpose"]}
        if "creative_inspection" not in have:
            for f in Path(args.cache_dir).glob("*.json"):
                d = json.loads(f.read_text(encoding="utf-8"))
                if d.get("purpose") != "creative_inspection":
                    continue
                m = run["models"].setdefault(
                    d["model"],
                    {
                        "calls": 0,
                        "cache_hits": 0,
                        "input_tokens": 0,
                        "output_tokens": 0,
                        "by_purpose": {},
                        "est_cost_usd": 0.0,
                    },
                )
                u = d["usage"]
                m["calls"] += 1
                m["input_tokens"] += u["input_tokens"]
                m["output_tokens"] += u["output_tokens"]
                bp = m["by_purpose"].setdefault(
                    "creative_inspection", {"calls": 0, "input_tokens": 0, "output_tokens": 0}
                )
                bp["calls"] += 1
                bp["input_tokens"] += u["input_tokens"]
                bp["output_tokens"] += u["output_tokens"]
            for model, m in run["models"].items():
                pin, pout = PRICES.get(model, (0.0, 0.0))
                m["est_cost_usd"] = round(m["input_tokens"] / 1e6 * pin + m["output_tokens"] / 1e6 * pout, 4)
    n = max(run["requests"], 1)
    models = run["models"]
    lines = [
        "# Token usage and cost",
        "",
        f"Final full-dataset run that produced the submitted `output.csv`: **{run['requests']} requests**, "
        f"{run['completed']} completed, wall time {run['elapsed_s']} s.",
        "",
        "Provider: **Google Gemini API** (`generativelanguage.googleapis.com`). Prices are list prices per "
        "1M tokens: "
        + "; ".join(f"`{m}` ${pin:.2f} in / ${pout:.2f} out" for m, (pin, pout) in PRICES.items() if m in models)
        + ". Output tokens include thinking tokens.",
        "",
        "Calls served from the local response cache are counted with their original token usage so the "
        "report reflects the full cost of producing this output from scratch. The run used Google AI "
        "Studio free-tier quotas (actual spend $0.00); the cost column shows what the same tokens would "
        "cost at paid list prices.",
        "",
        "## Per model",
        "",
        "| Provider | Model | Calls | Input tokens | Output tokens | Total tokens | Est. cost (USD) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    tot_calls = tot_in = tot_out = 0
    tot_cost = 0.0
    for model, m in sorted(models.items()):
        tot_calls += m["calls"]
        tot_in += m["input_tokens"]
        tot_out += m["output_tokens"]
        tot_cost += m["est_cost_usd"]
        lines.append(
            f"| Google | `{model}` | {m['calls']:,} | {m['input_tokens']:,} | {m['output_tokens']:,} | "
            f"{m['input_tokens'] + m['output_tokens']:,} | ${m['est_cost_usd']:.2f} |"
        )
    lines.append(
        f"| **All** | | **{tot_calls:,}** | **{tot_in:,}** | **{tot_out:,}** | **{tot_in + tot_out:,}** | "
        f"**${tot_cost:.2f}** |"
    )
    lines += [
        "",
        "## Per purpose",
        "",
        "| Model | Purpose | Calls | Input tokens | Output tokens |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for model, m in sorted(models.items()):
        for purpose, pm in sorted(m["by_purpose"].items()):
            lines.append(
                f"| `{model}` | {purpose} | {pm['calls']:,} | {pm['input_tokens']:,} | {pm['output_tokens']:,} |"
            )
    lines += [
        "",
        "## Averages",
        "",
        f"- Requests in the run: **{run['requests']}**",
        f"- Average tokens per request: **{(tot_in + tot_out) / n:,.0f}** "
        f"({tot_in / n:,.0f} input, {tot_out / n:,.0f} output)",
        f"- Average model calls per request: **{tot_calls / n:.2f}**",
        f"- Estimated total cost: **${tot_cost:.2f}**",
        f"- Estimated cost per request: **${tot_cost / n:.4f}**",
        "",
        "Creative inspection runs once per unique media file (cached by content hash) and is shared by every "
        "request that uses the asset, so it is amortised across requests in the averages above.",
    ]
    jp = Path(args.judge_usage)
    if jp.exists():
        judge = json.loads(jp.read_text(encoding="utf-8"))
        lines += [
            "",
            "## Evaluator (LLM judge, not part of the agent run)",
            "",
            "| Model | Calls | Input tokens | Output tokens | Est. cost (USD) |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
        for model, m in judge.items():
            lines.append(
                f"| `{model}` | {m['calls']:,} | {m['input_tokens']:,} | {m['output_tokens']:,} | ${m['est_cost_usd']:.2f} |"
            )
    if run.get("failures"):
        lines += ["", f"Failures: {len(run['failures'])}"]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
