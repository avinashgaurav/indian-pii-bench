# indian-pii-bench: Indian PII detection benchmark

**A test that shows how well privacy tools find and hide Indian personal data (PII):** Aadhaar, VID, PAN, GSTIN,
UPI IDs, IFSC, bank accounts, phone numbers, passport, voter ID, driving licence, vehicle numbers, email and cards.
Names and home addresses are scored too, in their own table.

It has 5,658 made-up messages with the right answers marked, code to run each tool on them, and a score table for
10 free tools, including OpenAI Privacy Filter, NVIDIA GLiNER-PII, Presidio, GLiNER and indimask.

[![Dataset on Hugging Face](https://img.shields.io/badge/Hugging_Face-dataset-ffd21e?logo=huggingface)](https://huggingface.co/datasets/avinashgaurav/indian-pii-bench)

**Status: v1, tested on 31 December 2026.** Free, local tools only. AWS Comprehend, Google DLP and Azure adapters are
written but have not been run. v1 uses new messages, so do not compare its scores with v0 (840 messages).

**Disclosure:** I also make [taintwall](https://github.com/avinashgaurav/taintwall), one of the tools tested here.
It was tested at 0.3.1. Its hiding code (`src/redact.ts`) is the same in 0.7.0.

[Results](#results-v1) · [Example](#example) · [Run it](#run-it) · [Add your tool](#add-your-tool) ·
[How it works](#how-it-works) · [Limits](#limits) · [Similar projects](#similar-projects)

## Why

Teams in India must hide personal data before it reaches logs, vendors and AI models, and the DPDP Rules' full
duties arrive around May 2027. Many tools are built around US and EU formats, so UPI IDs, IFSC codes and Hinglish
chat are easy to miss. This test shows what each tool catches, what it misses, and what it flags by mistake.

Use it to choose a tool, or to find the gaps in one you build. **[Try the demo in your browser](https://huggingface.co/spaces/avinashgaurav/indian-pii-bench-demo).**

## Example

```text
Name: Rakesh Verma              <- should be hidden (scored in its own table)
Aadhaar No: 274094321044        <- should be hidden
PAN: QSHFK8182Z                 <- should be hidden
Mobile: 9228062355              <- should be hidden
Email: rohanr38@gmail.com       <- should be hidden
```

This is the first case in the dataset. The details are made up. Other cases contain
look-alikes, such as order numbers, that a tool should leave alone.

## Results (v1)

<!-- scores -->
| Tool | Hidden | Look-alikes wrongly flagged | Types covered | Right label | Messy text | Speed (100 messages) |
|---|---|---|---|---|---|---|
| [Chitragupta](https://huggingface.co/LatentAILabs/chitragupta-pii-indic) | 98.4% | 65.2% | 13 of 14 | 91.5% | 89.4% | 11 s |
| [OpenAI Privacy Filter](https://huggingface.co/openai/privacy-filter) | 88.7% | 65.2% | 4 of 14 | 30.9% | 67.6% | 14 s |
| [NVIDIA GLiNER-PII](https://huggingface.co/nvidia/gliner-PII) | 87.7% | 74.6% | 14 of 14 | 68.8% | 88.0% | 27 s |
| [GLiNER2 Privacy Filter](https://huggingface.co/fastino/gliner2-privacy-filter-PII-multi), our label names | 86.2% | 39.6% | 14 of 14 | 86.3% | 78.1% | 8.4 s |
| [indimask](https://www.npmjs.com/package/indimask) 1.0.0 | 81.7% | 6.7% | 14 of 14 | 98.9% | 11.3% | under 0.1 s |
| Simple rules (reference, not a product) | 81.5% | 63.8% | 14 of 14 | 85.0% | 8.8% | under 0.1 s |
| GLiNER2 Privacy Filter, its own label names | 75.6% | 34.5% | 10 of 14 | 60.5% | 67.1% | 10 s |
| GLiNER [`urchade/gliner_multi_pii-v1`](https://huggingface.co/urchade/gliner_multi_pii-v1) | 75.2% | 6.0% | 14 of 14 | 83.1% | 62.2% | 11 s |
| [maskflow](https://pypi.org/project/maskflow-sdk/) 0.9.2 | 71.9% | 8.8% | 13 of 14 | 92.8% | 11.0% | 0.4 s |
| [Presidio](https://github.com/data-privacy-stack/presidio) 2.2.366 (+ Indian recognizers, all scores) | 63.6% | 74.2% | 9 of 14 | 71.3% | 23.3% | 0.4 s |
| GLiNER [`knowledgator/gliner-pii-base-v1.0`](https://huggingface.co/knowledgator/gliner-pii-base-v1.0) | 57.5% | 27.3% | 14 of 14 | 74.1% | 41.2% | 5.2 s |
| Presidio, score >= 0.5 | 47.6% | 39.5% | 9 of 14 | 62.2% | 12.5% | 0.4 s |
| [taintwall](https://github.com/avinashgaurav/taintwall) 0.3.1 `redactText` | 43.6% | 4.8% | 7 of 14 | 98.2% | 3.3% | under 0.1 s |
<!-- /scores -->

All of these run on your own computer.

- **Hidden**: personal data fully hidden, across all 14 types. Higher is better.
- **Look-alikes wrongly flagged**: harmless values, such as order numbers and Aadhaar-shaped numbers that fail the
  checksum, that the tool hid under any label. Lower is better.
  Not counted: dates, PIN codes, and a PAN found inside a bad GSTIN. This choice changes who flags the least: taintwall,
  which I make, is at 4.8% and GLiNER (urchade) at 6.0%. With dates and PIN codes counted, they are at 6.9% and 5.1%.
- **Types covered**: how many of the 14 types the tool is built for, or was asked to find.
- **Right label**: when it found personal data, how often it named the right type.
- **Messy text**: personal data hidden when the text has scanning errors or split numbers.
- **Speed**: rough time on one Mac, without a graphics card and without start-up time.

Per type, per category, precision, recall and F1: [results/LEADERBOARD.md](results/LEADERBOARD.md).

### Which one should I use?

Try two together, and hide what either one flags:

<!-- pairs -->
| Goal | Best pair | Hidden | Look-alikes wrongly flagged |
|---|---|---|---|
| Hide a lot, with at most 20% false alarms | GLiNER `urchade/gliner_multi_pii-v1` + indimask | 92.1% | 12.7% |
| Hide as much as possible | Chitragupta + NVIDIA GLiNER-PII | 99.7% | 87.7% |
<!-- /pairs -->

The first pair is fast rules plus a small AI model that also reads messy text. To check it was not luck, we picked the
pair on half of the message templates and scored it on the other half, both ways round. The same pair won each time and
hid 92% in both halves, but its wrong flags varied: 4% in one half and 19% in the other. We also looked for a pair with
at most 10% false alarms, and none made it. All pairs: [results/PAIRS.md](results/PAIRS.md).

### Names and addresses

<!-- names -->
| Tool | Names hidden | Addresses fully hidden | Shop and place names wrongly flagged |
|---|---|---|---|
| Chitragupta | 100.0% | 70.2% | 42.3% |
| GLiNER2 Privacy Filter, its own label names | 94.1% | 5.2% | 22.7% |
| GLiNER2 Privacy Filter, our label names | 93.8% | 4.4% | 25.8% |
| OpenAI Privacy Filter | 84.9% | 45.2% | 15.4% |
| maskflow 0.9.2 | 80.8% | 0.4% | 75.4% |
| GLiNER `knowledgator/gliner-pii-base-v1.0` | 78.1% | 32.5% | 27.3% |
| NVIDIA GLiNER-PII | 77.5% | 53.2% | 60.4% |
| Presidio 2.2.366 (+ Indian recognizers, all scores) | 76.7% | 11.1% | 51.5% |
| GLiNER `urchade/gliner_multi_pii-v1` | 60.6% | 50.0% | 0.0% |
| indimask | 12.3% | 25.0% | 0.0% |
<!-- /names -->

Tools that hid no names or addresses are left out. Presidio and maskflow find
parts of most addresses, but rarely all of one. GLiNER2 misses most of them. Presidio has no address label, so its
"location" counts as one; that also means a correctly spotted public place counts against it here.

### What stood out

- **No single tool wins on everything.** Chitragupta hides the most but flags about two thirds of the look-alikes. indimask
  flags few and is fast, but hides only about 1 in 9 values in messy text.
- **Messy text beats the rule-based tools.** indimask, maskflow, taintwall and the simple rules hide about 11% of it or less.
  Chitragupta hides 89% and NVIDIA GLiNER-PII 88%.
- **Indian scripts matter, even when the ID is in ordinary digits.** Chitragupta hides every ID in the 10 Indian languages.
  indimask drops from 94% in Hindi to between 66% and 76% in the others, because its hint words are Hindi and English.
- **OpenAI Privacy Filter hides well but cannot name Indian IDs.** It has 8 broad labels, so an Aadhaar number usually comes back as
  `account_number` or a phone number. Cards count as covered: it hides most of them, usually as `account_number` too.
- **Devanagari digits** (९८७६५ ४३२१०): Chitragupta 100%, GLiNER2 90% with our label names and 68% with its own, NVIDIA GLiNER-PII 3%, the knowledgator model 2%.
- **Label names matter.** GLiNER2 hides 86.2% with our plain-English label names and 75.6% with its own built-in ones.
- **Presidio has no UPI, IFSC or Indian bank account recognizer**; it hides about 1 in 5 UPI IDs and IFSC codes, and
  only by accident.

Many messages share a template, so treat gaps of a few points as noise. The leaderboard gives a range for each tool.

## Run it

Needs Python 3.11 or 3.12, [uv](https://docs.astral.sh/uv/) and Node.js. The models download about 10 GB in all; run
only the tools you want.

```bash
uv venv -p 3.12 .venv && uv pip install -p .venv/bin/python -e ".[presidio,gliner,cloud,dev]" "torch<2.11"
uv pip install -p .venv/bin/python https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.8.0/en_core_web_lg-3.8.0-py3-none-any.whl
(cd node && npm install)

.venv/bin/python scripts/generate.py --check        # dataset matches the generator
.venv/bin/python -m bench.run --adapters regex-baseline,presidio,taintwall,indimask,gliner-multi-pii,gliner-knowledgator-pii
.venv/bin/python -m bench.report                    # writes results/results.json and results/LEADERBOARD.md
.venv/bin/python -m bench.pairs                     # best two tools together: results/PAIRS.md
.venv/bin/python scripts/readme_tables.py           # refreshes the tables above
.venv/bin/python scripts/build_demo.py              # refreshes the browser demo in demo/
.venv/bin/python -m pytest -q
```

These tools run in a second environment, so they do not change the packages the first tools were tested with:

```bash
uv venv -p 3.12 .venv-models && uv pip install -p .venv-models/bin/python -e ".[gliner,models,maskflow]" gliner==0.2.30 torch==2.10.0 transformers==5.22.2
uv pip install -p .venv-models/bin/python https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
.venv-models/bin/python -m bench.run --adapters chitragupta,openai-privacy-filter,gliner-nvidia-pii,gliner2-privacy-filter,gliner2-privacy-filter-prompts,maskflow
.venv-models/bin/python -m bench.report
.venv-models/bin/python -m bench.speed --adapters maskflow   # optional: time a tool on 100 messages, then run bench.report again
```

Chitragupta runs Python code that ships inside its model repo, pinned to one version.

`torch<2.11` is pinned because torch 2.16 breaks the `transformers` version GLiNER uses.
taintwall is compiled from its `src/redact.ts` into `node/vendor/taintwall/` (commit in `SOURCE.json`).

**Paid adapters** (AWS Comprehend, Google DLP, Azure AI Language, a Claude baseline) are written and tested
against fake clients, but not run. They skip unless credentials are set and `--yes-spend-money` is passed. Cost
dry run: `python -m bench.cost`. Setup steps: [docs/CLOUD_SETUP.md](docs/CLOUD_SETUP.md).

Estimated cost for one pass over the 5,658 messages (prices read 2026-12-23, estimates only): AWS about $1.70, Google
about $0.02, Azure about $5.66 (Azure's price is UNVERIFIED, the page hides it). The free tiers cover all of AWS and
Google; Azure's covers 5,000 records a month, so about $0.66 is left.
Sources: [AWS](https://aws.amazon.com/comprehend/pricing/),
[Google](https://cloud.google.com/sensitive-data-protection/pricing),
[Azure](https://azure.microsoft.com/en-us/pricing/details/cognitive-services/language-service/).

## Add your tool

1. Add a class in `bench/adapters/` that follows [`base.py`](bench/adapters/base.py): it takes a list of texts and
   returns the spans your tool found.
2. Map your tool's labels to the 14 IDs and contacts, plus `PERSON` and `ADDRESS`, in [`bench/labels.py`](bench/labels.py).
3. Register it in [`bench/adapters/__init__.py`](bench/adapters/__init__.py).
4. Run `python -m bench.run --adapters your-tool`, then `python -m bench.report`.

Pull requests are welcome. Found a wrong label or an unfair setting? Please
[open an issue](https://github.com/avinashgaurav/indian-pii-bench/issues).

## How it works

- **Dataset**: 5,658 synthetic cases in 14 categories (clean English, Hinglish chat, 10 Indian languages, Devanagari
  digits, OCR noise, split numbers, checksum-fail negatives, near-miss negatives, UPI, IFSC, mixed paragraphs,
  LLM prompts, names and addresses, shop and place names). IDs pass their checksum where the format has one, except in the OCR-noise cases.
  Details and the sample review: [docs/DATASET.md](docs/DATASET.md).
- **Adapters** (`bench/adapters/`) return spans `{start, end, label}`; each maps its own labels to the
  benchmark's: 14 IDs and contacts, plus names and addresses.
- **Scoring** (`bench/scoring.py`): precision, recall and F1 per label and per category, with exact and
  overlap matching; "hidden" (any label); false flags on look-alikes and on PII-free cases.

## Limits

- Synthetic and template-based. Real documents are messier.
- 5,658 messages come from 1,097 templates, so they carry less information than 5,658 real ones would.
- The messages were written and sample-checked by an AI assistant (Claude), not by a person. **No native speaker has checked
  the Indian-language text.** Corrections are welcome.
- Addresses are in English, Hinglish and Hindi only.
- Tools were run with default settings. GLiNER models use our plain-English label names at threshold 0.5.
- Some tools were built for Indian data (Chitragupta, indimask, maskflow, taintwall). The others were not.
- Speed was timed once, with other apps open. Treat it as rough.
- Label mapping is generous: OpenAI's `account_number` and Presidio's `US_BANK_NUMBER` count as a bank
  account, and `US_DRIVER_LICENSE` as a driving licence.
- The regex baseline was written by the dataset author, so it knows the formats. It is a reference, not a product.

## Demo

**[Open the demo](https://huggingface.co/spaces/avinashgaurav/indian-pii-bench-demo)**

It is a web page that runs taintwall, indimask and the simple rules in your browser, and shows saved results for every
tool. Nothing you paste leaves your computer. The code is in `demo/`. To run it on your computer: `python3 -m http.server -d demo`, then open
`http://localhost:8000`. If the page looks empty, refresh it.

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
