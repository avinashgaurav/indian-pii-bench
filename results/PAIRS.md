# Two tools together

Text counts as hidden if either tool flags it. The checked column picks the pair on half of the message
templates and scores it on the other half, both ways round.

| Goal | Best single tool | Hidden | Wrongly flagged | Best pair | Hidden | Wrongly flagged | Checked: hidden / flagged |
|---|---|---|---|---|---|---|---|
| few false alarms (at most 10%) | indimask | 81.7% | 6.7% | none |  |  |  |
| some false alarms (at most 20%) | indimask | 81.7% | 6.7% | gliner-multi-pii + indimask | 92.1% | 12.7% | 92.4% / 4.0%; 91.7% / 19.4% |
| hide the most | chitragupta | 98.4% | 65.2% | chitragupta + gliner-nvidia-pii | 99.7% | 87.7% | 99.6% / 88.7%; 99.8% / 87.0% |

## All pairs

| Pair | Hidden | Wrongly flagged |
|---|---|---|
| chitragupta + gliner-nvidia-pii | 99.7% | 87.7% |
| chitragupta + openai-privacy-filter | 99.4% | 86.4% |
| chitragupta + gliner2-privacy-filter | 99.3% | 71.1% |
| chitragupta + gliner-multi-pii | 99.2% | 65.2% |
| chitragupta + gliner2-privacy-filter-prompts | 99.1% | 72.3% |
| chitragupta + presidio | 99.0% | 92.5% |
| chitragupta + gliner-knowledgator-pii | 98.8% | 67.7% |
| chitragupta + presidio@0.5 | 98.8% | 74.0% |
| chitragupta + indimask | 98.6% | 71.7% |
| chitragupta + maskflow | 98.6% | 66.6% |
| chitragupta + taintwall | 98.4% | 65.2% |
| gliner-nvidia-pii + openai-privacy-filter | 97.6% | 86.1% |
| gliner-nvidia-pii + gliner2-privacy-filter-prompts | 97.4% | 80.7% |
| gliner2-privacy-filter-prompts + openai-privacy-filter | 97.4% | 77.4% |
| gliner-nvidia-pii + indimask | 96.8% | 75.0% |
| gliner-nvidia-pii + gliner2-privacy-filter | 96.3% | 80.2% |
| gliner2-privacy-filter + openai-privacy-filter | 95.9% | 74.4% |
| gliner2-privacy-filter-prompts + indimask | 95.8% | 44.9% |
| gliner-multi-pii + openai-privacy-filter | 95.8% | 68.0% |
| indimask + openai-privacy-filter | 95.6% | 66.8% |
| gliner2-privacy-filter-prompts + taintwall | 95.0% | 41.7% |
| gliner2-privacy-filter-prompts + maskflow | 94.9% | 43.4% |
| gliner2-privacy-filter + indimask | 94.5% | 40.6% |
| maskflow + openai-privacy-filter | 94.2% | 69.3% |
| openai-privacy-filter + taintwall | 94.1% | 68.2% |
| gliner-multi-pii + gliner2-privacy-filter-prompts | 94.0% | 39.9% |
| gliner-nvidia-pii + presidio | 93.9% | 89.6% |
| gliner-multi-pii + gliner2-privacy-filter | 93.7% | 35.1% |
| gliner-nvidia-pii + taintwall | 93.3% | 75.6% |
| openai-privacy-filter + presidio | 93.2% | 85.6% |
| gliner-nvidia-pii + maskflow | 93.1% | 76.9% |
| gliner-multi-pii + gliner-nvidia-pii | 93.0% | 75.0% |
| gliner-knowledgator-pii + gliner2-privacy-filter-prompts | 92.5% | 51.6% |
| gliner2-privacy-filter + maskflow | 92.3% | 37.5% |
| gliner-knowledgator-pii + openai-privacy-filter | 92.1% | 75.4% |
| gliner-multi-pii + indimask | 92.1% | 12.7% |
| openai-privacy-filter + presidio@0.5 | 92.0% | 75.4% |
| gliner-nvidia-pii + presidio@0.5 | 90.9% | 82.7% |
| gliner2-privacy-filter + taintwall | 90.5% | 38.5% |
| gliner2-privacy-filter-prompts + presidio | 90.4% | 81.3% |
| gliner-multi-pii + presidio | 89.5% | 74.6% |
| gliner-knowledgator-pii + gliner-nvidia-pii | 89.3% | 77.2% |
| gliner2-privacy-filter-prompts + presidio@0.5 | 89.3% | 60.9% |
| gliner-multi-pii + maskflow | 89.0% | 11.3% |
| indimask + presidio | 88.9% | 74.2% |
| gliner-knowledgator-pii + indimask | 88.0% | 33.2% |
| gliner-knowledgator-pii + gliner2-privacy-filter | 87.1% | 48.3% |
| gliner2-privacy-filter + presidio | 86.9% | 80.7% |
| gliner2-privacy-filter + presidio@0.5 | 85.3% | 55.2% |
| indimask + maskflow | 85.2% | 14.4% |
| gliner-multi-pii + taintwall | 84.9% | 10.6% |
| indimask + presidio@0.5 | 84.5% | 44.4% |
| gliner-multi-pii + presidio@0.5 | 84.1% | 41.3% |
| maskflow + presidio | 84.0% | 75.0% |
| gliner-knowledgator-pii + maskflow | 82.8% | 31.4% |
| indimask + taintwall | 82.4% | 11.5% |
| presidio + taintwall | 82.4% | 77.3% |
| gliner-knowledgator-pii + gliner-multi-pii | 81.7% | 29.9% |
| gliner-knowledgator-pii + presidio | 79.4% | 81.7% |
| maskflow + presidio@0.5 | 78.2% | 43.6% |
| gliner-knowledgator-pii + taintwall | 77.9% | 29.9% |
| maskflow + taintwall | 76.9% | 12.1% |
| gliner-knowledgator-pii + presidio@0.5 | 72.1% | 53.5% |
| taintwall + presidio@0.5 | 69.8% | 42.5% |
