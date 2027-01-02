# SKR-012 · Rookhaven’s Perfect Score

Jonathan Rothe · Sentinel Keep Labs · 1 January 2027

A security team received full marks on a customer case despite missing the customer’s stated meeting time. A separate constraint on incoming work would have prevented consulting alone from covering fixed costs, even with perfect collection.

[Read the four-page study](Sentinel-Keep-Labs-SKR-012.pdf) · [Inspect the methods and records](SKR-012-Methods.json) · [Try the interactive exercise](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-012)

## What the data cover

The company history through shift 3,963. The file includes selected cash checkpoints, incident timing, the scoring rubric, fixed costs and late consulting and subscription cohorts. The two cohorts use different dates. Subscription decisions include one earlier opening. Standalone consulting has its own arrival limit, independent of subscriptions.

GPT-6 Luna (gpt-6-luna, low reasoning effort) acted within a synthetic environment whose rules changed over time. This is a retrospective case study. The extract supports checks of the reported arithmetic. It omits private journals, configuration and raw state and cannot replay the simulation.

## Verify

From this directory run `python3 verify.py` with Python 3 and no third-party packages. Use `shasum -a 256 -c SHA256SUMS` to verify file integrity.
