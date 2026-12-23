"""Google Cloud Sensitive Data Protection (DLP) inspect_content. Paid. Not run in v0.

Env vars: GOOGLE_APPLICATION_CREDENTIALS (path to a service account JSON key), GOOGLE_CLOUD_PROJECT.
IAM role needed: roles/dlp.user (or a custom role with only dlp.inspectFindings... see docs/CLOUD_SETUP.md).
We ask for the India infoTypes plus the common global ones that match a benchmark label. Findings use
codepoint ranges, which match Python string indices.
"""
from __future__ import annotations

import os

from .base import Adapter, SkipAdapter, require_env
from .cloud_common import keyword_label, with_retry

INFO_TYPES = {
    "INDIA_AADHAAR_INDIVIDUAL": "AADHAAR",
    "INDIA_PAN_INDIVIDUAL": "PAN",
    "INDIA_GST_INDIVIDUAL": "GSTIN",
    "INDIA_PASSPORT": "PASSPORT",
    "EMAIL_ADDRESS": "EMAIL",
    "PHONE_NUMBER": "IN_PHONE",
    "CREDIT_CARD_NUMBER": "CARD",
    "PASSPORT": "PASSPORT",
    "IBAN_CODE": "BANK_ACCOUNT",
    "FINANCIAL_ACCOUNT_NUMBER": "BANK_ACCOUNT",
    # Asked for so that redaction coverage is fair (they hide text even without a benchmark label).
    "PERSON_NAME": None,
    "STREET_ADDRESS": None,
    "DATE_OF_BIRTH": None,
}


class GoogleDlpAdapter(Adapter):
    name = "google-dlp"
    paid = True
    label_map = INFO_TYPES
    supported = ["AADHAAR", "PAN", "GSTIN", "PASSPORT", "EMAIL", "IN_PHONE", "CARD", "BANK_ACCOUNT"]

    def __init__(self, client=None, project: str | None = None):
        self._client, self._project = client, project

    def check(self):
        if self._client is not None:
            return
        require_env("GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_CLOUD_PROJECT")
        try:
            import google.cloud.dlp_v2  # noqa: F401
        except ImportError as e:
            raise SkipAdapter(f"google-cloud-dlp not installed: {e}")

    def map_label(self, raw):
        return INFO_TYPES[raw] if raw in INFO_TYPES else keyword_label(raw)

    def client(self):
        if self._client is None:
            from google.cloud import dlp_v2
            self._client = dlp_v2.DlpServiceClient()
        return self._client

    def request(self, text: str) -> dict:
        project = self._project or os.environ["GOOGLE_CLOUD_PROJECT"]
        return {
            "parent": f"projects/{project}/locations/global",
            "inspect_config": {
                "info_types": [{"name": n} for n in INFO_TYPES],
                "min_likelihood": "POSSIBLE",
                "include_quote": False,
                "limits": {"max_findings_per_request": 0},
            },
            "item": {"value": text},
        }

    def predict(self, texts):
        c = self.client()
        out = []
        for t in texts:
            resp = with_retry(lambda: c.inspect_content(request=self.request(t)))
            spans = []
            for f in resp.result.findings:
                r = f.location.codepoint_range
                spans.append(self.span(r.start, r.end, f.info_type.name, None))
            out.append(spans)
        return out


def list_india_info_types():
    """Print India infoTypes the API knows (infoTypes.list, no content inspected). Run before the first paid run
    to confirm the INFO_TYPES names above still exist."""
    from google.cloud import dlp_v2
    resp = dlp_v2.DlpServiceClient().list_info_types(request={"parent": "locations/global"})
    for it in resp.info_types:
        if it.name.startswith("INDIA") or it.name in INFO_TYPES:
            print(it.name, "-", it.display_name)
    known = {it.name for it in resp.info_types}
    missing = [n for n in INFO_TYPES if n not in known]
    print("missing from API:", missing or "none")


if __name__ == "__main__":
    list_india_info_types()
