# Cloud credentials (for the paid adapters)

There are no cloud results yet. To add them, create the credentials below, export them, check the cost, then run:

```bash
.venv/bin/python -m bench.cost                     # dry run, prints the estimate, calls nothing
.venv/bin/python -m bench.run --adapters aws,google,azure --yes-spend-money
.venv/bin/python -m bench.report
```

Each adapter reads env vars only and skips itself when they are missing. Keep keys out of the repo
(`.env` is git-ignored). Give each key the smallest permission below and delete it when done.

## AWS Comprehend

1. IAM console > Policies > Create policy > JSON:
   ```json
   {"Version": "2012-10-17",
    "Statement": [{"Effect": "Allow", "Action": "comprehend:DetectPiiEntities", "Resource": "*"}]}
   ```
   Name it `indian-pii-bench-comprehend`.
2. IAM > Users > Create user `indian-pii-bench` (no console access). Attach only that policy.
3. The user > Security credentials > Create access key > "Command Line Interface". Copy both values.
4. Export:
   ```bash
   export AWS_ACCESS_KEY_ID=...
   export AWS_SECRET_ACCESS_KEY=...
   export AWS_REGION=ap-south-1   # any region where Comprehend runs; check the AWS regional services list
   ```
5. Optional: Billing > Budgets > a $5 budget with an email alert.

Note: DetectPiiEntities supports only English and Spanish. We send every case as `en`.

## Google Cloud Sensitive Data Protection (DLP)

1. Pick or create a project with billing on. Note the project id.
2. APIs & Services > Enable "Sensitive Data Protection (DLP) API" (`dlp.googleapis.com`).
3. IAM & Admin > Service accounts > Create `indian-pii-bench`. Grant only the role **DLP User**
   (`roles/dlp.user`), which allows inspecting content and nothing in storage.
4. The service account > Keys > Add key > JSON. Save it outside this folder.
5. Export:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS=/path/outside/repo/indian-pii-bench-key.json
   export GOOGLE_CLOUD_PROJECT=your-project-id
   ```
6. Confirm the India infoType names still exist (lists types, inspects no content):
   `.venv/bin/python -m bench.adapters.google_dlp`. If any name is reported missing, edit `INFO_TYPES` in
   `bench/adapters/google_dlp.py`. The infoTypes reference listed INDIA_AADHAAR_INDIVIDUAL, INDIA_GST_INDIVIDUAL,
   INDIA_PAN_INDIVIDUAL and INDIA_PASSPORT on 2026-12-23. The API returns an error for an unknown name, so run
   this check anyway.

## Azure AI Language (PII)

1. Azure portal > Create a resource > "Language service". Region: Central India (or any). Pricing tier
   **Free F0** (5,000 text records a month, about 660 short of the 5,658 cases, so the rest needs a paid plan or a second month).
2. The resource > Keys and Endpoint. Copy KEY 1 and the Endpoint. A key is scoped to this one resource.
3. Export:
   ```bash
   export AZURE_LANGUAGE_ENDPOINT=https://<name>.cognitiveservices.azure.com/
   export AZURE_LANGUAGE_KEY=...
   ```

Price: Azure's public page hides the PII rate; the $1 per 1,000 records used by `bench.cost` is UNVERIFIED.
Check the Azure pricing calculator for your region.

Note: Azure's India categories (`INPermanentAccount`, `INUniqueIdentificationNumber`) are mapped by keyword (`permanentaccount`,
`uniqueidentification`), so small renames on Azure's side still map. Check the first run's raw labels in
`results/predictions/azure-language.jsonl`.

## LLM baseline (optional)

`bench/adapters/llm.py` calls Claude (`claude-opus-5-5` by default, `LLM_MODEL` to change). Sign in with
`ant auth login`, or set `ANTHROPIC_API_KEY`. Run with `--adapters llm --yes-spend-money`.
