"""Dry-run cost estimate for running the paid adapters over the dataset. Calls nothing.

    python -m bench.cost [--runs 3]

ESTIMATE ONLY. Prices were read on 2026-12-23 from the public pages below; check them before you spend money.
  AWS Comprehend:  https://aws.amazon.com/comprehend/pricing/
  Google DLP:      https://cloud.google.com/sensitive-data-protection/pricing
  Azure Language:  https://azure.microsoft.com/en-us/pricing/details/cognitive-services/language-service/
"""
from __future__ import annotations

import argparse
import math

from .run import load_cases

# AWS: DetectPiiEntities, 1 unit = 100 characters, 3-unit minimum per request, $0.0001 per unit (first 10M units).
# Unit size and minimum confirmed on the AWS page; the $0.0001 rate seen via a third-party summary of that page.
AWS_PER_UNIT = 0.0001
AWS_MIN_UNITS = 3
AWS_FREE_UNITS = 50_000  # free tier: 50K units per API per month (first 12 months for new accounts)
# Google: content inspection, first 1 GiB per month free, then $3.00 per GiB, 1 KB minimum per request.
GCP_PER_GB = 3.00
GCP_FREE_GB = 1.0
GCP_MIN_BYTES = 1024
# Azure: PII detection, 1 text record = up to 1,000 characters, 5,000 records free per month (F0; whether PII
# shares that allowance is unclear on the page).
# The Standard price per 1,000 records is shown masked on the public page; $1.00 is the long-standing list price
# and is UNVERIFIED here. Use the Azure pricing calculator for your region.
AZURE_PER_1000 = 1.00
AZURE_FREE_RECORDS = 5_000


def estimate(texts: list[str], runs: int = 1) -> dict:
    chars = [len(t) for t in texts]
    aws_units = sum(max(AWS_MIN_UNITS, math.ceil(c / 100)) for c in chars) * runs
    gcp_bytes = sum(max(GCP_MIN_BYTES, len(t.encode("utf-8"))) for t in texts) * runs
    az_records = sum(max(1, math.ceil(c / 1000)) for c in chars) * runs
    gcp_gb = gcp_bytes / 2**30
    return {
        "requests": len(texts) * runs,
        "aws": {"units": aws_units, "list_usd": round(aws_units * AWS_PER_UNIT, 4),
                "after_free_tier_usd": round(max(0, aws_units - AWS_FREE_UNITS) * AWS_PER_UNIT, 4)},
        "google": {"bytes": gcp_bytes, "list_usd": round(gcp_gb * GCP_PER_GB, 6),
                   "after_free_tier_usd": round(max(0.0, gcp_gb - GCP_FREE_GB) * GCP_PER_GB, 6)},
        "azure": {"text_records": az_records, "list_usd": round(az_records / 1000 * AZURE_PER_1000, 4),
                  "after_free_tier_usd": round(max(0, az_records - AZURE_FREE_RECORDS) / 1000 * AZURE_PER_1000, 4)},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=1, help="how many full passes over the dataset")
    a = ap.parse_args()
    texts = [c["text"] for c in load_cases()]
    e = estimate(texts, a.runs)
    print(f"ESTIMATE for {e['requests']} requests ({len(texts)} cases x {a.runs} run(s)); prices as of 2026-12-23")
    print(f"  AWS Comprehend  {e['aws']['units']:>8} units    list ${e['aws']['list_usd']:.2f}   after free tier ${e['aws']['after_free_tier_usd']:.2f}")
    print(f"  Google DLP      {e['google']['bytes']:>8} billable bytes   list ${e['google']['list_usd']:.4f}  after free tier ${e['google']['after_free_tier_usd']:.2f}")
    print(f"  Azure Language  {e['azure']['text_records']:>8} records  list ${e['azure']['list_usd']:.2f}   after free tier ${e['azure']['after_free_tier_usd']:.2f}  (Azure rate unverified)")


if __name__ == "__main__":
    main()
