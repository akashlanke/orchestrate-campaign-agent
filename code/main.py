"""Run the campaign-planning agent over a requests CSV and write output.csv.

Usage (from the repository root):
    python3 code/main.py                                   # 500 scored requests -> ./output.csv
    python3 code/main.py --requests dataset/sample_marketing_requests.csv --out code/runs/sample_output.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from campaign_agent.agent import OUTPUT_COLUMNS, CampaignAgent, save_trace
from campaign_agent.creative import CreativeInspector
from campaign_agent.data import DataStore, load_requests
from campaign_agent.llm import GeminiClient, UsageLedger


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dataset", default=str(ROOT / "dataset"))
    p.add_argument("--requests", default=str(ROOT / "dataset" / "marketing_requests.csv"))
    p.add_argument("--out", default=str(ROOT / "output.csv"))
    p.add_argument("--traces", default=str(HERE / "traces"))
    p.add_argument("--usage", default=str(HERE / "runs" / "usage.json"))
    p.add_argument("--cache", default=str(HERE / "cache"))
    p.add_argument(
        "--model",
        default="gemini-3.5-flash-lite,gemini-3.1-flash-lite,gemma-4-26b-a4b-it",
        help="comma-separated fallback chain for interpretation and writing",
    )
    p.add_argument(
        "--vlm-model",
        default="gemini-3.5-flash,gemini-3.5-flash-lite,gemini-3.1-flash-lite",
        help="comma-separated fallback chain for creative inspection",
    )
    p.add_argument(
        "--writer-model",
        default=None,
        help="comma-separated chain for the plan writer (default: start on a second free model)",
    )
    p.add_argument("--no-self-review", action="store_true", help="skip the critic -> revise pass")
    p.add_argument("--no-warm", action="store_true", help="inspect creatives lazily instead of up front")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cases", nargs="*", help="only run these case_ids")
    p.add_argument("--offline", action="store_true", help="no model calls; deterministic fallback only")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    ds = DataStore(args.dataset)
    requests = load_requests(Path(args.requests))
    if args.cases:
        wanted = set(args.cases)
        requests = [r for r in requests if r.case_id in wanted]

    ledger = UsageLedger()
    llm = (
        None if args.offline else GeminiClient(args.model.split(","), cache_dir=Path(args.cache) / "llm", ledger=ledger)
    )
    if llm is not None and args.writer_model:
        llm.writer_chain = args.writer_model.split(",")
    if llm is not None and not llm.available:
        print("GEMINI_API_KEY not set: running deterministic fallback only", file=sys.stderr)
        llm = None
    vlm = (
        None
        if llm is None
        else GeminiClient(args.vlm_model.split(","), cache_dir=Path(args.cache) / "llm", ledger=ledger)
    )
    inspector = CreativeInspector(ds, vlm, Path(args.cache) / "creative_cards.json")
    if vlm is not None and not args.no_warm:
        n = inspector.warm(workers=min(args.workers, 6))
        print(f"creative cards ready: {n}", file=sys.stderr)
    agent = CampaignAgent(ds, llm, inspector, self_review=not args.no_self_review)

    t0 = time.time()
    rows: dict[str, dict[str, str]] = {}
    failures: list[str] = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(agent.run, r): r.case_id for r in requests}
        for i, fut in enumerate(as_completed(futures), 1):
            cid = futures[fut]
            try:
                res = fut.result()
            except Exception as exc:  # noqa: BLE001 - one bad case must not stop the batch; reported at the end
                failures.append(f"{cid}: {exc!r}")
                continue
            rows[cid] = res.row
            save_trace(res.trace, Path(args.traces))
            if i % 25 == 0 or i == len(requests):
                print(f"[{i}/{len(requests)}] {time.time() - t0:.0f}s", file=sys.stderr)
    inspector.save()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
        w.writeheader()
        for r in requests:
            if r.case_id in rows:
                w.writerow(rows[r.case_id])

    usage = {
        "requests": len(requests),
        "completed": len(rows),
        "elapsed_s": round(time.time() - t0, 1),
        "models": ledger.summary(),
        "failures": failures,
    }
    Path(args.usage).parent.mkdir(parents=True, exist_ok=True)
    Path(args.usage).write_text(json.dumps(usage, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in usage.items() if k != "models"}), file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
