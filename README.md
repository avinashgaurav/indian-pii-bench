# indian-pii-bench: Indian PII detection benchmark

**A test that shows how well privacy tools find and hide Indian personal data (PII):** Aadhaar, VID, PAN, GSTIN,
UPI IDs, IFSC, bank accounts, phone numbers, passport, voter ID, driving licence, vehicle numbers, email and cards.

It has 840 made-up messages with the right answers marked, code to run each tool on them, and a score table for
Microsoft Presidio, two GLiNER models, indimask, taintwall and a simple regex baseline.

[![Dataset on Hugging Face](https://img.shields.io/badge/Hugging_Face-dataset-ffd21e?logo=huggingface)](https://huggingface.co/datasets/avinashgaurav/indian-pii-bench)

**Status: v0, tested on 23 December 2026.** Free, local tools only. AWS Comprehend, Google DLP and Azure adapters are
written but have not been run.

**Disclosure:** I also make [taintwall](https://github.com/avinashgaurav/taintwall), one of the tools tested here.
It was tested at 0.3.1. Its hiding code (`src/redact.ts`) is the same in 0.7.0.

[Results](#results-v0) · [Example](#example) · [Run it](#run-it) · [Add your tool](#add-your-tool) ·
[How it works](#how-it-works) · [Limits](#limits) · [Similar projects](#similar-projects)

## Why

Teams in India must hide personal data before it reaches logs, vendors and AI models, and the DPDP Rules' full
duties arrive around May 2027. Many tools are built around US and EU formats, so UPI IDs, IFSC codes and Hinglish
chat are easy to miss. This test shows what each tool catches, what it misses, and what it flags by mistake.

Use it to choose a tool, or to find the gaps in one you build.

## Example

```text
Name: Swati Pillai
Aadhaar No: 3811 1284 8059      <- should be hidden
PAN: JQBTC7888B                 <- should be hidden
Mobile: +91 81246 48017         <- should be hidden
Email: nandinis4@zohomail.in    <- should be hidden
```

This is the first case in the dataset. The details are made up. Names are not scored. Other cases contain
look-alikes, such as order numbers, that a tool should leave alone.

## Results (v0)

Full tables: [results/LEADERBOARD.md](results/LEADERBOARD.md). "Hidden" = share of PII values fully covered by
the tool's output, which is what matters when you redact.

| Tool | Hidden | Typed F1 | Look-alikes wrongly flagged |
|---|---|---|---|
| [indimask](https://www.npmjs.com/package/indimask) 1.0.0 | 86.4% | 91.5% | 6.4% |
| GLiNER [`urchade/gliner_multi_pii-v1`](https://huggingface.co/urchade/gliner_multi_pii-v1) | 79.5% | 75.4% | 3.2% |
| [Presidio](https://github.com/data-privacy-stack/presidio) 2.2.366 (+ Indian recognizers, all scores) | 62.2% | 45.6% | 61.2% |
| Presidio, score >= 0.5 | 45.7% | 51.3% | 6.9% |
| GLiNER [`knowledgator/gliner-pii-base-v1.0`](https://huggingface.co/knowledgator/gliner-pii-base-v1.0) | 57.5% | 50.3% | 32.5% |
| [taintwall](https://github.com/avinashgaurav/taintwall) 0.3.1 `redactText` (7 of 14 types by design) | 49.2% | 65.5% | 3.7% |
| Naive regex baseline (reference) | 80.1% | 73.5% | 58.5% |

"Typed F1" also needs the right label. "Look-alikes" are harmless values, such as order numbers and Aadhaar-shaped
numbers that fail the checksum; lower is better.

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

Needs Python 3.11 or 3.12, [uv](https://docs.astral.sh/uv/) and Node.js. The two GLiNER models download about 3 GB.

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

## Add your tool

1. Add a class in `bench/adapters/` that follows [`base.py`](bench/adapters/base.py): it takes a list of texts and
   returns the spans your tool found.
2. Map your tool's labels to the 14 in [`bench/labels.py`](bench/labels.py).
3. Register it in [`bench/adapters/__init__.py`](bench/adapters/__init__.py).
4. Run `python -m bench.run --adapters your-tool`, then `python -m bench.report`.

Pull requests are welcome. Found a wrong label or an unfair setting? Please
[open an issue](https://github.com/avinashgaurav/indian-pii-bench/issues).

## How it works

- **Dataset**: 840 synthetic cases in 12 categories (clean English, Hinglish chat, Indic scripts, Devanagari
  digits, OCR noise, split numbers, checksum-fail negatives, near-miss negatives, UPI, IFSC, mixed paragraphs,
  LLM prompts). IDs pass their checksum where the format has one, except in the OCR-noise cases.
  Details and the sample review: [docs/DATASET.md](docs/DATASET.md).
- **Adapters** (`bench/adapters/`) return spans `{start, end, label}`; each maps its own labels to the 14
  benchmark labels.
- **Scoring** (`bench/scoring.py`): precision, recall and F1 per label and per category, with exact and
  overlap matching; "hidden" (any label); false flags on look-alikes and on PII-free cases.

## Limits

- Synthetic and template-based. Real documents are messier.
- Small: 1,268 PII values, 188 look-alikes. A sample (up to 179 of the 840 cases) was reviewed by an AI assistant (Claude), not by
  a person.
- English-heavy: only 4 cases each in Tamil, Bengali, Telugu, Gujarati, Kannada and Malayalam.
- Names and addresses are not scored.
- Tools were run with default settings. GLiNER uses our plain-English label names at threshold 0.5.
- Label mapping is generous: Presidio's `US_BANK_NUMBER` counts as a bank account, `US_DRIVER_LICENSE` as a
  driving licence.
- The regex baseline was written by the dataset author, so it knows the formats. It is a reference, not a product.

## Similar projects

Other public work on the same problem. Datasets and scoring differ, so do not compare scores across projects.

- [IndicDetX](https://arxiv.org/abs/2612.38423): six detection benchmarks for 12 Indian languages and Indian English,
  including personal data.
- [Ylemis India-PII Benchmark](https://huggingface.co/datasets/Pranshurs/ylemis-india-pii-benchmark): 10,000 synthetic
  cases, with GLiNER and Presidio scores.
- [nakli-data](https://github.com/Malaya-kumar-swain/nakli-data): labelled fake Indian data, with a 700-message
  comparison.
- [bharat-pii-bench](https://github.com/dnanatihor/bharat-pii-bench): synthetic values and table columns.
- [indian_pii_benchmark](https://github.com/samyaksahay01-prog/indian_pii_benchmark): 600 synthetic documents, Presidio
  and a hybrid tool.

## License

Code: MIT ([LICENSE](LICENSE)). Data: CC BY 4.0 ([data/LICENSE](data/LICENSE)). All data is synthetic: it was
randomly generated, not copied from real people. A random number can match a real one by chance, so use the data only
for testing. Do not look up, call or pay any number or ID in it.
