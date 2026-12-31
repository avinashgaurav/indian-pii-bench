"""Scoring.

Typed metrics (per label, per category, overall), two ways:
  exact   - predicted start, end and label all equal a gold span.
  overlap - same label and at least one character shared; one-to-one matching, largest overlap first.
Only predictions with a benchmark label count here. Unmapped spans (PERSON, DATE_TIME, ...) are ignored.

Redaction metrics (label does not matter, every predicted span counts, mapped or not):
  hidden  - every letter and digit of the gold span is inside some predicted span (v0 also
            wanted signs such as the "+" of +91, which reveal nothing). This is what matters
            if you redact before sending text to a model: a half-hidden Aadhaar still leaks.
  touched - at least one character covered.
  right_label_rate - of the gold spans touched, the share where a touching prediction also has the right label.
  cases_fully_hidden - share of cases with PII where every gold span is hidden.

False flags:
  decoy_flag_rate     - share of decoys (look-alikes that are not PII) overlapped by a prediction with any label,
                        because "hidden" counts any label too. Not counted as mistakes: dates and PIN codes (real
                        details, so hiding one is a choice, not an error), and a PAN found inside a bad GSTIN (it has the shape of one).
  decoy_flag_rate_as_id - the same, counting only predictions that call it an ID or contact. The v0 definition.
  negative_flag_rate  - share of negative cases (no gold ID or contact) where something was called an ID or contact.

All of the above is about the 14 ID and contact types only. Names and addresses (CONTEXT_LABELS) get their own block:
  names_hidden, addresses_hidden - the same measure for names and for addresses.
  name_lookalike_flag_rate       - share of shop names, public places and festivals tagged as a person or address.
"""
from __future__ import annotations

import unicodedata
from collections import defaultdict

from .labels import CONTEXT_LABELS, LABELS

NAME_DECOYS = {"BRAND", "PLACE", "FESTIVAL"}
OPTIONAL_DECOYS = {"DATE", "PINCODE"}


def prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4)}


def _overlap(a, b) -> int:
    return max(0, min(a["end"], b["end"]) - max(a["start"], b["start"]))


def match_case(gold: list[dict], preds: list[dict]):
    """Return (exact_tp_pairs, overlap_pairs) as lists of (gold_idx, pred_idx)."""
    typed = [(j, p) for j, p in enumerate(preds) if p.get("label")]
    exact, used_g, used_p = [], set(), set()
    for gi, g in enumerate(gold):
        for pj, p in typed:
            if pj in used_p:
                continue
            if p["label"] == g["label"] and p["start"] == g["start"] and p["end"] == g["end"]:
                exact.append((gi, pj))
                used_p.add(pj)
                break
    cands = []
    for gi, g in enumerate(gold):
        for pj, p in typed:
            if p["label"] == g["label"]:
                ov = _overlap(g, p)
                if ov > 0:
                    cands.append((ov, gi, pj))
    cands.sort(key=lambda x: -x[0])
    over, used_g, used_p = [], set(), set()
    for _, gi, pj in cands:
        if gi in used_g or pj in used_p:
            continue
        over.append((gi, pj))
        used_g.add(gi)
        used_p.add(pj)
    return exact, over


def wrongly_flagged(d: dict, preds: list[dict]) -> bool:
    ok = "PAN" if d.get("kind") == "GSTIN_BAD" else ""
    return any(_overlap(d, p) > 0 for p in preds if not (ok and p.get("label") == ok))


def hidden_state(text: str, g: dict, preds: list[dict]) -> tuple[bool, bool]:
    covered = set()
    for p in preds:
        covered.update(range(max(p["start"], g["start"]), min(p["end"], g["end"])))
    idx = [i for i in range(g["start"], g["end"]) if unicodedata.category(text[i])[0] in "LMN"]
    hit = [i in covered for i in idx]
    return all(hit), any(hit)


class Tally:
    def __init__(self):
        self.ex = defaultdict(lambda: [0, 0, 0])  # label -> tp, fp, fn
        self.ov = defaultdict(lambda: [0, 0, 0])
        self.gold = defaultdict(int)
        self.hidden = defaultdict(int)
        self.touched = defaultdict(int)
        self.cases_pii = 0
        self.cases_hidden = 0
        self.decoys = 0
        self.decoys_flagged = 0
        self.decoys_hideable = 0
        self.decoys_as_id = 0
        self.neg_cases = 0
        self.neg_flagged = 0
        self.ctx_gold = defaultdict(int)
        self.ctx_hidden = defaultdict(int)
        self.name_decoys = 0
        self.name_decoys_flagged = 0

    def add(self, case: dict, preds: list[dict]):
        text, decoys = case["text"], case.get("decoys", [])
        ctx_preds = [p for p in preds if p.get("label") in CONTEXT_LABELS]
        for g in case["spans"]:
            if g["label"] in CONTEXT_LABELS:
                self.ctx_gold[g["label"]] += 1
                self.ctx_hidden[g["label"]] += hidden_state(text, g, preds)[0]
        for d in decoys:
            if d.get("kind") in NAME_DECOYS:
                self.name_decoys += 1
                self.name_decoys_flagged += any(_overlap(d, p) > 0 for p in ctx_preds)
        # From here on: the 14 ID types. A name or address prediction still hides text but has no ID label.
        gold = [g for g in case["spans"] if g["label"] in LABELS]
        decoys = [d for d in decoys if d.get("kind") not in NAME_DECOYS]
        preds = [{**p, "label": None} if p.get("label") in CONTEXT_LABELS else p for p in preds]
        typed = [p for p in preds if p.get("label")]
        exact, over = match_case(gold, preds)
        for store, pairs in ((self.ex, exact), (self.ov, over)):
            mg = {gi for gi, _ in pairs}
            mp = {pj for _, pj in pairs}
            for gi, g in enumerate(gold):
                store[g["label"]][0 if gi in mg else 2] += 1
            for pj, p in enumerate(preds):
                if p.get("label") and pj not in mp:
                    store[p["label"]][1] += 1
        all_hidden = True
        for g in gold:
            full, any_ = hidden_state(text, g, preds)
            self.gold[g["label"]] += 1
            self.hidden[g["label"]] += full
            self.touched[g["label"]] += any_
            all_hidden &= full
        if gold:
            self.cases_pii += 1
            self.cases_hidden += all_hidden
        for d in decoys:
            self.decoys += 1
            self.decoys_as_id += any(_overlap(d, p) > 0 for p in typed)
            if d.get("kind") not in OPTIONAL_DECOYS:
                self.decoys_hideable += 1
                self.decoys_flagged += wrongly_flagged(d, preds)
        if not gold:
            self.neg_cases += 1
            self.neg_flagged += bool(typed)

    def summary(self, labels=None) -> dict:
        labels = labels or LABELS
        def agg(store):
            tp = sum(store[l][0] for l in store)
            fp = sum(store[l][1] for l in store)
            fn = sum(store[l][2] for l in store)
            return prf(tp, fp, fn)
        ng = sum(self.gold.values())
        out = {
            "exact": agg(self.ex),
            "overlap": agg(self.ov),
            "gold_spans": ng,
            "hidden_recall": round(sum(self.hidden.values()) / ng, 4) if ng else None,
            "touched_recall": round(sum(self.touched.values()) / ng, 4) if ng else None,
            "right_label_rate": round(sum(v[0] for v in self.ov.values()) / sum(self.touched.values()), 4)
            if sum(self.touched.values()) else None,
            "cases_with_pii": self.cases_pii,
            "cases_fully_hidden": round(self.cases_hidden / self.cases_pii, 4) if self.cases_pii else None,
            "decoys": self.decoys,
            "decoy_flag_rate": round(self.decoys_flagged / self.decoys_hideable, 4) if self.decoys_hideable else None,
            "decoy_flag_rate_as_id": round(self.decoys_as_id / self.decoys, 4) if self.decoys else None,
            "negative_cases": self.neg_cases,
            "negative_flag_rate": round(self.neg_flagged / self.neg_cases, 4) if self.neg_cases else None,
            "names": self.ctx_gold["PERSON"],
            "names_hidden": round(self.ctx_hidden["PERSON"] / self.ctx_gold["PERSON"], 4) if self.ctx_gold["PERSON"] else None,
            "addresses": self.ctx_gold["ADDRESS"],
            "addresses_hidden": round(self.ctx_hidden["ADDRESS"] / self.ctx_gold["ADDRESS"], 4) if self.ctx_gold["ADDRESS"] else None,
            "name_lookalike_flag_rate": round(self.name_decoys_flagged / self.name_decoys, 4) if self.name_decoys else None,
        }
        return out

    def per_label(self) -> dict:
        res = {}
        for l in LABELS:
            res[l] = {
                "exact": prf(*self.ex[l]),
                "overlap": prf(*self.ov[l]),
                "gold_spans": self.gold[l],
                "hidden_recall": round(self.hidden[l] / self.gold[l], 4) if self.gold[l] else None,
            }
        return res


def score(cases: list[dict], preds: dict[str, list[dict]], min_score: float | None = None) -> dict:
    overall, by_cat, by_lang = Tally(), defaultdict(Tally), defaultdict(Tally)
    for c in cases:
        p = preds.get(c["id"], [])
        if min_score is not None:
            p = [x for x in p if x.get("score") is None or x["score"] >= min_score]
        overall.add(c, p)
        by_cat[c["category"]].add(c, p)
        if c["category"] == "indic_script":
            by_lang[c["lang"]].add(c, p)
    return {
        "overall": overall.summary(),
        "per_label": overall.per_label(),
        "per_category": {k: v.summary() for k, v in by_cat.items()},
        "per_language": {k: v.summary() for k, v in by_lang.items()},
    }
