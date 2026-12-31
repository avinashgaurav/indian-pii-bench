"""AWS Comprehend DetectPiiEntities. Paid. Not run in v0.

Env vars: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION (e.g. ap-south-1).
IAM permission needed: comprehend:DetectPiiEntities only.
DetectPiiEntities supports English and Spanish only, so every case is sent with LanguageCode "en", including
Hindi and other Indic text. Offsets come back as character offsets.
"""
from __future__ import annotations

import os

from .base import Adapter, SkipAdapter, require_env
from .cloud_common import keyword_label, with_retry

EXPLICIT = {
    "IN_AADHAAR": "AADHAAR",
    "IN_PERMANENT_ACCOUNT_NUMBER": "PAN",
    "IN_VOTER_NUMBER": "VOTER_ID",
    "IN_NREGA": None,
    "PASSPORT_NUMBER": "PASSPORT",
    "DRIVER_ID": "DRIVING_LICENCE",
    "LICENSE_PLATE": "VEHICLE_REG",
    "EMAIL": "EMAIL",
    "PHONE": "IN_PHONE",
    "CREDIT_DEBIT_NUMBER": "CARD",
    "BANK_ACCOUNT_NUMBER": "BANK_ACCOUNT",
    "INTERNATIONAL_BANK_ACCOUNT_NUMBER": "BANK_ACCOUNT",
    "NAME": "PERSON",
    "ADDRESS": "ADDRESS",
}


class AwsComprehendAdapter(Adapter):
    name = "aws-comprehend"
    paid = True
    label_map = EXPLICIT
    supported = ["AADHAAR", "PAN", "VOTER_ID", "PASSPORT", "DRIVING_LICENCE", "VEHICLE_REG", "EMAIL", "IN_PHONE",
                 "CARD", "BANK_ACCOUNT"]

    def __init__(self, client=None):
        self._client = client  # tests pass a fake

    def check(self):
        if self._client is not None:
            return
        require_env("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY")
        if not (os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION")):
            raise SkipAdapter("missing env vars: AWS_REGION")
        try:
            import boto3  # noqa: F401
        except ImportError as e:
            raise SkipAdapter(f"boto3 not installed: {e}")

    def map_label(self, raw):
        return EXPLICIT[raw] if raw in EXPLICIT else keyword_label(raw)

    def client(self):
        if self._client is None:
            import boto3
            self._client = boto3.client("comprehend", region_name=os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION"))
        return self._client

    def predict(self, texts):
        c = self.client()
        out = []
        for t in texts:
            r = with_retry(lambda: c.detect_pii_entities(Text=t, LanguageCode="en"))
            out.append([self.span(e["BeginOffset"], e["EndOffset"], e["Type"], e.get("Score")) for e in r.get("Entities", [])])
        return out
