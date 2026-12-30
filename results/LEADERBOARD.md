# Leaderboard (v0, free tools only; cloud results pending)

Dataset: 840 synthetic cases, 1268 PII spans, 188 look-alike decoys. All numbers are percentages. See README for what each metric means.

## Summary

| Tool | Hidden | Wrongly flagged | Types covered | Right label | Messy text | Speed (100 messages) | Runs on |
|---|---|---|---|---|---|---|---|
| chitragupta | 97.5% | 52.7% | 13 of 14 | 91.0% | 82.8% | 10 s | your computer |
| openai-privacy-filter | 89.8% | 65.4% | 4 of 14 | 31.7% | 67.5% | 12 s | your computer |
| gliner-nvidia-pii | 86.8% | 64.9% | 14 of 14 | 74.1% | 93.9% | 24 s | your computer |
| indimask | 86.4% | 6.4% | 14 of 14 | 98.5% | 9.8% | under 0.1 s | your computer |
| gliner2-privacy-filter-prompts | 86.0% | 33.0% | 14 of 14 | 86.5% | 80.4% | 8.4 s | your computer |
| regex-baseline | 80.1% | 58.5% | 14 of 14 | 83.7% | 6.8% | under 0.1 s | your computer |
| gliner-multi-pii | 79.5% | 3.2% | 14 of 14 | 83.7% | 63.2% | 8.2 s | your computer |
| gliner2-privacy-filter | 74.0% | 26.6% | 10 of 14 | 60.5% | 66.9% | 8.5 s | your computer |
| maskflow | 72.5% | 12.2% | 13 of 14 | 92.8% | 8.0% | 0.3 s | your computer |
| presidio | 62.2% | 61.2% | 9 of 14 | 71.1% | 17.2% | 0.3 s | your computer |
| gliner-knowledgator-pii | 57.5% | 32.5% | 14 of 14 | 71.0% | 44.2% | 4.7 s | your computer |
| taintwall | 49.2% | 3.7% | 7 of 14 | 98.6% | 1.8% | under 0.1 s | your computer |
| presidio@0.5 | 45.7% | 6.9% | 9 of 14 | 63.6% | 8.6% | 0.3 s | your computer |

- **Hidden**: personal data fully hidden, across all 14 types. Higher is better.
- **Wrongly flagged**: harmless look-alikes the tool flagged. Lower is better.
- **Types covered**: how many of the 14 types the tool is built for, or was asked for.
- **Right label**: when it found personal data, how often it named the right type.
- **Messy text**: personal data hidden when text has scanning errors or split numbers.
- **Speed**: time for 100 messages on one computer (Darwin arm64, CPU only), without start-up time.

## Full metrics

- **Hidden**: share of PII spans fully covered by the tool's output (any label). The redaction number.
- **Hidden, supported labels**: the same, counting only the labels the tool says it handles (n/14 shown).
- **Typed P / R / F1**: label must match and spans must overlap.
- **Exact F1**: label and both span edges must match.
- **Decoy flags**: share of look-alikes (failed checksums, order ids, PNRs...) the tool flagged. Lower is better.
- **Clean negatives flagged**: share of PII-free cases where the tool flagged anything. Lower is better.

## Overall

| Tool | Hidden | Hidden, supported labels | Cases fully hidden | Typed P | Typed R | Typed F1 | Exact F1 | Decoy flags | Clean negatives flagged |
|---|---|---|---|---|---|---|---|---|---|
| chitragupta | 97.5 | 97.5 (13/14) | 95.7 | 86.0 | 90.5 | 88.2 | 83.6 | 52.7 | 67.2 |
| openai-privacy-filter | 89.8 | 97.7 (4/14) | 84.8 | 29.8 | 29.5 | 29.6 | 26.9 | 65.4 | 81.6 |
| gliner-nvidia-pii | 86.8 | 86.8 (14/14) | 80.1 | 65.0 | 65.1 | 65.0 | 62.4 | 64.9 | 90.4 |
| indimask | 86.4 | 86.4 (14/14) | 78.9 | 97.4 | 86.3 | 91.5 | 91.0 | 6.4 | 9.6 |
| gliner2-privacy-filter-prompts | 86.0 | 86.0 (14/14) | 77.1 | 76.6 | 79.7 | 78.1 | 73.6 | 33.0 | 50.4 |
| regex-baseline | 80.1 | 80.1 (14/14) | 69.2 | 75.9 | 71.1 | 73.5 | 72.9 | 58.5 | 83.2 |
| gliner-multi-pii | 79.5 | 79.5 (14/14) | 67.7 | 83.0 | 69.1 | 75.4 | 67.9 | 3.2 | 4.8 |
| gliner2-privacy-filter | 74.0 | 84.0 (10/14) | 59.2 | 50.9 | 47.6 | 49.2 | 46.7 | 26.6 | 37.6 |
| maskflow | 72.5 | 72.9 (13/14) | 57.3 | 91.9 | 69.2 | 78.9 | 78.4 | 12.2 | 17.6 |
| presidio | 62.2 | 80.2 (9/14) | 43.6 | 38.5 | 56.0 | 45.6 | 42.3 | 61.2 | 76.0 |
| gliner-knowledgator-pii | 57.5 | 57.5 (14/14) | 39.9 | 64.0 | 41.5 | 50.3 | 49.7 | 32.5 | 45.6 |
| taintwall | 49.2 | 80.7 (7/14) | 32.2 | 97.5 | 49.4 | 65.5 | 65.2 | 3.7 | 5.6 |
| presidio@0.5 | 45.7 | 65.8 (9/14) | 27.4 | 93.3 | 35.4 | 51.3 | 50.5 | 6.9 | 10.4 |

## Per label: hidden (share of spans fully covered)

| Label | n | chitragupta | openai-privacy-filter | gliner-nvidia-pii | indimask | gliner2-privacy-filter-prompts | regex-baseline | gliner-multi-pii | gliner2-privacy-filter | maskflow | presidio | gliner-knowledgator-pii | taintwall | presidio@0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AADHAAR | 124 | 100.0 | 88.7 | 83.1 | 91.1 | 98.4 | 79.8 | 99.2 | 52.4 | 75.8 | 77.4 | 31.4 | 88.7 | 76.6 |
| VID | 44 | 97.7 | 70.5 | 68.2 | 59.1 | 75.0 | 81.8 | 40.9 | 65.9 | 61.4 | 45.5 | 25.0 | 61.4 | 22.7 |
| PAN | 104 | 98.1 | 80.8 | 92.3 | 83.7 | 99.0 | 74.0 | 98.1 | 79.8 | 75.0 | 84.6 | 66.3 | 83.7 | 84.6 |
| GSTIN | 44 | 95.5 | 75.0 | 95.5 | 75.0 | 100.0 | 75.0 | 86.4 | 56.8 | 75.0 | 75.0 | 47.7 | 0.0 | 75.0 |
| UPI | 162 | 96.9 | 85.8 | 85.2 | 92.6 | 26.5 | 84.6 | 63.6 | 29.0 | 80.9 | 22.8 | 55.6 | 94.4 | 21.0 |
| IFSC | 135 | 94.1 | 87.4 | 86.7 | 90.4 | 85.9 | 85.9 | 87.4 | 70.4 | 87.4 | 21.5 | 23.0 | 91.8 | 20.7 |
| BANK_ACCOUNT | 149 | 98.0 | 98.0 | 83.9 | 87.9 | 94.6 | 81.9 | 69.8 | 100.0 | 57.7 | 76.5 | 61.7 | 53.0 | 18.8 |
| IN_PHONE | 179 | 100.0 | 98.3 | 76.0 | 91.6 | 99.4 | 71.0 | 76.0 | 93.3 | 65.9 | 97.2 | 63.7 | 0.0 | 59.2 |
| PASSPORT | 44 | 100.0 | 97.7 | 100.0 | 75.0 | 100.0 | 75.0 | 100.0 | 100.0 | 75.0 | 75.0 | 90.9 | 0.0 | 6.8 |
| VOTER_ID | 44 | 90.9 | 84.1 | 100.0 | 75.0 | 84.1 | 75.0 | 50.0 | 77.3 | 75.0 | 81.8 | 54.5 | 0.0 | 70.5 |
| DRIVING_LICENCE | 49 | 98.0 | 93.9 | 95.9 | 87.8 | 100.0 | 87.8 | 73.5 | 100.0 | 28.6 | 6.1 | 73.5 | 0.0 | 0.0 |
| VEHICLE_REG | 49 | 98.0 | 81.6 | 93.9 | 81.6 | 89.8 | 81.6 | 75.5 | 28.6 | 69.4 | 24.5 | 77.5 | 0.0 | 24.5 |
| EMAIL | 86 | 95.3 | 98.8 | 100.0 | 88.4 | 95.3 | 88.4 | 97.7 | 95.3 | 88.4 | 88.4 | 95.3 | 0.0 | 88.4 |
| CARD | 55 | 98.2 | 92.7 | 83.6 | 80.0 | 100.0 | 80.0 | 78.2 | 100.0 | 80.0 | 67.3 | 76.4 | 80.0 | 65.5 |

## Per label: typed F1 (overlap)

| Label | chitragupta | openai-privacy-filter | gliner-nvidia-pii | indimask | gliner2-privacy-filter-prompts | regex-baseline | gliner-multi-pii | gliner2-privacy-filter | maskflow | presidio | gliner-knowledgator-pii | taintwall | presidio@0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AADHAAR | 98.0 | 0.0 | 42.6 | 95.4 | 67.4 | 61.7 | 93.9 | 14.3 | 74.5 | 81.4 | 24.4 | 92.8 | 81.4 |
| VID | 0.0 | 0.0 | 18.2 | 73.2 | 29.1 | 0.0 | 27.5 | 0.0 | 0.0 | 0.0 | 10.0 | 74.3 | 0.0 |
| PAN | 97.1 | 0.0 | 85.4 | 88.8 | 90.6 | 82.8 | 92.3 | 31.3 | 78.2 | 35.4 | 57.5 | 88.8 | 88.8 |
| GSTIN | 84.0 | 0.0 | 85.7 | 85.7 | 93.6 | 75.0 | 91.8 | 6.7 | 85.7 | 75.0 | 0.0 | 0.0 | 75.0 |
| UPI | 99.1 | 0.0 | 29.9 | 97.1 | 39.1 | 92.4 | 37.0 | 0.0 | 88.3 | 0.0 | 0.0 | 97.8 | 0.0 |
| IFSC | 87.6 | 0.0 | 81.0 | 94.9 | 85.2 | 90.6 | 85.1 | 5.2 | 92.4 | 0.0 | 22.4 | 93.9 | 0.0 |
| BANK_ACCOUNT | 72.0 | 28.7 | 78.0 | 91.2 | 87.7 | 58.0 | 75.9 | 69.8 | 69.7 | 40.5 | 60.5 | 69.9 | 0.0 |
| IN_PHONE | 96.9 | 72.4 | 75.2 | 89.3 | 88.8 | 59.4 | 77.8 | 88.4 | 75.7 | 76.5 | 73.1 | 0.0 | 64.4 |
| PASSPORT | 88.6 | 0.0 | 95.2 | 85.7 | 100.0 | 85.7 | 87.1 | 97.8 | 85.7 | 74.2 | 95.2 | 0.0 | 0.0 |
| VOTER_ID | 78.3 | 0.0 | 62.7 | 85.7 | 73.2 | 81.5 | 61.5 | 0.0 | 81.5 | 81.5 | 62.5 | 0.0 | 79.5 |
| DRIVING_LICENCE | 87.6 | 0.0 | 90.1 | 93.5 | 84.5 | 93.5 | 83.7 | 87.4 | 39.3 | 14.5 | 84.7 | 0.0 | 14.8 |
| VEHICLE_REG | 77.8 | 0.0 | 79.2 | 89.9 | 80.8 | 88.9 | 69.2 | 0.0 | 81.9 | 27.1 | 78.2 | 0.0 | 28.1 |
| EMAIL | 97.6 | 64.4 | 58.3 | 95.8 | 76.4 | 95.8 | 61.8 | 67.2 | 95.8 | 95.8 | 64.1 | 0.0 | 95.8 |
| CARD | 88.0 | 0.0 | 63.2 | 88.9 | 79.7 | 46.3 | 87.8 | 57.9 | 78.6 | 69.7 | 45.4 | 86.3 | 69.7 |

## Per category

Positive categories show **hidden**. The two negative categories show **decoy flags** (lower is better).

| Category | chitragupta | openai-privacy-filter | gliner-nvidia-pii | indimask | gliner2-privacy-filter-prompts | regex-baseline | gliner-multi-pii | gliner2-privacy-filter | maskflow | presidio | gliner-knowledgator-pii | taintwall | presidio@0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clean_en | 100.0 | 97.7 | 100.0 | 100.0 | 97.0 | 94.7 | 97.0 | 87.1 | 90.1 | 82.6 | 74.2 | 42.4 | 68.2 |
| hinglish_chat | 98.8 | 86.2 | 85.0 | 98.8 | 81.2 | 96.2 | 77.5 | 77.5 | 86.2 | 73.8 | 60.0 | 47.5 | 60.0 |
| indic_script | 99.1 | 86.4 | 88.2 | 96.4 | 91.8 | 99.1 | 64.5 | 73.6 | 86.4 | 76.4 | 34.5 | 43.6 | 52.7 |
| devanagari_digits | 98.8 | 89.3 | 2.4 | 91.7 | 92.9 | 57.1 | 51.2 | 63.1 | 30.9 | 58.3 | 0.0 | 47.6 | 26.2 |
| ocr_noise | 78.4 | 65.9 | 94.3 | 2.3 | 85.2 | 2.3 | 61.4 | 67.0 | 4.5 | 5.7 | 45.5 | 1.1 | 1.1 |
| split_format | 88.0 | 69.3 | 93.3 | 18.7 | 74.7 | 12.0 | 65.3 | 66.7 | 12.0 | 30.7 | 42.7 | 2.7 | 17.3 |
| checksum_fail_negative (decoy flags) | 62.4 | 77.4 | 69.9 | 0.0 | 38.7 | 81.7 | 1.1 | 40.9 | 14.0 | 57.0 | 45.2 | 2.1 | 14.0 |
| near_miss_negative (decoy flags) | 43.2 | 53.7 | 60.0 | 12.6 | 27.4 | 35.8 | 5.3 | 12.6 | 10.5 | 65.3 | 20.0 | 5.3 | 0.0 |
| upi_handles | 100.0 | 91.7 | 90.5 | 100.0 | 30.9 | 91.7 | 78.6 | 32.1 | 88.1 | 23.8 | 59.5 | 91.7 | 22.6 |
| ifsc_bank | 100.0 | 95.0 | 96.4 | 99.3 | 95.0 | 91.4 | 85.7 | 83.6 | 85.7 | 50.0 | 53.6 | 82.9 | 17.9 |
| mixed_paragraph | 99.7 | 93.5 | 87.9 | 95.8 | 87.2 | 90.8 | 83.7 | 80.1 | 85.3 | 77.1 | 68.6 | 52.9 | 63.7 |
| llm_prompt | 100.0 | 97.4 | 99.4 | 100.0 | 95.5 | 96.1 | 93.5 | 74.0 | 82.5 | 76.6 | 79.9 | 54.5 | 61.0 |

Raw numbers: [results.json](results.json). Predictions per tool: [predictions/](predictions/).
