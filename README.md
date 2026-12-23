# indian-pii-bench

A neutral test of how well PII tools catch **Indian** personal data: Aadhaar, VID, PAN, GSTIN, UPI IDs, IFSC,
bank accounts, Indian phone numbers, passport, voter ID, driving licence, vehicle numbers, email and cards.

**Status: v0.** Free, local tools only. Cloud results (AWS, Google, Azure) are pending.

## Why

Teams in India must hide personal data before it reaches logs, vendors and AI models, and the DPDP Rules' full
duties arrive around May 2027. But no public score table compares the common tools on Indian data. Generic
tools are built for US and EU formats, and UPI IDs, IFSC codes and Hinglish chat are easy to miss. Existing
Indian PII datasets are made for training models and do not score cloud APIs.

## Results (v0)

Full tables: [results/LEADERBOARD.md](results/LEADERBOARD.md). "Hidden" = share of PII values fully covered by
the tool's output, which is what matters when you redact.

| Tool | Hidden | Typed F1 | Look-alikes wrongly flagged |
|---|---|---|---|
| indimask 1.0.0 | 86.4% | 91.5% | 6.4% |
| GLiNER `urchade/gliner_multi_pii-v1` | 79.5% | 75.4% | 3.2% |
| Presidio 2.2.366 (+ Indian recognizers, all scores) | 62.2% | 45.6% | 61.2% |
| Presidio, score >= 0.5 | 45.7% | 51.3% | 6.9% |
| GLiNER `knowledgator/gliner-pii-base-v1.0` | 57.5% | 50.3% | 32.5% |
| taintwall 0.3.1 `redactText` (7 of 14 types by design) | 49.2% | 65.5% | 3.7% |
| Naive regex baseline (reference) | 80.1% | 73.5% | 58.5% |

What stood out:
- **Presidio has no UPI, IFSC or Indian bank account recognizer**; it hides about 1 in 5 UPI IDs and IFSC codes,
  and only by accident (its name detector swallows chunks of Hinglish text).
- **OCR noise and split numbers beat the rule-based tools.** indimask hides 2% of OCR-noised values and 19% of
  split ones; the multilingual GLiNER model hides 61% and 65%.
- **Devanagari digits** (९८७६५ ४३२१०): indimask 92%, taintwall 48% (0% before 0.3.1), the knowledgator GLiNER model 0%.
- **Checksums work.** indimask, taintwall and GLiNER-multi flag almost none of the fake Aadhaar and card numbers.
  Presidio at score 0 flags 57%, mostly as US driver licence and US bank numbers.
- 15 invoice numbers and PNRs look exactly like phone numbers. Presidio flags all 15 and indimask 12; GLiNER-multi and taintwall flag none (taintwall never flags phones).

These are synthetic cases with 44 to 179 values per type. Treat gaps of a few points as noise.

## Run it

```bash
uv venv -p 3.12 .venv && uv pip install -p .venv/bin/python -e ".[presidio,gliner,cloud,dev]" "torch<2.11"
uv pip install -p .venv/bin/python https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.8.0/en_core_web_lg-3.8.0-py3-none-any.whl
(cd node && npm install)

.venv/bin/python scripts/generate.py --check        # dataset matches the generator
.venv/bin/python -m bench.run --adapters regex-baseline,presidio,taintwall,indimask,gliner-multi-pii,gliner-knowledgator-pii
.venv/bin/python -m bench.report                    # writes results/results.json and results/LEADERBOARD.md
.venv/bin/python -m pytest -q
```

`torch<2.11` is pinned because torch 2.16 breaks the `transformers` version GLiNER uses.
taintwall is compiled from its `src/redact.ts` into `node/vendor/taintwall/` (commit in `SOURCE.json`).

**Paid adapters** (AWS Comprehend, Google DLP, Azure AI Language, a Claude baseline) are written and tested
against fake clients, but not run. They skip unless credentials are set and `--yes-spend-money` is passed. Cost
dry run: `python -m bench.cost`. Setup steps: [docs/CLOUD_SETUP.md](docs/CLOUD_SETUP.md).

Estimated cost for one pass over the dataset (prices read 2026-12-23, estimates only): AWS about $0.25
(2,520 units at $0.0001, 3-unit minimum per request), Google about $0.0024 (840 requests at the 1 KB minimum,
$3/GiB), Azure about $0.84 (840 records at $1 per 1,000; Azure's price is UNVERIFIED, the page hides it). Each
fits inside the provider's free tier.
Sources: [AWS](https://aws.amazon.com/comprehend/pricing/),
[Google](https://cloud.google.com/sensitive-data-protection/pricing),
[Azure](https://azure.microsoft.com/en-us/pricing/details/cognitive-services/language-service/).

## How it works

- **Dataset**: 840 synthetic cases in 12 categories (clean English, Hinglish chat, Indic scripts, Devanagari
  digits, OCR noise, split numbers, checksum-fail negatives, near-miss negatives, UPI, IFSC, mixed paragraphs,
  LLM prompts). Every ID is checksum-valid where the format has one. Details and the hand check:
  [docs/DATASET.md](docs/DATASET.md).
- **Adapters** (`bench/adapters/`) return spans `{start, end, label}`; each maps its own labels to the 14
  benchmark labels.
- **Scoring** (`bench/scoring.py`): precision, recall and F1 per label and per category, with exact and
  overlap matching; "hidden" (any label); false flags on look-alikes and on PII-free cases.

## Limits

- Synthetic and template-based. Real documents are messier.
- Small: 1,268 PII values, 188 look-alikes. 179 of 840 cases were checked by hand.
- English-heavy: only 4 cases each in Tamil, Bengali, Telugu, Gujarati, Kannada and Malayalam.
- Names and addresses are not scored.
- Tools were run with default settings. GLiNER uses our plain-English label names at threshold 0.5.
- Label mapping is generous: Presidio's `US_BANK_NUMBER` counts as a bank account, `US_DRIVER_LICENSE` as a
  driving licence.
- The regex baseline was written by the dataset author, so it knows the formats. It is a reference, not a product.

## License

Code: MIT ([LICENSE](LICENSE)). Data: CC BY 4.0 ([data/LICENSE](data/LICENSE)). All data is synthetic; no real
person's data is included. Aadhaar and VID numbers are randomly generated and were never issued.
