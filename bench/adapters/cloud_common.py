"""Shared helpers for the paid cloud adapters."""
from __future__ import annotations

import re
import time
from typing import Optional

# Ordered keyword rules: the first rule whose pattern matches the normalised native label wins.
# Keyword rules (not only exact names) keep the mapping working if a provider renames or adds a category.
KEYWORD_RULES = [
    (r"aadhaar|uniqueidentification", "AADHAAR"),
    (r"permanentaccount|\bpan\b", "PAN"),
    (r"\bgst", "GSTIN"),
    (r"voter", "VOTER_ID"),
    (r"passport", "PASSPORT"),
    (r"driv", "DRIVING_LICENCE"),
    (r"licenseplate|licence_plate|license_plate", "VEHICLE_REG"),
    (r"email", "EMAIL"),
    (r"phone", "IN_PHONE"),
    (r"credit|debitnumber|credit_debit_number|cardnumber", "CARD"),
    (r"bankaccount|bank_account|bankingaccount|financial_account|iban", "BANK_ACCOUNT"),
]
NEVER = re.compile(r"cvv|expiry|routing|swift|nrega", re.I)


def keyword_label(raw: str) -> Optional[str]:
    if NEVER.search(raw):
        return None
    norm = raw.lower()
    for pat, lab in KEYWORD_RULES:
        if re.search(pat, norm):
            return lab
    return None


def with_retry(fn, tries: int = 5, base: float = 1.0):
    for i in range(tries):
        try:
            return fn()
        except Exception as e:  # throttling, transient network errors
            if i == tries - 1:
                raise
            time.sleep(base * 2 ** i)
            last = e  # noqa: F841
