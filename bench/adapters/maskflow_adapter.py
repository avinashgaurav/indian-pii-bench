"""maskflow (PyPI maskflow-sdk): Indian and international rules plus a small spaCy model for names. Default settings."""
from __future__ import annotations

from .base import Adapter, SkipAdapter


class MaskflowAdapter(Adapter):
    name = "maskflow"
    supported = ["AADHAAR", "PAN", "GSTIN", "UPI", "IFSC", "BANK_ACCOUNT", "IN_PHONE", "PASSPORT", "VOTER_ID",
                 "DRIVING_LICENCE", "VEHICLE_REG", "EMAIL", "CARD", "PERSON", "ADDRESS"]
    label_map = {
        "AADHAAR": "AADHAAR", "AADHAAR_MASKED": "AADHAAR", "PAN": "PAN", "GSTIN": "GSTIN", "UPI_VPA": "UPI",
        "IFSC": "IFSC", "BANK_ACCOUNT_IN": "BANK_ACCOUNT", "INDIAN_MOBILE": "IN_PHONE", "PHONE": "IN_PHONE",
        "INDIAN_PASSPORT": "PASSPORT", "VOTER_ID": "VOTER_ID", "DRIVING_LICENCE": "DRIVING_LICENCE",
        "VEHICLE_REG": "VEHICLE_REG", "EMAIL": "EMAIL", "CREDIT_CARD": "CARD",
        "PERSON_NAME": "PERSON", "INDIAN_ADDRESS": "ADDRESS",
    }

    def check(self):
        try:
            import maskflow  # noqa: F401
            import spacy
            spacy.util.get_package_path("en_core_web_sm")
        except Exception as e:  # pragma: no cover
            raise SkipAdapter(f"maskflow-sdk or en_core_web_sm not installed: {e}")

    def predict(self, texts):
        from maskflow import detect
        return [[self.span(s.start, s.end, str(s.entity_type), s.score) for s in detect(t)] for t in texts]
