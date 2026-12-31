"""Microsoft Presidio (presidio-analyzer), default recognizers plus every Indian recognizer it ships.

The Indian recognizers (IN_AADHAAR, IN_PAN, IN_GSTIN, IN_VOTER, IN_PASSPORT, IN_VEHICLE_REGISTRATION) are disabled
in Presidio's default config, so we add them by hand. spaCy model: en_core_web_lg (Presidio's default).
Presidio has no UPI, IFSC or Indian bank account recognizer.

All spans are kept with their score. The scorer reports two rows: every span (Presidio's default threshold is 0)
and spans with score >= 0.5.
"""
from __future__ import annotations

from .base import Adapter, SkipAdapter

LABEL_MAP = {
    "IN_AADHAAR": "AADHAAR",
    "IN_PAN": "PAN",
    "IN_GSTIN": "GSTIN",
    "IN_VOTER": "VOTER_ID",
    "IN_PASSPORT": "PASSPORT",
    "IN_VEHICLE_REGISTRATION": "VEHICLE_REG",
    "EMAIL_ADDRESS": "EMAIL",
    "PHONE_NUMBER": "IN_PHONE",
    "CREDIT_CARD": "CARD",
    # Generic or foreign recognizers that still catch the same thing. Mapped so the tool gets credit.
    "US_BANK_NUMBER": "BANK_ACCOUNT",
    "IBAN_CODE": "BANK_ACCOUNT",
    "US_DRIVER_LICENSE": "DRIVING_LICENCE",
    "US_PASSPORT": "PASSPORT",
    "PERSON": "PERSON",
    "LOCATION": "ADDRESS",  # the closest it has: cities and areas, not full addresses
}


class PresidioAdapter(Adapter):
    name = "presidio"
    label_map = LABEL_MAP
    supported = ["AADHAAR", "PAN", "GSTIN", "VOTER_ID", "PASSPORT", "VEHICLE_REG", "EMAIL", "IN_PHONE", "CARD", "PERSON"]

    def check(self):
        try:
            import presidio_analyzer  # noqa: F401
            import spacy
            spacy.util.get_package_path("en_core_web_lg")
        except Exception as e:  # pragma: no cover
            raise SkipAdapter(f"presidio or en_core_web_lg not installed: {e}")

    def _engine(self):
        from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
        from presidio_analyzer.nlp_engine import NlpEngineProvider
        from presidio_analyzer.predefined_recognizers import (
            InAadhaarRecognizer, InGstinRecognizer, InPanRecognizer, InPassportRecognizer,
            InVehicleRegistrationRecognizer, InVoterRecognizer,
        )
        nlp = NlpEngineProvider(nlp_configuration={
            "nlp_engine_name": "spacy", "models": [{"lang_code": "en", "model_name": "en_core_web_lg"}],
        }).create_engine()
        registry = RecognizerRegistry()
        registry.load_predefined_recognizers(nlp_engine=nlp, languages=["en"])
        have = {r.name for r in registry.recognizers}
        for cls in (InAadhaarRecognizer, InPanRecognizer, InGstinRecognizer, InVoterRecognizer,
                    InPassportRecognizer, InVehicleRegistrationRecognizer):
            rec = cls()
            if rec.name not in have:
                registry.add_recognizer(rec)
        return AnalyzerEngine(registry=registry, nlp_engine=nlp, supported_languages=["en"])

    def predict(self, texts):
        engine = self._engine()
        out = []
        for t in texts:
            res = engine.analyze(text=t, language="en")
            out.append([self.span(r.start, r.end, r.entity_type, r.score) for r in res])
        return out
