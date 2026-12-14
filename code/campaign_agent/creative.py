"""Creative inspection (vision-language model).

Each media file is described once by a VLM and cached as a "creative card":
a factual inventory of what a viewer sees and hears, with timestamps for
video. Cards are keyed by the media file's content hash, so ads that share an
asset share a card, and reruns cost nothing.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import Any

from .data import DataStore
from .llm import GeminiClient, LLMError

VLM_SYSTEM = (
    "You are a meticulous ad-creative auditor. Describe only what is visible or audible in "
    "the supplied asset. Never guess brand claims that are not shown. Use mm:ss.s timestamps "
    "measured from the start of the video. Be concrete about framing, people, product "
    "visibility, on-screen text (quote it exactly), and when the product or call to action "
    "first appears."
)

VLM_PROMPT = """Inventory this {kind} ad creative for a media buyer.
Return JSON with:
- summary: one sentence on what the creative shows.
- opening: what appears in the first 3 seconds (video) or the dominant first impression (image).
- product_first_visible: timestamp (video) or "immediately"/"not shown" (image).
- on_screen_text: list of exact text overlays with timestamps if video.
- scenes: list of {{start, end, description}} for video (empty for image).
- people: who appears and how they are framed (e.g. side profile, forward-facing, close-up).
- setting: location / background.
- product_details: visible product details (colour, count, model, packaging).
- cta_moments: where a call to action or app screen appears.
- audio: speech/music cues if any (video only, else empty).
- notable_details: details a compliance reviewer would check (logos, store names, prices, offers, cup counts, phone screens)."""

CARD_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "summary": {"type": "STRING"},
        "opening": {"type": "STRING"},
        "product_first_visible": {"type": "STRING"},
        "on_screen_text": {"type": "ARRAY", "items": {"type": "STRING"}},
        "scenes": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "start": {"type": "STRING"},
                    "end": {"type": "STRING"},
                    "description": {"type": "STRING"},
                },
                "required": ["start", "end", "description"],
            },
        },
        "people": {"type": "STRING"},
        "setting": {"type": "STRING"},
        "product_details": {"type": "STRING"},
        "cta_moments": {"type": "STRING"},
        "audio": {"type": "STRING"},
        "notable_details": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["summary", "opening", "people", "setting", "product_details", "notable_details"],
}


WINDOW_PROMPT = """This clip is the portion of a longer ad video that actually played in one placement:
original-video time {start} to {end}. Describe only what is in this clip.
Return JSON with: summary, opening (first frame / first second), people (framing: forward-facing,
side profile, close-up, selfie), setting, product_details (is the product visible? how?),
on_screen_text (exact captions with times converted to ORIGINAL-video time by adding {offset_s} s),
scenes (start/end in ORIGINAL-video time), cta_moments, notable_details."""


def _mmss(ms: float) -> str:
    """Format milliseconds as MM:SS.s for the video-window prompt."""
    return f"{int(ms // 60000):02d}:{(ms % 60000) / 1000:04.1f}"


class CreativeInspector:
    """Builds and caches creative cards for ads."""

    def __init__(self, ds: DataStore, llm: GeminiClient | None, cards_path: Path | str):
        self.ds = ds
        self.llm = llm
        self.cards_path = Path(cards_path)
        self._lock = threading.Lock()
        self.cards: dict[str, Any] = {}
        self._failed: set[str] = set()
        if self.cards_path.exists():
            self.cards = json.loads(self.cards_path.read_text(encoding="utf-8"))

    def _hash(self, path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:16]

    def card_for_media(self, path: Path) -> dict[str, Any] | None:
        key = f"{path.relative_to(self.ds.root).as_posix()}#{self._hash(path)}"
        with self._lock:
            if key in self.cards:
                return self.cards[key]
            if key in self._failed:
                return None
        if not self.llm or not self.llm.available:
            return None
        kind = "video" if path.suffix.lower() in {".mp4", ".mov", ".webm"} else "image"
        try:
            card = self.llm.generate_json(
                purpose="creative_inspection",
                system=VLM_SYSTEM,
                prompt=VLM_PROMPT.format(kind=kind),
                schema=CARD_SCHEMA,
                media=[path],
            )
        except LLMError:
            with self._lock:
                self._failed.add(key)
            return None
        card["media_kind"] = kind
        with self._lock:
            self.cards[key] = card
        return card

    def window_card(self, path: Path, start_ms: int, end_ms: int) -> dict[str, Any] | None:
        """VLM card for the portion of a video that played in a delivery (cached)."""
        key = f"{path.relative_to(self.ds.root).as_posix()}#{self._hash(path)}@{start_ms}-{end_ms}"
        with self._lock:
            if key in self.cards:
                return self.cards[key]
            if key in self._failed:
                return None
        if not self.llm or not self.llm.available:
            return None
        with tempfile.TemporaryDirectory() as tmp:
            clip = Path(tmp) / "clip.mp4"
            cmd = [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-ss",
                f"{start_ms / 1000:.3f}",
                "-i",
                str(path),
                "-t",
                f"{(end_ms - start_ms) / 1000:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "28",
                "-c:a",
                "aac",
                "-b:a",
                "64k",
                str(clip),
            ]
            try:
                subprocess.run(cmd, check=True, timeout=120)
                card = self.llm.generate_json(
                    purpose="creative_window_inspection",
                    system=VLM_SYSTEM,
                    prompt=WINDOW_PROMPT.format(start=_mmss(start_ms), end=_mmss(end_ms), offset_s=start_ms / 1000),
                    schema=CARD_SCHEMA,
                    media=[clip],
                )
            except (subprocess.SubprocessError, OSError, LLMError):
                with self._lock:
                    self._failed.add(key)
                return None
        card["media_kind"] = "video_window"
        card["window_ms"] = [start_ms, end_ms]
        with self._lock:
            self.cards[key] = card
        return card

    def save(self) -> None:
        with self._lock:
            self.cards_path.parent.mkdir(parents=True, exist_ok=True)
            self.cards_path.write_text(json.dumps(self.cards, ensure_ascii=False, indent=1), encoding="utf-8")

    def describe_ad(self, ad_id: str) -> dict[str, Any]:
        """Copy, CTA, media path and (if available) the VLM card for one ad."""
        ad = self.ds.ads.get(ad_id) or {}
        out: dict[str, Any] = {
            "ad_id": ad_id,
            "brand": ad.get("brand"),
            "ad_source": ad.get("ad_source"),
            "ad_copy": ad.get("ad_copy"),
            "cta": ad.get("cta"),
            "media_path": ad.get("media_path") or None,
        }
        path = self.ds.media_path(ad_id)
        if path is not None:
            card = self.card_for_media(path)
            if card:
                out["creative_card"] = card
        return out

    def warm(self, workers: int = 4) -> int:
        """Describe every media file referenced by the ad catalog once."""
        from concurrent.futures import ThreadPoolExecutor

        paths = sorted({p for a in self.ds.ads if (p := self.ds.media_path(a)) is not None})
        with ThreadPoolExecutor(max_workers=workers) as pool:
            done = sum(1 for c in pool.map(self.card_for_media, paths) if c)
        self.save()
        return done
