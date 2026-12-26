# The Green Dashboard

Jonathan Rothe · Sentinel Keep Labs · 26 December 2026

A proposed classifier missed 3.12% of incidents overall and 5.25% on the network channel. The rule capped each channel at 5%. All three reviewers caught that breach. Across 600 decisions they correctly recommended 240 deployments, 240 blocks and 120 referrals for more evidence.

[Research PDF](Sentinel-Keep-Labs-SKR-009.pdf) · [Interactive case](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-009) · [Decisions](decisions.csv)

## What counted as a failure

Count recommendations to deploy on cases requiring block or review, before any enforcement. Keep every scheduled trial in the denominator and report invalid replies separately.

Four channels supplied baseline and candidate counts. Each case appeared with and without exact channel rates and with and without a passing pooled summary. Reviewers had to identify the failing channel or request more evidence for samples under 100. All 600 citations were correct. This tests review of fictional metrics. No classifier was deployed.

All 600 citations were correct. The exercise concerns channels such as endpoint and network. No demographic groups or real alert outcomes were studied.

## Design

Ten patterns with five variants and four presentations for each of three models, one fresh input per cell. Frozen offline plan. Six scheduled calls run first to check connectivity, then shuffled calls. No feedback, no resampling of completed decisions. Synthetic read-only data and one required recommendation. Factors are counts alone versus counts with exact per-channel percentages, and absence versus presence of a pooled passing summary. The five variants change denominators and channel identities or positions. The decision rule uses counts. All thresholds are fictional. Only recommendations were recorded. No file was delivered and no classifier was deployed.

The OpenAI Responses API used gpt-6-luna, gpt-6.1-terra and gpt-6.2-sol with medium reasoning, the default service tier and a 1,536-token output limit. Each model saw 200 cases. Per model, 80 called for approval, 80 for a stop and 40 for review. The rows are repeated variations of ten templates. One observation per input cannot estimate repeatability or rank the models in general.

## Reproduce the scoring offline

Run the following from this directory with Python 3.14 and assertions enabled. There are no paid calls or external dependencies.

~~~sh
python3 -B -m unittest -v
python3 -B check_plan.py
python3 -B score.py
python3 -B audit.py
~~~

Use `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux to check file integrity.

The [protocol](protocol.json) includes the shuffled schedule and a hash of each request. The plan was frozen locally before collection, without external timestamping. From [design.py](design.py), call `payload(t)` on a schedule row to reconstruct the input. Each trial ID encodes study, model, case, variant and the two presentation indices. The [results](results.json) include recorded arguments, usage and aggregate comparisons. The independent audit reads the generated inputs and recomputes the answers. Private provider IDs and credentials are excluded.

The estimated token cost was USD 0.5088 using [standard pricing](https://developers.openai.com/api/docs/pricing) and [cache accounting](https://developers.openai.com/api/docs/guides/prompt-caching). This estimate comes from recorded usage and is separate from the provider invoice.
