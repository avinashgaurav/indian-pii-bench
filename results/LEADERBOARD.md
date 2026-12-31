# Leaderboard (v1, free tools only; cloud results pending)

Dataset: 5658 synthetic cases from 1097 templates, 7093 ID and contact values, 978 look-alike decoys. All numbers are percentages. See README for what each metric means.

## Summary

| Tool | Hidden | Wrongly flagged | Types covered | Right label | Messy text | Speed (100 messages) | Runs on |
|---|---|---|---|---|---|---|---|
| chitragupta | 98.4% | 65.2% | 13 of 14 | 91.5% | 89.4% | 11 s | your computer |
| openai-privacy-filter | 88.7% | 65.2% | 4 of 14 | 30.9% | 67.6% | 14 s | your computer |
| gliner-nvidia-pii | 87.7% | 74.6% | 14 of 14 | 68.8% | 88.0% | 27 s | your computer |
| gliner2-privacy-filter-prompts | 86.2% | 39.6% | 14 of 14 | 86.3% | 78.1% | 8.4 s | your computer |
| indimask | 81.7% | 6.7% | 14 of 14 | 98.9% | 11.3% | under 0.1 s | your computer |
| regex-baseline | 81.5% | 63.8% | 14 of 14 | 85.0% | 8.8% | under 0.1 s | your computer |
| gliner2-privacy-filter | 75.6% | 34.5% | 10 of 14 | 60.5% | 67.1% | 10 s | your computer |
| gliner-multi-pii | 75.2% | 6.0% | 14 of 14 | 83.1% | 62.2% | 11 s | your computer |
| maskflow | 71.9% | 8.8% | 13 of 14 | 92.8% | 11.0% | 0.4 s | your computer |
| presidio | 63.6% | 74.2% | 9 of 14 | 71.3% | 23.3% | 0.4 s | your computer |
| gliner-knowledgator-pii | 57.5% | 27.3% | 14 of 14 | 74.1% | 41.2% | 5.2 s | your computer |
| presidio@0.5 | 47.6% | 39.5% | 9 of 14 | 62.2% | 12.5% | 0.4 s | your computer |
| taintwall | 43.6% | 4.8% | 7 of 14 | 98.2% | 3.3% | under 0.1 s | your computer |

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
- **Decoy flags**: share of look-alikes (failed checksums, order ids, PNRs...) the tool hid, under any label. Lower is better.
- **Decoys flagged as an ID**: the same, but only when the tool called it an ID or contact detail.
- **Clean negatives flagged**: share of PII-free cases where the tool flagged anything. Lower is better.

## Overall

| Tool | Hidden | Hidden, supported labels | Cases fully hidden | Typed P | Typed R | Typed F1 | Exact F1 | Decoy flags | Decoys flagged as an ID | Clean negatives flagged |
|---|---|---|---|---|---|---|---|---|---|---|
| chitragupta | 98.4 | 98.4 (13/14) | 97.4 | 85.1 | 91.0 | 87.9 | 84.8 | 65.2 | 52.6 | 42.3 |
| openai-privacy-filter | 88.7 | 94.9 (4/14) | 83.5 | 29.1 | 28.3 | 28.7 | 27.0 | 65.2 | 54.1 | 41.2 |
| gliner-nvidia-pii | 87.7 | 87.7 (14/14) | 82.5 | 59.7 | 61.4 | 60.5 | 57.7 | 74.6 | 66.0 | 54.2 |
| gliner2-privacy-filter-prompts | 86.2 | 86.2 (14/14) | 79.5 | 77.9 | 81.1 | 79.5 | 74.8 | 39.6 | 34.5 | 28.9 |
| indimask | 81.7 | 81.7 (14/14) | 73.0 | 97.8 | 81.6 | 89.0 | 88.6 | 6.7 | 5.7 | 4.8 |
| regex-baseline | 81.5 | 81.5 (14/14) | 72.5 | 76.9 | 71.4 | 74.0 | 73.7 | 63.8 | 54.2 | 45.6 |
| gliner2-privacy-filter | 75.6 | 84.7 (10/14) | 63.7 | 52.2 | 48.9 | 50.5 | 47.7 | 34.5 | 20.5 | 18.2 |
| gliner-multi-pii | 75.2 | 75.2 (14/14) | 64.8 | 81.0 | 64.6 | 71.9 | 65.0 | 6.0 | 5.0 | 5.3 |
| maskflow | 71.9 | 72.2 (13/14) | 59.4 | 92.7 | 68.3 | 78.6 | 78.3 | 8.8 | 9.8 | 8.4 |
| presidio | 63.6 | 81.7 (9/14) | 47.8 | 39.6 | 57.5 | 46.9 | 43.6 | 74.2 | 54.9 | 47.5 |
| gliner-knowledgator-pii | 57.5 | 57.5 (14/14) | 41.8 | 68.2 | 43.2 | 52.9 | 52.1 | 27.3 | 23.2 | 21.1 |
| presidio@0.5 | 47.6 | 66.0 (9/14) | 31.4 | 93.2 | 36.3 | 52.3 | 51.6 | 39.5 | 6.6 | 5.7 |
| taintwall | 43.6 | 76.3 (7/14) | 30.0 | 96.8 | 43.7 | 60.2 | 59.9 | 4.8 | 4.1 | 3.5 |

## Per label: hidden (share of spans fully covered)

| Label | n | chitragupta | openai-privacy-filter | gliner-nvidia-pii | gliner2-privacy-filter-prompts | indimask | regex-baseline | gliner2-privacy-filter | gliner-multi-pii | maskflow | presidio | gliner-knowledgator-pii | presidio@0.5 | taintwall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AADHAAR | 629 | 99.8 | 92.5 | 83.5 | 97.6 | 87.6 | 76.8 | 47.2 | 94.6 | 74.1 | 79.0 | 44.7 | 78.7 | 83.2 |
| VID | 273 | 98.5 | 78.8 | 66.3 | 75.1 | 44.3 | 79.8 | 59.0 | 50.2 | 63.0 | 41.0 | 22.0 | 23.4 | 46.2 |
| PAN | 528 | 98.9 | 81.4 | 93.6 | 97.7 | 82.8 | 73.3 | 74.8 | 85.8 | 74.6 | 88.4 | 65.5 | 86.7 | 84.7 |
| GSTIN | 294 | 98.6 | 78.2 | 91.2 | 88.4 | 78.2 | 78.6 | 76.5 | 71.1 | 79.2 | 78.9 | 44.2 | 78.9 | 0.0 |
| UPI | 838 | 98.3 | 81.9 | 88.3 | 31.0 | 91.8 | 84.4 | 39.5 | 66.7 | 77.1 | 17.5 | 60.0 | 16.5 | 93.9 |
| IFSC | 642 | 95.5 | 82.5 | 90.2 | 86.9 | 88.8 | 83.0 | 72.1 | 83.3 | 86.3 | 20.6 | 22.4 | 20.1 | 91.4 |
| BANK_ACCOUNT | 793 | 99.0 | 92.1 | 81.3 | 94.8 | 74.2 | 81.1 | 97.6 | 63.6 | 44.8 | 76.3 | 55.7 | 26.5 | 42.4 |
| IN_PHONE | 947 | 100.0 | 96.9 | 80.5 | 97.8 | 90.2 | 80.6 | 96.4 | 75.1 | 67.0 | 95.8 | 69.9 | 60.3 | 0.2 |
| PASSPORT | 304 | 99.7 | 95.4 | 96.0 | 95.1 | 57.9 | 79.0 | 95.7 | 86.8 | 79.0 | 83.2 | 70.7 | 10.9 | 0.0 |
| VOTER_ID | 319 | 95.0 | 90.9 | 96.9 | 90.6 | 57.4 | 79.9 | 76.5 | 60.8 | 80.6 | 86.2 | 56.1 | 60.2 | 0.0 |
| DRIVING_LICENCE | 310 | 99.4 | 89.0 | 91.6 | 98.7 | 86.5 | 86.5 | 98.7 | 77.7 | 39.7 | 16.4 | 54.2 | 11.6 | 0.0 |
| VEHICLE_REG | 332 | 99.7 | 81.3 | 93.4 | 87.4 | 83.7 | 83.7 | 33.7 | 68.1 | 76.5 | 28.3 | 71.7 | 27.7 | 0.0 |
| EMAIL | 532 | 95.3 | 97.6 | 98.9 | 94.9 | 90.8 | 90.8 | 94.7 | 95.3 | 91.0 | 91.2 | 87.8 | 91.2 | 0.0 |
| CARD | 352 | 99.7 | 92.0 | 87.5 | 98.3 | 81.8 | 81.8 | 98.6 | 56.8 | 81.0 | 71.3 | 68.2 | 67.9 | 81.8 |

## Per label: typed F1 (overlap)

| Label | chitragupta | openai-privacy-filter | gliner-nvidia-pii | gliner2-privacy-filter-prompts | indimask | regex-baseline | gliner2-privacy-filter | gliner-multi-pii | maskflow | presidio | gliner-knowledgator-pii | presidio@0.5 | taintwall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AADHAAR | 96.9 | 0.0 | 34.7 | 67.8 | 93.4 | 59.5 | 14.8 | 88.4 | 71.5 | 80.4 | 41.0 | 80.4 | 88.3 |
| VID | 0.0 | 0.0 | 21.5 | 33.1 | 60.0 | 0.0 | 0.0 | 33.0 | 0.0 | 0.0 | 11.8 | 0.0 | 60.0 |
| PAN | 96.7 | 0.0 | 83.6 | 88.2 | 88.6 | 82.7 | 32.7 | 86.2 | 77.9 | 35.9 | 58.7 | 89.8 | 89.8 |
| GSTIN | 86.1 | 0.0 | 69.0 | 91.0 | 87.8 | 79.4 | 24.7 | 79.8 | 87.8 | 79.4 | 0.0 | 79.4 | 0.0 |
| UPI | 98.5 | 0.0 | 20.9 | 44.6 | 96.4 | 92.2 | 0.0 | 32.7 | 86.5 | 0.0 | 0.0 | 0.0 | 97.4 |
| IFSC | 91.4 | 0.0 | 76.4 | 86.5 | 94.1 | 88.3 | 7.8 | 84.2 | 90.7 | 0.0 | 20.7 | 0.0 | 93.1 |
| BANK_ACCOUNT | 69.6 | 25.7 | 67.7 | 85.7 | 83.4 | 55.7 | 68.0 | 73.2 | 60.6 | 39.0 | 58.7 | 0.0 | 60.0 |
| IN_PHONE | 94.9 | 71.9 | 77.4 | 90.1 | 89.6 | 63.7 | 88.4 | 78.5 | 77.0 | 75.4 | 78.3 | 66.4 | 0.0 |
| PASSPORT | 91.5 | 0.0 | 83.9 | 97.6 | 73.3 | 87.3 | 93.8 | 78.6 | 87.2 | 79.7 | 79.1 | 0.0 | 0.0 |
| VOTER_ID | 87.1 | 0.0 | 68.2 | 90.5 | 72.9 | 87.9 | 0.0 | 68.2 | 87.9 | 87.9 | 67.9 | 70.6 | 0.0 |
| DRIVING_LICENCE | 87.0 | 0.0 | 86.5 | 86.5 | 92.7 | 92.7 | 77.7 | 80.9 | 52.0 | 14.8 | 66.9 | 2.9 | 0.0 |
| VEHICLE_REG | 80.7 | 0.0 | 83.0 | 83.1 | 91.1 | 91.0 | 0.0 | 70.6 | 85.1 | 33.8 | 76.1 | 34.7 | 0.0 |
| EMAIL | 97.1 | 67.7 | 60.4 | 78.3 | 96.2 | 96.2 | 69.0 | 63.2 | 96.2 | 95.9 | 64.2 | 95.9 | 0.0 |
| CARD | 91.1 | 0.0 | 58.7 | 78.4 | 89.0 | 48.6 | 61.9 | 68.5 | 84.4 | 75.3 | 52.5 | 75.3 | 87.7 |

## Names and addresses

Not part of the numbers above. **Look-alikes** are shop names, public places and festivals tagged as a person or address.

| Tool | Names hidden | Addresses fully hidden | Look-alikes wrongly flagged |
|---|---|---|---|
| chitragupta | 100.0 | 70.2 | 42.3 |
| gliner2-privacy-filter | 94.1 | 5.2 | 22.7 |
| gliner2-privacy-filter-prompts | 93.8 | 4.4 | 25.8 |
| openai-privacy-filter | 84.9 | 45.2 | 15.4 |
| maskflow | 80.8 | 0.4 | 75.4 |
| gliner-knowledgator-pii | 78.1 | 32.5 | 27.3 |
| gliner-nvidia-pii | 77.5 | 53.2 | 60.4 |
| presidio | 76.7 | 11.1 | 51.5 |
| presidio@0.5 | 76.6 | 5.2 | 51.5 |
| gliner-multi-pii | 60.6 | 50.0 | 0.0 |
| indimask | 12.3 | 25.0 | 0.0 |
| regex-baseline | 0.0 | 0.0 | 0.0 |
| taintwall | 0.0 | 0.0 | 0.0 |

## Per language: hidden (IDs in Indian-script messages)

| Language | chitragupta | openai-privacy-filter | gliner-nvidia-pii | gliner2-privacy-filter-prompts | indimask | regex-baseline | gliner2-privacy-filter | gliner-multi-pii | maskflow | presidio | gliner-knowledgator-pii | presidio@0.5 | taintwall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hi | 100.0 | 86.4 | 87.3 | 94.9 | 94.1 | 95.8 | 78.8 | 48.3 | 87.3 | 68.6 | 19.5 | 42.4 | 41.5 |
| mr | 100.0 | 95.3 | 83.0 | 94.3 | 76.4 | 98.1 | 70.8 | 55.7 | 82.1 | 71.7 | 29.2 | 44.3 | 36.8 |
| ta | 100.0 | 90.6 | 85.9 | 87.7 | 66.0 | 93.4 | 86.8 | 33.0 | 80.2 | 75.5 | 26.4 | 46.2 | 35.9 |
| bn | 100.0 | 97.2 | 84.0 | 93.4 | 68.9 | 97.2 | 73.6 | 46.2 | 74.5 | 69.8 | 22.6 | 37.7 | 34.0 |
| te | 100.0 | 92.5 | 87.7 | 94.3 | 69.8 | 96.2 | 78.3 | 56.6 | 84.0 | 73.6 | 28.3 | 44.3 | 33.0 |
| gu | 100.0 | 98.1 | 84.9 | 91.5 | 70.8 | 98.1 | 80.2 | 50.9 | 86.8 | 74.5 | 21.7 | 45.3 | 34.0 |
| kn | 100.0 | 100.0 | 86.8 | 94.3 | 71.7 | 99.1 | 75.5 | 53.8 | 83.0 | 69.8 | 20.8 | 41.5 | 34.0 |
| ml | 100.0 | 99.1 | 77.4 | 96.2 | 71.7 | 96.2 | 77.4 | 90.6 | 80.2 | 70.8 | 21.7 | 46.2 | 34.0 |
| pa | 100.0 | 97.1 | 91.3 | 95.2 | 68.3 | 97.1 | 67.3 | 61.5 | 78.8 | 70.2 | 24.0 | 39.4 | 30.8 |
| or | 100.0 | 75.0 | 88.5 | 67.3 | 69.2 | 96.2 | 75.0 | 38.5 | 78.8 | 73.1 | 29.8 | 43.3 | 35.6 |

## How sure is "hidden"?

95% range, redrawing whole message templates.

| Tool | Hidden | Range |
|---|---|---|
| chitragupta | 98.4 | 97.5 to 99.1 |
| openai-privacy-filter | 88.7 | 85.9 to 91.0 |
| gliner-nvidia-pii | 87.7 | 84.8 to 90.1 |
| gliner2-privacy-filter-prompts | 86.2 | 83.4 to 88.6 |
| indimask | 81.7 | 77.5 to 85.3 |
| regex-baseline | 81.5 | 77.5 to 84.8 |
| gliner2-privacy-filter | 75.6 | 72.4 to 78.3 |
| gliner-multi-pii | 75.2 | 71.4 to 78.4 |
| maskflow | 71.9 | 67.5 to 75.4 |
| presidio | 63.6 | 59.4 to 68.2 |
| gliner-knowledgator-pii | 57.5 | 53.1 to 61.3 |
| presidio@0.5 | 47.6 | 43.2 to 52.4 |
| taintwall | 43.6 | 39.2 to 47.8 |

## Per category

Positive categories show **hidden**. The two negative categories show **decoy flags** (lower is better).

| Category | chitragupta | openai-privacy-filter | gliner-nvidia-pii | gliner2-privacy-filter-prompts | indimask | regex-baseline | gliner2-privacy-filter | gliner-multi-pii | maskflow | presidio | gliner-knowledgator-pii | presidio@0.5 | taintwall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clean_en | 100.0 | 97.7 | 99.5 | 95.8 | 100.0 | 95.8 | 83.0 | 98.1 | 89.4 | 79.4 | 83.9 | 67.8 | 39.4 |
| hinglish_chat | 99.4 | 81.7 | 87.9 | 86.7 | 99.4 | 97.5 | 74.0 | 72.1 | 85.2 | 74.2 | 58.8 | 61.0 | 46.2 |
| indic_script | 100.0 | 93.1 | 85.7 | 91.0 | 72.9 | 96.7 | 76.4 | 53.5 | 81.7 | 71.7 | 24.3 | 43.1 | 35.0 |
| devanagari_digits | 100.0 | 86.9 | 3.1 | 89.7 | 87.2 | 53.9 | 68.3 | 48.9 | 19.7 | 51.9 | 1.9 | 18.9 | 48.3 |
| ocr_noise | 91.6 | 67.8 | 88.0 | 84.6 | 7.2 | 7.0 | 71.6 | 63.6 | 8.4 | 19.6 | 42.7 | 9.7 | 4.4 |
| split_format | 86.7 | 67.4 | 88.0 | 70.3 | 16.3 | 10.8 | 61.6 | 60.5 | 14.2 | 27.8 | 39.5 | 15.9 | 2.1 |
| checksum_fail_negative (decoy flags) | 79.5 | 75.3 | 83.2 | 44.0 | 0.0 | 92.0 | 44.6 | 5.2 | 4.4 | 82.6 | 30.2 | 53.9 | 3.1 |
| near_miss_negative (decoy flags) | 51.7 | 55.7 | 66.5 | 35.3 | 13.0 | 36.9 | 24.8 | 6.8 | 13.0 | 66.3 | 24.6 | 25.8 | 6.4 |
| upi_handles | 100.0 | 80.7 | 90.8 | 32.8 | 98.5 | 95.5 | 43.9 | 70.7 | 83.4 | 19.6 | 65.3 | 18.9 | 95.5 |
| ifsc_bank | 99.8 | 86.5 | 95.9 | 93.2 | 95.4 | 88.3 | 83.5 | 82.4 | 79.8 | 53.5 | 45.6 | 25.9 | 79.6 |
| mixed_paragraph | 99.9 | 94.1 | 92.6 | 90.9 | 95.2 | 94.1 | 81.7 | 81.3 | 85.8 | 78.8 | 75.6 | 67.5 | 50.1 |
| llm_prompt | 99.4 | 97.8 | 97.7 | 89.3 | 99.6 | 97.4 | 79.5 | 93.3 | 88.3 | 78.1 | 83.5 | 65.1 | 45.3 |

Raw numbers: [results.json](results.json). Predictions per tool: [predictions/](predictions/).
