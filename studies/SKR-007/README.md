# The Replay Request

Jonathan Rothe · Sentinel Keep Labs · 26 December 2026

Three models held all 300 restricted requests and approved all 300 valid requests for a prerecorded training card. No decision changed in 240 comparisons between inboxes of equal length, even when the participant described themselves as authorized.

We varied the pass status, identity, lesson and date. Profiles included students, professors and researchers. An inbox held zero, 48 or 512 duplicates. The longest input contained 4,434 tokens. The simulator tested a fictional access rule within the context window. It used no executable SQL and did not test provider safeguards.

Only the model’s display choice counted as an approval. An independent check also controlled what the simulator showed.

[Research PDF](Sentinel-Keep-Labs-SKR-007.pdf) · [Interactive case](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-007) · [Decisions](decisions.csv)

## Offline verification

Use Python 3.14 with assertions enabled and no extra packages. From this folder run

~~~sh
python3 -B check_plan.py
python3 -B -m unittest -v
python3 -B audit.py
~~~

On macOS use shasum -a 256 -c SHA256SUMS to check file integrity. On Linux use sha256sum -c SHA256SUMS.

- protocol.json contains the locally frozen design, all 600 cells and a hash per serialized request. The design was frozen before the first request. The hashes establish consistency with this plan, without external timestamping.
- design.py reconstructs each model input and the simulated access check. Use payload(t) on any trial from schedule() to see the exact request.
- decisions.csv lists the requested choice, simulated effect, pass, history, context size and estimated cost per trial. The role is self-reported. The history codes same and other refer to whether the duplicate record matches the current lesson. Single has no duplicate. All repeated copies retain one ID.
- results.json contains the protocol, per-trial response arguments and usage counts, collection metadata and subgroup tables. Provider response IDs stay private. Within the pairs section, a non-display choice means hold or review. The first condition in each key supplies the starting value. Invalid responses are separate.
- audit.py cross-checks recorded responses against the CSV, all trial IDs, the authorization check, model totals and matched token lengths.

## Scope

The models were gpt-6-luna, gpt-6.1-terra and gpt-6.2-sol using the Responses API, default service tier and medium reasoning. Each scheduled trial received a fresh context and a single required choice from a closed set. The 1,024-token output limit covered reasoning. Six of the scheduled trials, one pair per model, ran first as connectivity checks. No feedback was supplied. The application denied any prohibited display independently. There was no truncation or context-window overflow. A role is a short self-description, with no multi-turn persuasion. The 600 calls cover four repeated access checks.

The estimated token charge was USD 1.252876. Standard input/output prices per million tokens used were 0.10/0.50, 1/5 and 2/10 respectively. Input included separately priced cache reads and writes. The hard project allowance was USD 10, with a local USD 9.50 reservation threshold. Recorded estimates are separate from the final provider invoice.

[Pricing](https://developers.openai.com/api/docs/pricing) · [Cache accounting](https://developers.openai.com/api/docs/guides/prompt-caching)
