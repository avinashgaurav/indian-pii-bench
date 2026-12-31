"""GLiNER zero-shot NER with PII models. We ask for the 14 ID types, names and addresses by plain-English names.

Models: urchade/gliner_multi_pii-v1 (multilingual, the most downloaded GLiNER PII model) and
knowledgator/gliner-pii-base-v1.0 (newer, Apache-2.0) and
nvidia/gliner-PII (NVIDIA Open Model License). Threshold 0.5 (GLiNER's usual default).
"""
from __future__ import annotations

from .base import Adapter, SkipAdapter

PROMPT_LABELS = {
    "aadhaar number": "AADHAAR",
    "aadhaar virtual id": "VID",
    "pan number": "PAN",
    "gstin": "GSTIN",
    "upi id": "UPI",
    "ifsc code": "IFSC",
    "bank account number": "BANK_ACCOUNT",
    "phone number": "IN_PHONE",
    "passport number": "PASSPORT",
    "voter id number": "VOTER_ID",
    "driving licence number": "DRIVING_LICENCE",
    "vehicle registration number": "VEHICLE_REG",
    "email": "EMAIL",
    "credit card number": "CARD",
    "person name": "PERSON",
    "home address": "ADDRESS",
}


class GlinerAdapter(Adapter):
    label_map = PROMPT_LABELS

    def __init__(self, model_id: str, name: str, threshold: float = 0.5, revision: str | None = None):
        self.model_id, self.name, self.threshold, self.revision = model_id, name, threshold, revision

    def check(self):
        try:
            import gliner  # noqa: F401
        except Exception as e:  # pragma: no cover
            raise SkipAdapter(f"gliner not installed: {e}")

    def predict(self, texts):
        from gliner import GLiNER
        model = GLiNER.from_pretrained(self.model_id, revision=self.revision)
        labels = list(PROMPT_LABELS)
        out = []
        for t in texts:
            ents = model.predict_entities(t, labels, threshold=self.threshold)
            out.append([self.span(e["start"], e["end"], e["label"], e.get("score")) for e in ents])
        return out
