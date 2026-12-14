"""Stage and zip the three upload artefacts at the repository root.

    python3 code/scripts/package_submission.py

Creates code.zip (contents of code/ without caches, runs or virtualenvs) and
chat_transcript.zip (log.txt + agent-trace.zip). output.csv is produced by
code/main.py and is never modified here. The script refuses to package if any
file contains something that looks like an API key.
"""

from __future__ import annotations

import csv
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / "code"
EXCLUDE_DIRS = {"__pycache__", ".venv", "venv", "node_modules", "runs", ".pytest_cache"}
EXCLUDE_PATHS = {Path("cache/llm")}
SECRET = re.compile(r"AIza[0-9A-Za-z_\-]{20,}|AQ\.[0-9A-Za-z_\-]{30,}|sk-[A-Za-z0-9]{20,}")


def included(rel: Path) -> bool:
    if any(part in EXCLUDE_DIRS for part in rel.parts):
        return False
    if any(rel.is_relative_to(p) for p in EXCLUDE_PATHS):
        return False
    return rel.suffix not in {".pyc", ".zip"} and rel.name not in {".env", ".DS_Store"}


def scan(path: Path) -> None:
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return
    if SECRET.search(text):
        sys.exit(f"refusing to package: possible credential in {path}")


def build_code_zip() -> Path:
    out = ROOT / "code.zip"
    if out.exists():
        out.rename(ROOT / "code.previous.zip")
    files = sorted(p for p in CODE.rglob("*") if p.is_file() and included(p.relative_to(CODE)))
    for f in files:
        scan(f)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.relative_to(CODE).as_posix())
    names = set(zipfile.ZipFile(out).namelist())
    for required in ("README.md", "main.py", "evaluation/evaluation.md", "evaluation/usage_report.md"):
        if required not in names:
            sys.exit(f"code.zip is missing {required}")
    return out


def build_transcript_zip() -> Path:
    log = ROOT / "log.txt"
    trace_dir = ROOT / "agent-trace"
    if not log.exists():
        sys.exit("log.txt is missing")
    scan(log)
    inner = ROOT / "agent-trace.zip"
    with zipfile.ZipFile(inner, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(p for p in trace_dir.rglob("*") if p.is_file()):
            scan(f)
            z.write(f, f.relative_to(trace_dir).as_posix())
    out = ROOT / "chat_transcript.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(log, "log.txt")
        z.write(inner, "agent-trace.zip")
    return out


def check_output() -> None:
    path = ROOT / "output.csv"
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
    with open(ROOT / "dataset" / "marketing_requests.csv", newline="", encoding="utf-8") as fh:
        expected = [r["case_id"] for r in csv.DictReader(fh)]
    header = [
        "case_id",
        "allocations_json",
        "unallocated_budget_usd",
        "decision_metrics_json",
        "creative_recommendations_json",
        "comparisons_json",
        "evidence_refs_json",
        "rationale",
    ]
    assert reader.fieldnames == header, "output.csv header mismatch"
    assert [r["case_id"] for r in rows] == expected, "output.csv case_ids do not match the scored requests"
    assert b"\r\n" not in path.read_bytes(), "output.csv must use LF line endings"
    print(f"output.csv ok: {len(rows)} rows")


if __name__ == "__main__":
    check_output()
    print("wrote", build_code_zip())
    print("wrote", build_transcript_zip())
