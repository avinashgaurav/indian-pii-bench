"""Naive regex baseline: format-only patterns, no checksums, no context words.

Written by the benchmark author, who also wrote the generator, so it knows the formats. Treat it as a reference
point, not a product. It cannot tell a VID from a card (both 16 digits); it calls every 16 digit run a card.
"""
from __future__ import annotations

import re

from .base import Adapter

# Highest priority first. A later match that overlaps an earlier one is dropped.
PATTERNS = [
    ("EMAIL", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"),
    ("UPI", r"[A-Za-z0-9._-]{2,}@[A-Za-z]{2,}(?![.\w])"),
    ("GSTIN", r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b"),
    ("DRIVING_LICENCE", r"\b[A-Z]{2}[ -]?\d{2}[ -]?(?:19|20)\d{2}[ -]?\d{7}\b"),
    ("CARD", r"\b(?:\d{4}[ -]?){3}\d{4}\b|\b\d{4}[ -]?\d{6}[ -]?\d{5}\b"),
    ("AADHAAR", r"\b[2-9]\d{3}[ -]?\d{4}[ -]?\d{4}\b"),
    ("IN_PHONE", r"(?:\+91[ -]?|\b0)?\b[6-9]\d{4}[ -]?\d{5}\b"),
    ("PAN", r"\b[A-Z]{5}\d{4}[A-Z]\b"),
    ("IFSC", r"\b[A-Z]{4}0[A-Z0-9]{6}\b"),
    ("VOTER_ID", r"\b[A-Z]{3}\d{7}\b"),
    ("PASSPORT", r"\b[A-Z]\d{7}\b"),
    ("VEHICLE_REG", r"\b[A-Z]{2}[ -]?\d{1,2}[ -]?[A-Z]{1,3}[ -]?\d{4}\b|\b\d{2}[ -]?BH[ -]?\d{4}[ -]?[A-Z]{2}\b"),
    ("BANK_ACCOUNT", r"\b\d{9,18}\b"),
]
COMPILED = [(lab, re.compile(p)) for lab, p in PATTERNS]


class RegexBaseline(Adapter):
    name = "regex-baseline"
    label_map = {lab: lab for lab, _ in PATTERNS}

    def predict(self, texts):
        out = []
        for t in texts:
            taken: list[tuple[int, int]] = []
            spans = []
            for lab, rx in COMPILED:
                for m in rx.finditer(t):
                    s, e = m.span()
                    if any(s < te and ts < e for ts, te in taken):
                        continue
                    taken.append((s, e))
                    spans.append(self.span(s, e, lab, 1.0))
            out.append(sorted(spans, key=lambda x: x["start"]))
        return out
