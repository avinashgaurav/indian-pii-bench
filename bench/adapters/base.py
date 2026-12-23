"""Common adapter interface.

An adapter turns a list of texts into, for each text, a list of predicted spans:
    {"start": int, "end": int, "label": str | None, "raw_label": str, "score": float | None}
Offsets are Python string indices (Unicode code points), end exclusive. `label` is a benchmark label from
bench.labels.LABELS, or None when the tool's label has no benchmark equivalent (PERSON, DATE_TIME, ...).
Unmapped spans still count for the "hidden" (redaction) metric, but not for typed precision and recall.
"""
from __future__ import annotations

import os
from typing import Optional


class SkipAdapter(Exception):
    """Raised when an adapter cannot run here (missing credentials or package). The runner skips it cleanly."""


class Adapter:
    name: str = "base"
    #: Native label -> benchmark label (or None).
    label_map: dict[str, Optional[str]] = {}
    #: True when running it costs money or needs an API key.
    paid: bool = False
    #: Benchmark labels the tool says it handles (from its docs). Used for the "hidden, supported labels" column.
    #: None means all labels.
    supported: Optional[list[str]] = None

    def check(self) -> None:
        """Raise SkipAdapter if the adapter cannot run (missing env vars, packages)."""

    def predict(self, texts: list[str]) -> list[list[dict]]:
        raise NotImplementedError

    def map_label(self, raw: str) -> Optional[str]:
        return self.label_map.get(raw)

    def span(self, start: int, end: int, raw: str, score=None) -> dict:
        return {"start": int(start), "end": int(end), "label": self.map_label(raw), "raw_label": raw,
                "score": None if score is None else round(float(score), 4)}


def require_env(*names: str) -> dict[str, str]:
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        raise SkipAdapter(f"missing env vars: {', '.join(missing)}")
    return {n: os.environ[n] for n in names}


def utf16_to_cp(text: str, idx: int) -> int:
    """Convert a UTF-16 code unit offset (JavaScript, Azure) to a Python code point offset."""
    units = 0
    for i, ch in enumerate(text):
        if units >= idx:
            return i
        units += 2 if ord(ch) > 0xFFFF else 1
    return len(text)


def utf8_to_cp(text: str, idx: int) -> int:
    """Convert a UTF-8 byte offset to a Python code point offset."""
    return len(text.encode("utf-8")[:idx].decode("utf-8", errors="ignore"))
