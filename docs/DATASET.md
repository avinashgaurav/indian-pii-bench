# Dataset design

`data/cases.jsonl`: 840 cases, one JSON object per line. Built by `scripts/generate.py` (seed 20261223).
`python scripts/generate.py --check` confirms the file matches a fresh run.

## Fields

| Field | Meaning |
|---|---|
| `id` | `<category>-<nnn>` |
| `category` | The hard-case tag (table below) |
| `lang` | `en`, `hinglish`, `hi`, `mr`, `ta`, `bn`, `te`, `gu`, `kn`, `ml` |
| `style` | `form`, `chat`, `sms`, `email`, `invoice`, `ocr`, `prompt`, ... |
| `text` | The case |
| `spans` | Gold PII: `{start, end, label, text}`. Offsets are Python string indices (code points), end exclusive |
| `decoys` | Look-alikes that are NOT PII: `{start, end, kind, text}`. Flagging one is a false positive |
| `negative` | True when the case has no gold PII |

## Synthetic IDs (all made up)

**Every Aadhaar and VID number here is synthetic.** They pass the Verhoeff check so tools treat them as real,
but they come from a random generator, not from real people. One could match a real number by chance, so use them only
for testing.

| Label | How it is made |
|---|---|
| AADHAAR | 12 digits, first digit 2 to 9, Verhoeff check digit |
| VID | 16 digits, Verhoeff check digit |
| PAN | 3 letters, holder-type letter (mostly P), letter, 4 digits, letter |
| GSTIN | State code + PAN + entity digit + `Z` + mod-36 check character |
| CARD | Visa, Mastercard, RuPay or Amex prefix, Luhn check digit |
| UPI | user (name, name+digits, or a phone number) `@` a real handle (ybl, okaxis, paytm, upi, ...) |
| IFSC | Real bank prefix + `0` + 6 random digits; the bank name in the same case matches the prefix |
| BANK_ACCOUNT | 9 to 18 random digits (re-drawn if it also passes Verhoeff at 12 digits or Luhn at 13+) |
| IN_PHONE | 10 digits starting 6 to 9; with or without `+91` / `0`. The prefix is inside the gold span |
| PASSPORT | Letter + 7 digits |
| VOTER_ID | 3 letters + 7 digits (EPIC format) |
| DRIVING_LICENCE | State + RTO + year + 7 digits |
| VEHICLE_REG | `MH 12 AB 1234` style, plus some `22 BH 1234 AA` (BH series) |
| EMAIL | Random name at common Indian and global providers |

Names are random first name + surname pairs.

## Categories (70 cases each)

| Category | What it tests | Gold spans | Decoys |
|---|---|---|---|
| clean_en | English forms and emails | 132 | 0 |
| hinglish_chat | WhatsApp / SMS style Hinglish | 80 | 0 |
| indic_script | Hindi, Marathi, Tamil, Bengali, Telugu, Gujarati, Kannada, Malayalam context, ASCII IDs | 110 | 0 |
| devanagari_digits | Numbers written in Devanagari digits (०-९) | 84 | 0 |
| ocr_noise | O/0, l/1, S/5, B/8 swaps, lost or extra spaces | 88 | 0 |
| split_format | Numbers split across lines or by spaces, dashes, dots | 75 | 0 |
| checksum_fail_negative | Aadhaar / VID / card / GSTIN look-alikes that fail the checksum | 0 | 93 |
| near_miss_negative | Order ids, invoice numbers that look like phones, PNRs, IFSC-shaped SKUs, emails on bank domains (`x@hsbc.com` is an EMAIL, not a UPI ID) | 15 | 95 |
| upi_handles | UPI IDs across 27 handles | 84 | 0 |
| ifsc_bank | Bank detail text with IFSC and account number | 140 | 0 |
| mixed_paragraph | Several types in one paragraph | 306 | 0 |
| llm_prompt | PII inside prompts ("Summarise this KYC email...", tool results, JSON) | 154 | 0 |

Totals: 1,268 gold spans, 188 decoys, 125 cases with no PII at all.

Per label: IN_PHONE 179, UPI 162, BANK_ACCOUNT 149, IFSC 135, AADHAAR 124, PAN 104, EMAIL 86, CARD 55,
DRIVING_LICENCE 49, VEHICLE_REG 49, PASSPORT 44, VOTER_ID 44, GSTIN 44, VID 44.

## Sample review (2026-12-23)

An AI assistant (Claude), not a person, reviewed a sample of up to 179 distinct cases (`python scripts/sample.py`): a stratified sample of 10 per category (120, seed 1),
then 6 per category (72, seed 2) after fixing bugs; 13 cases were in both samples. For each, it checked that the gold span covers the
whole value and nothing else, the label is right, and decoys are not real PII.

Bugs found and fixed in the generator:
1. The bank name and the IFSC prefix in the same case disagreed ("Federal Bank, IFSC ICIC0..."). Fixed: one bank
   per case.
2. "Refund will be credited to a/c ending in <full 16 digit number>" made no sense. Reworded.
3. "Card ending details for refund" reworded to "Card details for refund".
4. An em dash in one template removed (house style).

Checked and kept on purpose:
- OCR cases often break the checksum (a swapped digit). They are still gold PII: a redactor should hide a
  scanned Aadhaar even if one digit was misread.
- `near_miss_negative` invoice numbers and PNRs are 10 digits starting 6 to 9, so they look exactly like phone
  numbers. Only the context word says otherwise. Tools that flag them are not "wrong" in a dangerous way, but it
  is over-redaction.
- Phone numbers in `split_format` include US-style `(874) 675 0921` and spaced digits. Hard on purpose.

`tests/test_core.py` also checks every gold Aadhaar, VID, card and GSTIN passes its checksum (outside
`ocr_noise`), every decoy fails, and the generator output is reproducible.

## Known limits

- Synthetic and template-based: 12 categories, 8 to 18 templates each. Real text is messier.
- Small: 44 to 179 spans per label. A few points of difference between tools is noise.
- The reviewed sample is up to 179 of 840 cases (21%), read by an AI assistant, not a person.
- Language mix is English-heavy: en 581, hinglish 118, hi 99, mr 18, and only 4 cases each for ta, bn, te, gu, kn, ml.
- PERSON names and addresses are in the text but are not gold labels (v0 is about Indian ID numbers).
- The regex baseline was written by the same person as the generator, so it knows the formats.
