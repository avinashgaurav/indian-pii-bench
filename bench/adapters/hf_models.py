"""Hugging Face models that are not plain GLiNER: OpenAI Privacy Filter, GLiNER2 Privacy Filter and Chitragupta.

All run locally on CPU with the settings their model cards show. Each is pinned to one model revision.
"""
from __future__ import annotations

import sys

from .base import Adapter, SkipAdapter


def snapshot(repo: str, revision: str, patterns: list[str]) -> str:
    from huggingface_hub import snapshot_download
    return snapshot_download(repo, revision=revision, allow_patterns=patterns, ignore_patterns=["onnx/*", "original/*"])


class OpenAIPrivacyFilterAdapter(Adapter):
    """openai/privacy-filter, decoded the way OpenAI's own tool does it. It has 8 broad labels and none for Indian IDs.

    `account_number` is its only label for ID and account numbers, so it is mapped to BANK_ACCOUNT. An Aadhaar or
    PAN it marks as `account_number` counts as hidden, but as the wrong type. Judge it on "hidden", not typed F1.
    """
    name = "openai-privacy-filter"
    repo, revision = "openai/privacy-filter", "7ffa9a043d54d1be65afb281eddf0ffbe629385b"
    supported = ["BANK_ACCOUNT", "CARD", "IN_PHONE", "EMAIL", "PERSON", "ADDRESS"]
    label_map = {"account_number": "BANK_ACCOUNT", "private_phone": "IN_PHONE", "private_email": "EMAIL",
                 "private_person": "PERSON", "private_address": "ADDRESS"}

    def check(self):
        try:
            import transformers  # noqa: F401
        except Exception as e:  # pragma: no cover
            raise SkipAdapter(f"transformers not installed: {e}")

    def predict(self, texts):
        import torch
        from transformers import AutoModelForTokenClassification, AutoTokenizer
        path = snapshot(self.repo, self.revision, ["*.json", "model.safetensors"])
        tok = AutoTokenizer.from_pretrained(path)
        model = AutoModelForTokenClassification.from_pretrained(path).eval()
        tags = [model.config.id2label[i] for i in range(model.config.num_labels)]
        out = []
        for t in texts:
            enc = tok(t, return_tensors="pt", return_offsets_mapping=True)
            offsets = enc.pop("offset_mapping")[0].tolist()
            with torch.no_grad():
                logp = model(**enc).logits[0].float().log_softmax(-1)
            spans, start = [], None
            for (a, b), i in zip(offsets, best_tag_path(logp, tags)):
                kind, _, label = tags[i].partition("-")
                if kind in ("B", "S"):
                    start = a
                if kind in ("E", "S"):
                    spans.append(trim(t, self.span(start, b, label)))
            out.append([s for s in spans if s["start"] < s["end"]])
        return out


def tag_can_follow(prev: str, nxt: str) -> bool:
    """B and I must go on to I or E of the same label. O, E and S must go on to O, B or S."""
    p, _, plabel = prev.partition("-")
    n, _, nlabel = nxt.partition("-")
    return n in ("I", "E") and plabel == nlabel if p in ("B", "I") else n in ("O", "B", "S")


def best_tag_path(logp, tags: list[str]) -> list[int]:
    """The most likely valid tag sequence (Viterbi), as in OpenAI's own `opf` tool with its default settings.

    Taking the best tag for each token alone, as the plain transformers pipeline does, cuts IDs short.
    """
    import torch
    no = -1e9
    step = torch.tensor([[0.0 if tag_can_follow(p, n) else no for n in tags] for p in tags])
    first = torch.tensor([0.0 if t[0] in "OBS" else no for t in tags])
    last = torch.tensor([0.0 if t[0] in "OES" else no for t in tags])
    score, back = logp[0] + first, []
    for row in logp[1:]:
        best, prev = (score.unsqueeze(1) + step).max(0)
        score = best + row
        back.append(prev)
    path = [int((score + last).argmax())]
    for prev in reversed(back):
        path.append(int(prev[path[-1]]))
    return path[::-1]


def trim(text: str, s: dict) -> dict:
    """Drop spaces at the edges of a span (its tokens include the space before a word)."""
    while s["start"] < s["end"] and text[s["start"]].isspace():
        s["start"] += 1
    while s["end"] > s["start"] and text[s["end"] - 1].isspace():
        s["end"] -= 1
    return s


class Gliner2Adapter(Adapter):
    """fastino/gliner2-privacy-filter-PII-multi, threshold 0.5 as in its model card.

    `native`: the labels its card lists that fit an ID, account, contact detail, name or address.
    `prompts`: the same plain-English names we give the other GLiNER models.
    """
    repo, revision = "fastino/gliner2-privacy-filter-PII-multi", "bb79244e189b0b5ae62b0abe00922b5931800864"
    NATIVE = {
        "email": "EMAIL", "phone_number": "IN_PHONE", "government_id": None, "national_id_number": "AADHAAR",
        "passport_number": "PASSPORT", "drivers_license_number": "DRIVING_LICENCE", "license_number": None,
        "tax_id": "PAN", "tax_number": "GSTIN", "bank_account": "BANK_ACCOUNT", "account_number": "BANK_ACCOUNT",
        "routing_number": "IFSC", "payment_card": "CARD", "card_number": "CARD", "account_id": None,
        "sensitive_account_id": None, "person": "PERSON", "address": "ADDRESS",
    }

    def __init__(self, labels: str = "native"):
        from .gliner_adapter import PROMPT_LABELS
        self.label_map = self.NATIVE if labels == "native" else PROMPT_LABELS
        self.supported = sorted({v for v in self.label_map.values() if v})
        self.name = "gliner2-privacy-filter" + ("" if labels == "native" else "-prompts")

    def check(self):
        try:
            import gliner2  # noqa: F401
        except Exception as e:  # pragma: no cover
            raise SkipAdapter(f"gliner2 not installed: {e}")

    def predict(self, texts):
        from gliner2 import GLiNER2
        model = GLiNER2.from_pretrained(snapshot(self.repo, self.revision, ["*.json", "*.safetensors", "*.model"]))
        out = []
        for t in texts:
            ents = model.extract_entities(t, list(self.label_map), threshold=0.5, include_confidence=True,
                                          include_spans=True)["entities"]
            out.append([self.span(e["start"], e["end"], lab, e["confidence"]) for lab, es in ents.items() for e in es])
        return out


class ChitraguptaAdapter(Adapter):
    """LatentAILabs/chitragupta-pii-indic: an Indian-language tagger plus its own rule layer.

    Runs the Python files shipped inside the model repo, at the pinned revision (read before pinning).
    """
    name = "chitragupta"
    repo, revision = "LatentAILabs/chitragupta-pii-indic", "ad42bdadf9f4ec9884c4bdbf3c1b710ee52aa795"
    supported = ["AADHAAR", "PAN", "GSTIN", "UPI", "IFSC", "BANK_ACCOUNT", "IN_PHONE", "PASSPORT", "VOTER_ID",
                 "DRIVING_LICENCE", "VEHICLE_REG", "EMAIL", "CARD", "PERSON", "ADDRESS"]
    label_map = {**{l: l for l in supported}, "UPI_ID": "UPI", "PHONE": "IN_PHONE", "CARD_NUMBER": "CARD"}

    def check(self):
        try:
            import transformers  # noqa: F401
        except Exception as e:  # pragma: no cover
            raise SkipAdapter(f"transformers not installed: {e}")

    def predict(self, texts):
        path = snapshot(self.repo, self.revision, ["*.json", "*.safetensors", "*.py", "*.model"])
        sys.path.insert(0, path)
        try:
            from chitragupta import Chitragupta
        finally:
            sys.path.remove(path)
        model = Chitragupta(path, device="cpu")
        return [[self.span(e["start"], e["end"], e["label"]) for e in model.detect(t)] for t in texts]
