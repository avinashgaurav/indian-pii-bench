"""Azure AI Language PII detection (azure-ai-textanalytics). Paid. Not run in v0.

Env vars: AZURE_LANGUAGE_ENDPOINT (https://<name>.cognitiveservices.azure.com/), AZURE_LANGUAGE_KEY.
Offsets requested as Unicode code points (string_index_type="UnicodeCodePoint") to match Python indices.
Language: "en" for every case (the multilingual PII model is called the same way users would call it).
"""
from __future__ import annotations

from .base import Adapter, SkipAdapter, require_env
from .cloud_common import keyword_label, with_retry

BATCH = 5  # documents per request for PII (service limit)


class AzureLanguageAdapter(Adapter):
    name = "azure-language"
    paid = True
    supported = ["AADHAAR", "PAN", "PASSPORT", "DRIVING_LICENCE", "EMAIL", "IN_PHONE", "CARD", "BANK_ACCOUNT"]

    def __init__(self, client=None):
        self._client = client

    def check(self):
        if self._client is not None:
            return
        require_env("AZURE_LANGUAGE_ENDPOINT", "AZURE_LANGUAGE_KEY")
        try:
            import azure.ai.textanalytics  # noqa: F401
        except ImportError as e:
            raise SkipAdapter(f"azure-ai-textanalytics not installed: {e}")

    def map_label(self, raw):
        return {"Person": "PERSON", "Address": "ADDRESS"}.get(raw) or keyword_label(raw)

    def client(self):
        if self._client is None:
            import os
            from azure.ai.textanalytics import TextAnalyticsClient
            from azure.core.credentials import AzureKeyCredential
            self._client = TextAnalyticsClient(os.environ["AZURE_LANGUAGE_ENDPOINT"],
                                               AzureKeyCredential(os.environ["AZURE_LANGUAGE_KEY"]))
        return self._client

    def predict(self, texts):
        c = self.client()
        out = []
        for i in range(0, len(texts), BATCH):
            chunk = texts[i:i + BATCH]
            docs = with_retry(lambda: c.recognize_pii_entities(chunk, language="en", string_index_type="UnicodeCodePoint"))
            for d in docs:
                if getattr(d, "is_error", False):
                    raise RuntimeError(f"azure error: {d.error}")
                out.append([self.span(e.offset, e.offset + e.length, e.category, e.confidence_score) for e in d.entities])
        return out
