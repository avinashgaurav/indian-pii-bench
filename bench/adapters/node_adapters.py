"""Node tools: indimask (npm) and taintwall's redactText. Both run through node/run.mjs.

taintwall only returns redacted text, so we recover spans by aligning the redacted text with the original:
the text between two typed tokens must match the original exactly, and each token covers what it replaced.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from .base import Adapter, SkipAdapter, utf16_to_cp

NODE_DIR = Path(__file__).resolve().parents[2] / "node"


def run_node(tool: str, texts: list[str]) -> list[dict]:
    if not shutil.which("node"):
        raise SkipAdapter("node not found")
    payload = "".join(json.dumps({"text": t}, ensure_ascii=False) + "\n" for t in texts)
    res = subprocess.run(["node", "run.mjs", tool], cwd=NODE_DIR, input=payload, capture_output=True,
                         text=True, encoding="utf-8", check=True)
    rows = [json.loads(l) for l in res.stdout.splitlines() if l.strip()]
    assert len(rows) == len(texts), (tool, len(rows), len(texts))
    return rows


class IndimaskAdapter(Adapter):
    name = "indimask"
    label_map = {
        "AADHAAR": "AADHAAR", "AADHAAR_VID": "VID", "PAN": "PAN", "GSTIN": "GSTIN", "IFSC": "IFSC",
        "BANK_ACCOUNT": "BANK_ACCOUNT", "UPI_ID": "UPI", "PHONE": "IN_PHONE", "EMAIL": "EMAIL",
        "CREDIT_CARD": "CARD", "VOTER_ID": "VOTER_ID", "PASSPORT": "PASSPORT", "DRIVING_LICENCE": "DRIVING_LICENCE",
        "VEHICLE_REG": "VEHICLE_REG",
        "PERSON": "PERSON", "ADDRESS": "ADDRESS",
        # TAN, PIN_CODE, UAN, ABHA: no benchmark label (None).
    }

    def check(self):
        if not (NODE_DIR / "node_modules" / "indimask").exists():
            raise SkipAdapter("run `npm install` in node/")

    def predict(self, texts):
        rows = run_node("indimask", texts)
        return [[self.span(utf16_to_cp(t, s["start"]), utf16_to_cp(t, s["end"]), s["type"], s["score"])
                 for s in r["spans"]] for t, r in zip(texts, rows)]


TW_TOKENS = {
    "[AADHAAR]": ("aadhaar", r"[\d\s-]+?"), "[VID]": ("vid", r"[\d\s-]+?"), "[CARD]": ("card", r"[\d\s-]+?"),
    "[ACCOUNT]": ("account", r"\d+?"), "[PAN]": ("pan", r"[A-Za-z0-9]+?"), "[IFSC]": ("ifsc", r"[A-Za-z0-9]+?"),
    "[UPI]": ("upi", r"\S+?"), "[SECRET]": ("secret", r".+?"), "[code hidden]": ("otp", r".+?"),
    "[PRIVATE KEY]": ("secret", r".+?"),
}
TW_SPLIT = re.compile("(" + "|".join(re.escape(k) for k in TW_TOKENS) + ")")


def align_redacted(original: str, redacted: str) -> list[tuple[int, int, str]]:
    """Return (start, end, kind) for every token in `redacted`, as offsets into `original`."""
    parts = TW_SPLIT.split(redacted)
    if len(parts) == 1:
        return []
    pattern, kinds = ["^"], []
    for i, p in enumerate(parts):
        if i % 2 == 0:
            pattern.append(re.escape(p))
        else:
            kind, body = TW_TOKENS[p]
            kinds.append(kind)
            pattern.append(f"({body})")
    pattern.append("$")
    m = re.match("".join(pattern), original, flags=re.S)
    if not m:
        raise ValueError(f"could not align taintwall output:\n{original!r}\n{redacted!r}")
    return [(m.start(i + 1), m.end(i + 1), k) for i, k in enumerate(kinds)]


class TaintwallAdapter(Adapter):
    name = "taintwall"
    # By design taintwall leaves phone numbers visible and has no email, GSTIN, passport, voter, licence or
    # vehicle rules (see its src/redact.ts header).
    supported = ["AADHAAR", "VID", "PAN", "IFSC", "UPI", "BANK_ACCOUNT", "CARD"]
    label_map = {"aadhaar": "AADHAAR", "vid": "VID", "card": "CARD", "account": "BANK_ACCOUNT", "pan": "PAN",
                 "ifsc": "IFSC", "upi": "UPI", "secret": None, "otp": None}

    def check(self):
        if not (NODE_DIR / "vendor" / "taintwall" / "redact.js").exists():
            raise SkipAdapter("node/vendor/taintwall/redact.js missing; see README")

    def predict(self, texts):
        rows = run_node("taintwall", texts)
        return [[self.span(s, e, k) for s, e, k in align_redacted(t, r["redacted"])] for t, r in zip(texts, rows)]
