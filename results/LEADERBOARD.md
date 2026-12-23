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
| taintwall | 49.2 | 80.7 (7/14) | 32.2 | 97.5 | 49.4 | 65.5 | 65.2 | 3.7 | 5.6 |
| presidio@0.5 | 45.7 | 65.8 (9/14) | 27.4 | 93.3 | 35.4 | 51.3 | 50.5 | 6.9 | 10.4 |

## Per label: hidden (share of spans fully covered)

| Label | n | indimask | regex-baseline | gliner-multi-pii | presidio | gliner-knowledgator-pii | taintwall | presidio@0.5 |
|---|---|---|---|---|---|---|---|---|
| AADHAAR | 124 | 91.1 | 79.8 | 99.2 | 77.4 | 31.4 | 88.7 | 76.6 |
| VID | 44 | 59.1 | 81.8 | 40.9 | 45.5 | 25.0 | 61.4 | 22.7 |
| PAN | 104 | 83.7 | 74.0 | 98.1 | 84.6 | 66.3 | 83.7 | 84.6 |
| GSTIN | 44 | 75.0 | 75.0 | 86.4 | 75.0 | 47.7 | 0.0 | 75.0 |
| UPI | 162 | 92.6 | 84.6 | 63.6 | 22.8 | 55.6 | 94.4 | 21.0 |
| IFSC | 135 | 90.4 | 85.9 | 87.4 | 21.5 | 23.0 | 91.8 | 20.7 |
| BANK_ACCOUNT | 149 | 87.9 | 81.9 | 69.8 | 76.5 | 61.7 | 53.0 | 18.8 |
| IN_PHONE | 179 | 91.6 | 71.0 | 76.0 | 97.2 | 63.7 | 0.0 | 59.2 |
| PASSPORT | 44 | 75.0 | 75.0 | 100.0 | 75.0 | 90.9 | 0.0 | 6.8 |
| VOTER_ID | 44 | 75.0 | 75.0 | 50.0 | 81.8 | 54.5 | 0.0 | 70.5 |
| DRIVING_LICENCE | 49 | 87.8 | 87.8 | 73.5 | 6.1 | 73.5 | 0.0 | 0.0 |
| VEHICLE_REG | 49 | 81.6 | 81.6 | 75.5 | 24.5 | 77.5 | 0.0 | 24.5 |
| EMAIL | 86 | 88.4 | 88.4 | 97.7 | 88.4 | 95.3 | 0.0 | 88.4 |
| CARD | 55 | 80.0 | 80.0 | 78.2 | 67.3 | 76.4 | 80.0 | 65.5 |

## Per label: typed F1 (overlap)

| Label | indimask | regex-baseline | gliner-multi-pii | presidio | gliner-knowledgator-pii | taintwall | presidio@0.5 |
|---|---|---|---|---|---|---|---|
| AADHAAR | 95.4 | 61.7 | 93.9 | 81.4 | 24.4 | 92.8 | 81.4 |
| VID | 73.2 | 0.0 | 27.5 | 0.0 | 10.0 | 74.3 | 0.0 |
| PAN | 88.8 | 82.8 | 92.3 | 35.4 | 57.5 | 88.8 | 88.8 |
| GSTIN | 85.7 | 75.0 | 91.8 | 75.0 | 0.0 | 0.0 | 75.0 |
| UPI | 97.1 | 92.4 | 37.0 | 0.0 | 0.0 | 97.8 | 0.0 |
| IFSC | 94.9 | 90.6 | 85.1 | 0.0 | 22.4 | 93.9 | 0.0 |
| BANK_ACCOUNT | 91.2 | 58.0 | 75.9 | 40.5 | 60.5 | 69.9 | 0.0 |
| IN_PHONE | 89.3 | 59.4 | 77.8 | 76.5 | 73.1 | 0.0 | 64.4 |
| PASSPORT | 85.7 | 85.7 | 87.1 | 74.2 | 95.2 | 0.0 | 0.0 |
| VOTER_ID | 85.7 | 81.5 | 61.5 | 81.5 | 62.5 | 0.0 | 79.5 |
| DRIVING_LICENCE | 93.5 | 93.5 | 83.7 | 14.5 | 84.7 | 0.0 | 14.8 |
| VEHICLE_REG | 89.9 | 88.9 | 69.2 | 27.1 | 78.2 | 0.0 | 28.1 |
| EMAIL | 95.8 | 95.8 | 61.8 | 95.8 | 64.1 | 0.0 | 95.8 |
| CARD | 88.9 | 46.3 | 87.8 | 69.7 | 45.4 | 86.3 | 69.7 |

## Per category

Positive categories show **hidden**. The two negative categories show **decoy flags** (lower is better).

| Category | indimask | regex-baseline | gliner-multi-pii | presidio | gliner-knowledgator-pii | taintwall | presidio@0.5 |
|---|---|---|---|---|---|---|---|
| clean_en | 100.0 | 94.7 | 97.0 | 82.6 | 74.2 | 42.4 | 68.2 |
| hinglish_chat | 98.8 | 96.2 | 77.5 | 73.8 | 60.0 | 47.5 | 60.0 |
| indic_script | 96.4 | 99.1 | 64.5 | 76.4 | 34.5 | 43.6 | 52.7 |
| devanagari_digits | 91.7 | 57.1 | 51.2 | 58.3 | 0.0 | 47.6 | 26.2 |
| ocr_noise | 2.3 | 2.3 | 61.4 | 5.7 | 45.5 | 1.1 | 1.1 |
| split_format | 18.7 | 12.0 | 65.3 | 30.7 | 42.7 | 2.7 | 17.3 |
| checksum_fail_negative (decoy flags) | 0.0 | 81.7 | 1.1 | 57.0 | 45.2 | 2.1 | 14.0 |
| near_miss_negative (decoy flags) | 12.6 | 35.8 | 5.3 | 65.3 | 20.0 | 5.3 | 0.0 |
| upi_handles | 100.0 | 91.7 | 78.6 | 23.8 | 59.5 | 91.7 | 22.6 |
| ifsc_bank | 99.3 | 91.4 | 85.7 | 50.0 | 53.6 | 82.9 | 17.9 |
| mixed_paragraph | 95.8 | 90.8 | 83.7 | 77.1 | 68.6 | 52.9 | 63.7 |
| llm_prompt | 100.0 | 96.1 | 93.5 | 76.6 | 79.9 | 54.5 | 61.0 |

Raw numbers: [results.json](results.json). Predictions per tool: [predictions/](predictions/).
