# Leaderboard (v0, free tools only; cloud results pending)

Dataset: 840 synthetic cases, 1268 PII spans, 188 look-alike decoys. All numbers are percentages. See README for what each metric means.

- **Hidden**: share of PII spans fully covered by the tool's output (any label). The redaction number.
- **Hidden, supported labels**: the same, counting only the labels the tool says it handles (n/14 shown).
- **Typed P / R / F1**: label must match and spans must overlap.
- **Exact F1**: label and both span edges must match.
- **Decoy flags**: share of look-alikes (failed checksums, order ids, PNRs...) the tool flagged. Lower is better.
- **Clean negatives flagged**: share of PII-free cases where the tool flagged anything. Lower is better.

## Overall

| Tool | Hidden | Hidden, supported labels | Cases fully hidden | Typed P | Typed R | Typed F1 | Exact F1 | Decoy flags | Clean negatives flagged |
|---|---|---|---|---|---|---|---|---|---|
| indimask | 86.4 | 86.4 (14/14) | 78.9 | 97.4 | 86.3 | 91.5 | 91.0 | 6.4 | 9.6 |
| regex-baseline | 80.1 | 80.1 (14/14) | 69.2 | 75.9 | 71.1 | 73.5 | 72.9 | 58.5 | 83.2 |
| gliner-multi-pii | 79.5 | 79.5 (14/14) | 67.7 | 83.0 | 69.1 | 75.4 | 67.9 | 3.2 | 4.8 |
| presidio | 62.2 | 80.2 (9/14) | 43.6 | 38.5 | 56.0 | 45.6 | 42.3 | 61.2 | 76.0 |
| gliner-knowledgator-pii | 57.5 | 57.5 (14/14) | 39.9 | 64.0 | 41.5 | 50.3 | 49.7 | 32.5 | 45.6 |
| presidio@0.5 | 45.7 | 65.8 (9/14) | 27.4 | 93.3 | 35.4 | 51.3 | 50.5 | 6.9 | 10.4 |
| taintwall | 45.4 | 74.5 (7/14) | 27.8 | 97.5 | 45.7 | 62.2 | 61.9 | 3.7 | 5.6 |

## Per label: hidden (share of spans fully covered)

| Label | n | indimask | regex-baseline | gliner-multi-pii | presidio | gliner-knowledgator-pii | presidio@0.5 | taintwall |
|---|---|---|---|---|---|---|---|---|
| AADHAAR | 124 | 91.1 | 79.8 | 99.2 | 77.4 | 31.4 | 76.6 | 68.5 |
| VID | 44 | 59.1 | 81.8 | 40.9 | 45.5 | 25.0 | 22.7 | 59.1 |
| PAN | 104 | 83.7 | 74.0 | 98.1 | 84.6 | 66.3 | 84.6 | 83.7 |
| GSTIN | 44 | 75.0 | 75.0 | 86.4 | 75.0 | 47.7 | 75.0 | 0.0 |
| UPI | 162 | 92.6 | 84.6 | 63.6 | 22.8 | 55.6 | 21.0 | 94.4 |
| IFSC | 135 | 90.4 | 85.9 | 87.4 | 21.5 | 23.0 | 20.7 | 91.8 |
| BANK_ACCOUNT | 149 | 87.9 | 81.9 | 69.8 | 76.5 | 61.7 | 18.8 | 43.0 |
| IN_PHONE | 179 | 91.6 | 71.0 | 76.0 | 97.2 | 63.7 | 59.2 | 0.0 |
| PASSPORT | 44 | 75.0 | 75.0 | 100.0 | 75.0 | 90.9 | 6.8 | 0.0 |
| VOTER_ID | 44 | 75.0 | 75.0 | 50.0 | 81.8 | 54.5 | 70.5 | 0.0 |
| DRIVING_LICENCE | 49 | 87.8 | 87.8 | 73.5 | 6.1 | 73.5 | 0.0 | 0.0 |
| VEHICLE_REG | 49 | 81.6 | 81.6 | 75.5 | 24.5 | 77.5 | 24.5 | 0.0 |
| EMAIL | 86 | 88.4 | 88.4 | 97.7 | 88.4 | 95.3 | 88.4 | 0.0 |
| CARD | 55 | 80.0 | 80.0 | 78.2 | 67.3 | 76.4 | 65.5 | 67.3 |

## Per label: typed F1 (overlap)

| Label | indimask | regex-baseline | gliner-multi-pii | presidio | gliner-knowledgator-pii | presidio@0.5 | taintwall |
|---|---|---|---|---|---|---|---|
| AADHAAR | 95.4 | 61.7 | 93.9 | 81.4 | 24.4 | 81.4 | 80.2 |
| VID | 73.2 | 0.0 | 27.5 | 0.0 | 10.0 | 0.0 | 74.3 |
| PAN | 88.8 | 82.8 | 92.3 | 35.4 | 57.5 | 88.8 | 88.8 |
| GSTIN | 85.7 | 75.0 | 91.8 | 75.0 | 0.0 | 75.0 | 0.0 |
| UPI | 97.1 | 92.4 | 37.0 | 0.0 | 0.0 | 0.0 | 97.8 |
| IFSC | 94.9 | 90.6 | 85.1 | 0.0 | 22.4 | 0.0 | 93.9 |
| BANK_ACCOUNT | 91.2 | 58.0 | 75.9 | 40.5 | 60.5 | 0.0 | 60.8 |
| IN_PHONE | 89.3 | 59.4 | 77.8 | 76.5 | 73.1 | 64.4 | 0.0 |
| PASSPORT | 85.7 | 85.7 | 87.1 | 74.2 | 95.2 | 0.0 | 0.0 |
| VOTER_ID | 85.7 | 81.5 | 61.5 | 81.5 | 62.5 | 79.5 | 0.0 |
| DRIVING_LICENCE | 93.5 | 93.5 | 83.7 | 14.5 | 84.7 | 14.8 | 0.0 |
| VEHICLE_REG | 89.9 | 88.9 | 69.2 | 27.1 | 78.2 | 28.1 | 0.0 |
| EMAIL | 95.8 | 95.8 | 61.8 | 95.8 | 64.1 | 95.8 | 0.0 |
| CARD | 88.9 | 46.3 | 87.8 | 69.7 | 45.4 | 69.7 | 78.7 |

## Per category

Positive categories show **hidden**. The two negative categories show **decoy flags** (lower is better).

| Category | indimask | regex-baseline | gliner-multi-pii | presidio | gliner-knowledgator-pii | presidio@0.5 | taintwall |
|---|---|---|---|---|---|---|---|
| clean_en | 100.0 | 94.7 | 97.0 | 82.6 | 74.2 | 68.2 | 42.4 |
| hinglish_chat | 98.8 | 96.2 | 77.5 | 73.8 | 60.0 | 60.0 | 47.5 |
| indic_script | 96.4 | 99.1 | 64.5 | 76.4 | 34.5 | 52.7 | 38.2 |
| devanagari_digits | 91.7 | 57.1 | 51.2 | 58.3 | 0.0 | 26.2 | 0.0 |
| ocr_noise | 2.3 | 2.3 | 61.4 | 5.7 | 45.5 | 1.1 | 1.1 |
| split_format | 18.7 | 12.0 | 65.3 | 30.7 | 42.7 | 17.3 | 2.7 |
| checksum_fail_negative (decoy flags) | 0.0 | 81.7 | 1.1 | 57.0 | 45.2 | 14.0 | 2.1 |
| near_miss_negative (decoy flags) | 12.6 | 35.8 | 5.3 | 65.3 | 20.0 | 0.0 | 5.3 |
| upi_handles | 100.0 | 91.7 | 78.6 | 23.8 | 59.5 | 22.6 | 91.7 |
| ifsc_bank | 99.3 | 91.4 | 85.7 | 50.0 | 53.6 | 17.9 | 82.9 |
| mixed_paragraph | 95.8 | 90.8 | 83.7 | 77.1 | 68.6 | 63.7 | 52.3 |
| llm_prompt | 100.0 | 96.1 | 93.5 | 76.6 | 79.9 | 61.0 | 54.5 |

Raw numbers: [results.json](results.json). Predictions per tool: [predictions/](predictions/).
