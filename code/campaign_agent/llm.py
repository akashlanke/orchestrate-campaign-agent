"""Model client: Gemini over REST, with JSON-schema output, disk caching,
retries, and a token/cost ledger for the usage report.

Only the standard library is used so the agent runs anywhere Python 3.10+
runs. Set ``GEMINI_API_KEY`` to enable model calls. Without a key the agent
falls back to its deterministic paths and records zero model calls.
"""

from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import os
import re
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

API_ROOT = "https://generativelanguage.googleapis.com/v1beta/models"

# USD per 1M tokens (input, output). Public list prices for the paid tier
# (Gemini 3.5 Flash: $1.50 / $9.00 as of Dec 2026). Update here if prices change; only used for the cost report.
PRICES = {
    "gemini-3.5-flash-lite": (0.25, 1.50),
    "gemma-4-26b-a4b-it": (0.0, 0.0),
    "gemma-4-31b-it": (0.0, 0.0),
    "gemini-3.5-flash": (1.50, 9.00),
    "gemini-3.1-flash-lite": (0.25, 1.50),
    "gemini-2.5-flash": (0.30, 2.50),
}


class LLMError(RuntimeError):
    pass


class QuotaExhausted(LLMError):
    """The model's daily quota is used up; try the next model in the chain."""


@dataclass
class CallRecord:
    model: str
    purpose: str
    input_tokens: int
    output_tokens: int
    cached: bool
    latency_s: float


@dataclass
class UsageLedger:
    """Thread-safe record of every model call made during a run."""

    calls: list[CallRecord] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def add(self, rec: CallRecord) -> None:
        with self._lock:
            self.calls.append(rec)

    def summary(self) -> dict[str, Any]:
        per_model: dict[str, dict[str, Any]] = {}
        for c in self.calls:
            m = per_model.setdefault(
                c.model, {"calls": 0, "cache_hits": 0, "input_tokens": 0, "output_tokens": 0, "by_purpose": {}}
            )
            m["calls"] += 1
            m["cache_hits"] += int(c.cached)
            m["input_tokens"] += c.input_tokens
            m["output_tokens"] += c.output_tokens
            p = m["by_purpose"].setdefault(c.purpose, {"calls": 0, "input_tokens": 0, "output_tokens": 0})
            p["calls"] += 1
            p["input_tokens"] += c.input_tokens
            p["output_tokens"] += c.output_tokens
        for model, m in per_model.items():
            pin, pout = PRICES.get(model, (0.0, 0.0))
            m["est_cost_usd"] = round(m["input_tokens"] / 1e6 * pin + m["output_tokens"] / 1e6 * pout, 4)
        return per_model


def _strip_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text
        text = text.rsplit("```", 1)[0]
    return text.strip()


def _media_part(path: Path) -> dict[str, Any]:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return {"inline_data": {"mime_type": mime, "data": data}}


# Free-tier requests per minute (kept slightly under the published limits).
RPM = {
    "gemini-3.5-flash-lite": 14,
    "gemini-3.1-flash-lite": 14,
    "gemini-3.5-flash": 4,
    "gemma-4-26b-a4b-it": 3,
    "gemma-4-31b-it": 3,
}  # gemma free tier: 16k input tokens/min


class RateLimiter:
    """Spaces requests per model so parallel workers stay under the per-minute quota."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._next: dict[str, float] = {}

    def wait(self, model: str) -> None:
        gap = 60.0 / RPM.get(model.split("|")[0], 30)
        with self._lock:
            now = time.time()
            slot = max(now, self._next.get(model, 0.0))
            self._next[model] = slot + gap
        delay = slot - time.time()
        if delay > 0:
            time.sleep(delay)

    def backoff(self, model: str, seconds: float) -> None:
        with self._lock:
            self._next[model] = max(self._next.get(model, 0.0), time.time() + seconds)


LIMITER = RateLimiter()


class GeminiClient:
    """Minimal structured-output client for the Gemini generateContent API."""

    def __init__(
        self,
        model: str | list[str] = "gemini-3.5-flash-lite",
        *,
        api_key: str | None = None,
        cache_dir: Path | str | None = None,
        ledger: UsageLedger | None = None,
        timeout_s: float = 120.0,
        max_retries: int = 12,
        thinking_budget: int | None = None,
    ):
        self.models = [model] if isinstance(model, str) else list(model)
        self.model = self.models[0]
        self._exhausted: set[tuple[str, str]] = set()  # (model, key) pairs out of quota
        self.writer_chain: list[str] | None = None
        self._rr = 0
        self._rr_lock = threading.Lock()
        keys = (
            api_key
            or os.environ.get("GEMINI_API_KEYS")
            or os.environ.get("GEMINI_API_KEY")
            or os.environ.get("GOOGLE_API_KEY")
            or ""
        )
        # several keys (e.g. one per free-tier project) are tried in turn for each model
        self.api_keys = [k.strip() for k in keys.split(",") if k.strip()]
        self.api_key = self.api_keys[0] if self.api_keys else None
        self.cache_dir = Path(cache_dir) if cache_dir else None
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.ledger = ledger or UsageLedger()
        self.timeout_s = timeout_s
        self.max_retries = max_retries
        self.thinking_budget = thinking_budget

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    # ------------------------------------------------------------------
    def generate_json(
        self,
        *,
        purpose: str,
        system: str,
        prompt: str,
        schema: dict[str, Any] | None = None,
        media: list[Path] | None = None,
        temperature: float = 0.0,
        model: str | None = None,
        chain: list[str] | None = None,
    ) -> dict[str, Any]:
        """Return the model's JSON answer. Results are cached by content hash."""
        chain = [model] if model else (chain or self.models)
        media = media or []
        key = self._cache_key("any-model", system, prompt, schema, media, temperature)
        cached = self._cache_get(key)
        if cached is None:  # entries written before the cache became model-independent
            for legacy in dict.fromkeys([*chain, "gemini-3.5-flash-lite", "gemini-3.5-flash"]):
                cached = self._cache_get(self._cache_key(legacy, system, prompt, schema, media, temperature))
                if cached is not None:
                    self._cache_put(key, cached)
                    break
        if cached is not None:
            self.ledger.add(
                CallRecord(
                    cached.get("model", chain[0]),
                    purpose,
                    cached["usage"]["input_tokens"],
                    cached["usage"]["output_tokens"],
                    True,
                    0.0,
                )
            )
            return cached["json"]
        if not self.available:
            raise LLMError("GEMINI_API_KEY is not set")

        parts: list[dict[str, Any]] = [_media_part(p) for p in media]
        parts.append({"text": prompt})
        gen_cfg: dict[str, Any] = {"temperature": temperature, "responseMimeType": "application/json"}
        if schema:
            gen_cfg["responseSchema"] = schema
        if self.thinking_budget is not None:
            gen_cfg["thinkingConfig"] = {"thinkingBudget": self.thinking_budget}
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": gen_cfg,
        }
        last_error: Exception | None = None
        with self._rr_lock:
            self._rr = (self._rr + 1) % max(len(self.api_keys), 1)
            keys = self.api_keys[self._rr :] + self.api_keys[: self._rr]  # spread load across keys
        for m, k in [(m, k) for m in chain for k in keys]:
            if (m, k) in self._exhausted:
                continue
            start = time.time()
            try:
                resp = self._post(m, body, k)
            except QuotaExhausted as exc:
                self._exhausted.add((m, k))
                last_error = exc
                continue
            latency = time.time() - start
            text = "".join(
                p.get("text", "")
                for p in resp.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                if not p.get("thought")
            )
            usage = resp.get("usageMetadata", {})
            in_tok = int(usage.get("promptTokenCount", 0))
            out_tok = int(usage.get("candidatesTokenCount", 0)) + int(usage.get("thoughtsTokenCount", 0))
            try:
                parsed = json.loads(_strip_fence(text))
            except json.JSONDecodeError:
                last_error = LLMError(f"{m} returned invalid JSON for {purpose}: {text[:200]}")
                self.ledger.add(CallRecord(m, purpose, in_tok, out_tok, False, latency))
                continue
            self.ledger.add(CallRecord(m, purpose, in_tok, out_tok, False, latency))
            self._cache_put(
                key,
                {
                    "json": parsed,
                    "usage": {"input_tokens": in_tok, "output_tokens": out_tok},
                    "model": m,
                    "purpose": purpose,
                },
            )
            return parsed
        raise LLMError(f"all models failed for {purpose}: {last_error}")

    # ------------------------------------------------------------------
    def _post(self, model: str, body: dict[str, Any], key: str) -> dict[str, Any]:
        url = f"{API_ROOT}/{model}:generateContent"
        data = json.dumps(body).encode("utf-8")
        delay = 5.0
        last: Exception | None = None
        throttled = 0
        for _ in range(self.max_retries):
            LIMITER.wait(f"{model}|{key[-6:]}")
            req = urllib.request.Request(
                url,
                data=data,
                method="POST",
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": key,
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout_s) as r:
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                last = exc
                detail = exc.read().decode("utf-8", "replace")[:600]
                if exc.code == 429 and ("per day" in detail.lower() or "PerDay" in detail):
                    raise QuotaExhausted(f"{model}: daily quota exhausted") from exc
                if exc.code not in (429, 500, 502, 503, 504):
                    raise LLMError(f"Gemini HTTP {exc.code}: {detail}") from exc
                if exc.code == 429:
                    throttled += 1
                    m = re.search(r"retry in ([\d.]+)s", detail)
                    LIMITER.backoff(f"{model}|{key[-6:]}", float(m.group(1)) if m else 30.0)
                    continue
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
                last = exc
            time.sleep(delay)
            delay = min(delay * 2, 60)
        raise LLMError(f"Gemini request failed after retries: {last}")

    def _cache_key(self, model, system, prompt, schema, media, temperature) -> str:
        h = hashlib.sha256()
        for chunk in (model, system, prompt, json.dumps(schema, sort_keys=True), str(temperature)):
            h.update(chunk.encode("utf-8"))
            h.update(b"\x00")
        for p in media:
            h.update(hashlib.sha256(p.read_bytes()).digest())
        return h.hexdigest()[:32]

    def _cache_get(self, key: str) -> dict[str, Any] | None:
        if not self.cache_dir:
            return None
        path = self.cache_dir / f"{key}.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return None

    def _cache_put(self, key: str, value: dict[str, Any]) -> None:
        if self.cache_dir:
            (self.cache_dir / f"{key}.json").write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
