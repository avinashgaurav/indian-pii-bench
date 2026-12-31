"""Benchmark labels. Every adapter maps its own labels onto these (or to None = not an Indian PII label here)."""

LABELS = [
    "AADHAAR", "VID", "PAN", "GSTIN", "UPI", "IFSC", "BANK_ACCOUNT", "IN_PHONE",
    "PASSPORT", "VOTER_ID", "DRIVING_LICENCE", "VEHICLE_REG", "EMAIL", "CARD",
]
# Scored on their own, never mixed into the main numbers.
CONTEXT_LABELS = ["PERSON", "ADDRESS"]
ALL_LABELS = LABELS + CONTEXT_LABELS
