"""Read-only access to the challenge dataset.

Every table is loaded once into memory (the whole corpus is a few MB), so the
agent's tools can answer many small questions per request without touching
SQLite again. All lookups that depend on time take an ``as_of`` date and only
return records that were *published* on or before it.
"""

from __future__ import annotations

import csv
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

Row = dict[str, Any]

_TABLES = {
    "ads": ("ads.sqlite", "ads"),
    "scopes": ("case_scopes.sqlite", "case_scopes"),
    "limits": ("ad_limits.sqlite", "ad_limits"),
    "deliveries": ("delivery_report.sqlite", "delivery_report"),
    "outcomes": ("outcome_reports.sqlite", "outcome_reports"),
    "secondary": ("secondary_reports.sqlite", "secondary_reports"),
    "ab_tests": ("ab_tests.sqlite", "ab_tests"),
    "segments": ("video_segment_metrics.sqlite", "video_segment_metrics"),
}


def _read_table(path: Path, table: str) -> list[Row]:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(f'SELECT * FROM "{table}"')]
    finally:
        con.close()


def _num(value: str) -> float | None:
    value = (value or "").strip()
    return float(value) if value else None


@dataclass(frozen=True)
class Request:
    """One row of marketing_requests.csv with typed fields."""

    case_id: str
    campaign_id: str
    question: str
    as_of: str
    decision_deadline: str
    budget_usd: float
    objective: str
    success_event: str
    outcome_value_usd: float | None
    incentive_cost_usd: float | None
    secondary_metric: str
    secondary_operator: str
    secondary_limit_pct: float

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "Request":
        return cls(
            case_id=row["case_id"],
            campaign_id=row["campaign_id"],
            question=row["question"],
            as_of=row["as_of"],
            decision_deadline=row["decision_deadline"],
            budget_usd=float(row["budget_usd"] or 0),
            objective=row["objective"],
            success_event=row["success_event"],
            outcome_value_usd=_num(row["outcome_value_usd"]),
            incentive_cost_usd=_num(row["incentive_cost_usd"]),
            secondary_metric=row["secondary_metric"],
            secondary_operator=row["secondary_operator"],
            secondary_limit_pct=float(row["secondary_limit_pct"]),
        )


def load_requests(path: Path) -> list[Request]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [Request.from_row(r) for r in csv.DictReader(fh)]


class DataStore:
    """In-memory, indexed view of the dataset folder."""

    def __init__(self, dataset_dir: Path | str):
        self.root = Path(dataset_dir)
        self.tables: dict[str, list[Row]] = {
            name: _read_table(self.root / file, table) for name, (file, table) in _TABLES.items()
        }

    # ---- indexes -------------------------------------------------------
    @cached_property
    def ads(self) -> dict[str, Row]:
        return {r["ad_id"]: r for r in self.tables["ads"]}

    @cached_property
    def scopes(self) -> dict[str, Row]:
        return {r["scope_id"]: r for r in self.tables["scopes"]}

    @cached_property
    def scopes_by_case(self) -> dict[str, list[Row]]:
        out: dict[str, list[Row]] = defaultdict(list)
        for r in self.tables["scopes"]:
            if r["case_id"]:
                out[r["case_id"]].append(r)
        return out

    @cached_property
    def deliveries(self) -> dict[str, Row]:
        return {r["delivery_id"]: r for r in self.tables["deliveries"]}

    @cached_property
    def deliveries_by_scope(self) -> dict[str, list[Row]]:
        out: dict[str, list[Row]] = defaultdict(list)
        for r in self.tables["deliveries"]:
            out[r["scope_id"]].append(r)
        return out

    @cached_property
    def outcomes_by_delivery(self) -> dict[str, list[Row]]:
        return self._group("outcomes", "delivery_id")

    @cached_property
    def secondary_by_delivery(self) -> dict[str, list[Row]]:
        return self._group("secondary", "delivery_id")

    @cached_property
    def segments_by_delivery(self) -> dict[str, list[Row]]:
        out = self._group("segments", "delivery_id")
        for rows in out.values():
            rows.sort(key=lambda r: r["segment_start_ms"])
        return out

    @cached_property
    def limits_by_scope_ad(self) -> dict[tuple[str, str], list[Row]]:
        out: dict[tuple[str, str], list[Row]] = defaultdict(list)
        for r in self.tables["limits"]:
            out[(r["scope_id"], r["ad_id"])].append(r)
        return out

    @cached_property
    def ab_arms_by_delivery(self) -> dict[str, list[Row]]:
        return self._group("ab_tests", "delivery_id")

    @cached_property
    def ab_tests(self) -> dict[str, list[Row]]:
        return self._group("ab_tests", "comparison_id")

    def _group(self, table: str, key: str) -> dict[str, list[Row]]:
        out: dict[str, list[Row]] = defaultdict(list)
        for r in self.tables[table]:
            out[r[key]].append(r)
        return out

    # ---- documents -----------------------------------------------------
    def brief_text(self, campaign_id: str) -> str | None:
        """Return the markdown brief whose header names ``campaign_id``."""
        return self._briefs.get(campaign_id)

    @cached_property
    def _briefs(self) -> dict[str, str]:
        out = {}
        for path in sorted((self.root / "campaign_briefs").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for token in text.split("`"):
                if token.startswith("campaign_"):
                    out[token] = text
                    break
        return out

    def media_path(self, ad_id: str) -> Path | None:
        ad = self.ads.get(ad_id)
        if not ad or not ad["media_path"]:
            return None
        path = self.root / ad["media_path"]
        return path if path.exists() else None
