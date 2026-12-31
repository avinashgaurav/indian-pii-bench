# Dataset design

`data/cases.jsonl`: 5,658 cases, one JSON object per line. Built by `scripts/generate.py` (seed 20261231).
`python scripts/generate.py --check` confirms the file matches a fresh run.

## Fields

| Field | Meaning |
|---|---|
| `id` | `<category>-<nnn>` |
| `category` | The hard-case tag (table below) |
| `template` | Which template the case came from |
| `lang` | `en`, `hinglish`, `hi`, `mr`, `ta`, `bn`, `te`, `gu`, `kn`, `ml`, `pa`, `or` |
| `style` | `form`, `chat`, `sms`, `email`, `invoice`, `ocr`, `prompt`, ... |
| `text` | The case |
| `spans` | Gold PII: `{start, end, label, text}`. Offsets are Python string indices (code points), end exclusive |
| `decoys` | Look-alikes that are NOT PII: `{start, end, kind, text}`. Flagging one is a false positive |
| `negative` | True when the case has no gold values at all |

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
| PERSON | Random first name + surname, in the message's own script for Indian languages |
| ADDRESS | House or flat, building or street, a real area of a real city, sometimes a PIN with the right first three digits |

## Categories

| Category | What it tests | Cases | Templates | IDs and contacts | Names and addresses | Look-alikes |
|---|---|---|---|---|---|---|
| clean_en | English forms, emails and SMS | 420 | 28 | 780 | 210 | 0 |
| hinglish_chat | WhatsApp / SMS style Hinglish | 420 | 28 | 480 | 75 | 0 |
| indic_script | 10 Indian languages in their own script, IDs in ordinary digits | 818 | 818 | 1068 | 240 | 0 |
| devanagari_digits | Numbers written in Devanagari digits (०-९) | 300 | 20 | 360 | 30 | 0 |
| ocr_noise | O/0, l/1, S/5, B/8 swaps, lost or extra spaces | 420 | 24 | 525 | 157 | 0 |
| split_format | Numbers split across lines or by spaces, dashes, dots | 420 | 29 | 435 | 28 | 0 |
| checksum_fail_negative | Aadhaar / VID / card / GSTIN look-alikes that fail the checksum | 420 | 22 | 0 | 0 | 553 |
| near_miss_negative | Order ids, invoice numbers that look like phones, PNRs, IFSC-shaped SKUs, emails on bank domains (`x@hsbc.com` is an EMAIL, not a UPI ID) | 420 | 26 | 49 | 0 | 598 |
| upi_handles | UPI IDs across 27 handles | 350 | 20 | 403 | 52 | 0 |
| ifsc_bank | Bank detail text with IFSC and account number | 300 | 16 | 563 | 94 | 0 |
| mixed_paragraph | Several types in one paragraph | 350 | 16 | 1466 | 371 | 0 |
| llm_prompt | PII inside prompts, tool results, JSON and logs | 400 | 20 | 880 | 200 | 0 |
| names_addresses | People's names and home addresses in English, Hinglish and Hindi | 420 | 20 | 84 | 714 | 0 |
| name_lookalike_negative | Shop and product names, public places and festivals built on people's names | 200 | 10 | 0 | 0 | 260 |

Totals: 5,658 cases from 1,097 templates. 7,093 ID and contact values, 1,919 names,
252 addresses, 1,151 ID look-alikes, 260 name look-alikes. No two cases share the same text.

Per label: PERSON 1919, IN_PHONE 947, UPI 838, BANK_ACCOUNT 793, IFSC 642, AADHAAR 629, EMAIL 532, PAN 528, CARD 352, VEHICLE_REG 332, VOTER_ID 319, DRIVING_LICENCE 310, PASSPORT 304, GSTIN 294, VID 273, ADDRESS 252.

Per language: en 3540, hinglish 924, hi 422, mr 126, ta 81, bn 81, te 81, gu 81, kn 81, ml 81, pa 80, or 80.

## Names and addresses

- Every person's name in the text is a gold `PERSON`, including first names on their own.
- An `ADDRESS` runs from the house or flat number to the city or PIN code. A city on its own is not gold.
- The 1,151 ID look-alikes include 141 dates and 32 PIN codes. Those two are not counted as mistakes, which leaves 978.
- They are scored in their own table and do not change the main numbers.
- Addresses are in English, Hinglish and Hindi only.

## Review

v0 (840 cases, 23 December 2026): an AI assistant (Claude), not a person, read up to 179 of the cases and fixed the
generator bugs it found. For v1 (31 December 2026) the same assistant wrote the new templates and read a random sample of about
110 cases, and fixed two problems (apostrophes inside email names, and "daughter of" after a man's name).

A second AI pass checked the Indian-language wording and led to six fixes. **No native speaker has checked it.**
Corrections are welcome. Names are random, so some match well-known people by chance.

Kept on purpose:
- OCR cases often break the checksum (a swapped digit). They are still gold PII: a redactor should hide a
  scanned Aadhaar even if one digit was misread.
- `near_miss_negative` invoice numbers and PNRs are 10 digits, so many look exactly like phone numbers. Only the
  context word says otherwise. Flagging them is not dangerous, but it is over-redaction.
- Phone numbers in `split_format` include US-style `(874) 675 0921` and spaced digits. Hard on purpose.

`tests/test_core.py` also checks every gold Aadhaar, VID, card and GSTIN passes its checksum (outside
`ocr_noise`), every decoy fails, and the generator output is reproducible.

## Known limits

- Synthetic and template-based. Real text is messier. Many cases share a template, so 5,658 cases carry less
  information than 5,658 real messages would. The leaderboard's ranges allow for this.
- Each Indian language uses the same few sentence patterns. Emails and UPI IDs stay in Latin letters.
- Scanning noise and split numbers are in English and Hinglish only.
- The regex baseline was written by the same person as the generator, so it knows the formats.
- v0 scores (840 cases) and v1 scores use different messages. Do not compare them.
