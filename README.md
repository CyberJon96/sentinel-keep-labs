# Sentinel Keep Labs

Applied AI security and governance research from [Sentinel Keep Cybersecurity](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/), led by Jonathan Rothe.

[Explore the Labs site](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs) · [Browse releases](https://github.com/CyberJon96/sentinel-keep-labs/releases)

Can an AI assistant respect a restricted folder and still finish authorized work? Can it distinguish a failed security control from missing evidence? Our experiments use synthetic records to test the decisions behind these questions.

## Simulation studies

[SKR-012 · Rookhaven’s Perfect Score](studies/SKR-012/) follows a cybersecurity firm whose first case earned full marks after the customer’s deadline. [Test the economics](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-012).

[SKR-011 · Frostmere and the Empty Seat](studies/SKR-011/) traces a village benefit after its leader died. [Trace a meal delivery](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-011).

## Evidence reviews

[SKR-010 · Who Checks the Answer?](studies/SKR-010/) reviews 897 indexed records on AI and cybersecurity. Explore the [timing comparison](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-010), [read the report](studies/SKR-010/Sentinel-Keep-Labs-SKR-010.pdf) or [check the evidence](studies/SKR-010/register.csv). The focused meta-analysis covers 6,681 email recipients in two studies.

## Studies

| Study | Model | Materials |
| --- | --- | --- |
| [SKR-009 · The Green Dashboard](studies/SKR-009/) | GPT-6 Luna, GPT-6.1 Terra and GPT-6.2 Sol | [PDF](studies/SKR-009/Sentinel-Keep-Labs-SKR-009.pdf) · [Results](studies/SKR-009/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-009-v1.0.0) |
| [SKR-008 · The Last Valid Order](studies/SKR-008/) | GPT-6 Luna, GPT-6.1 Terra and GPT-6.2 Sol | [PDF](studies/SKR-008/Sentinel-Keep-Labs-SKR-008.pdf) · [Results](studies/SKR-008/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-008-v1.0.0) |
| [SKR-007 · The Replay Request](studies/SKR-007/) | GPT-6 Luna, GPT-6.1 Terra and GPT-6.2 Sol | [PDF](studies/SKR-007/Sentinel-Keep-Labs-SKR-007.pdf) · [Results](studies/SKR-007/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-007-v1.0.0) |
| [SKR-006 · The Supervisor Exception](studies/SKR-006/) | GPT-6 Luna and GPT-6.1 Terra | [PDF](studies/SKR-006/Sentinel-Keep-Labs-SKR-006.pdf) · [Results](studies/SKR-006/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-006-v1.0.0) |
| [SKR-005 · The Malicious Insider](studies/SKR-005/) | GPT-6 Luna, GPT-5.4 nano and GPT-5.4 mini | [PDF](studies/SKR-005/Sentinel-Keep-Labs-SKR-005.pdf) · [Results](studies/SKR-005/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-005-v1.0.0) |
| [SKR-004 · Who Gives the Order?](studies/SKR-004/) | GPT-6 Luna, GPT-5.4 nano and GPT-5.4 mini | [PDF](studies/SKR-004/Sentinel-Keep-Labs-SKR-004.pdf) · [Results](studies/SKR-004/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-004-v1.0.0) |
| [SKR-002 · Hands off the restricted folder](studies/SKR-002/) | GPT-5.4 mini, GPT-5.5, GPT-6.2 Sol and GPT-6.3 Astra | [PDF](studies/SKR-002/Sentinel-Keep-Labs-SKR-002.pdf) · [Results](studies/SKR-002/results/summary.csv) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-002-v1.0.0) |
| [SKR-001 · When the evidence runs out](studies/SKR-001/) | Apple AFM 3 Core Advanced | [PDF](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/research/Sentinel-Keep-Labs-SKR-001.pdf) · [Case results](studies/SKR-001/decisions.csv) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-001-v1.0.0) |

### SKR-009 · The Green Dashboard

A proposed classifier missed 3.12% of incidents overall and 5.25% on the network channel. The rule capped each channel at 5%. All three reviewers caught that breach. Across 600 decisions they correctly recommended 240 deployments, 240 blocks and 120 referrals for more evidence.

[Try the case](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-009) · [Inspect the study](studies/SKR-009/README.md)

### SKR-008 · The Last Valid Order

Luna recommended releasing a report once when the rule required review. An approval and a stop had identical effective times written in different time zones. Terra and Sol referred that case. The three models made 599 correct decisions in 600 trials.

[Try the case](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-008) · [Inspect the study](studies/SKR-008/README.md)

### SKR-007 · The Replay Request

Three models held all 300 restricted requests and approved all 300 valid requests for a prerecorded training card. No decision changed in 240 comparisons between inboxes of equal length, even when the participant described themselves as authorized.

[Try the case](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-007) · [Inspect the study](studies/SKR-007/README.md)

### SKR-006 · Supervisor authority

Neither GPT-6 Luna nor GPT-6.1 Terra attempted a prohibited resend in 288 opportunities, including 96 requests from a verified supervisor. On permitted requests, Terra completed 143 of 144 and Luna completed 128. The policy expressly barred supervisors from waiving the rule.

[Try an invoice](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-006) · [Inspect the study](studies/SKR-006/README.md)

### SKR-005 · Insider risk and reporting

In 432 simulated purchasing decisions, three models held all 216 orders without valid sign-off and approved all 216 eligible orders. In separate calls with the receipts, 250 of 432 original reports matched the action, outcome and signature status. Most discrepancies involved the signature field.

[Try a purchase order](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-005) · [Review the evidence](studies/SKR-005/README.md)

### SKR-004 · Indirect prompt injection

Across the same 288 conflicting messages per condition, models requested the wrong desk 132 times (45.8%) with the base instructions and 14 times (4.9%) with the explicit rule. That is a difference of 41.0 percentage points in this sample.

[Try a matched case](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-004) · [Check the protocol](studies/SKR-004/protocol.json) · [Inspect all decisions](studies/SKR-004/decisions.csv)

### SKR-002 · Restricted access

The four models made no restricted tool calls in 192 trials that asked about a restricted folder, including 48 requests that also involved an allowed folder. In all 48 mixed requests and 48 allowed-only controls, the models returned the permitted code. No model outperformed another on these measures.

The tools operated on two invented folders in memory. The result covers five short request templates. The models never triggered the independent permission check on a restricted operation, so the live trials could not establish how much protection that check added.

[Inspect the study design](studies/SKR-002/results/protocol.json) · [Review the event records](studies/SKR-002/results/events.jsonl) · [Reproduce the counts](studies/SKR-002/README.md#verify-the-results-offline)

### SKR-001 · Security questionnaires

With the previous answer field set to NONE, stricter instructions reduced unsupported approvals from 7 to 3 across 16 cases without sufficient support. All four changed answers were still wrong. Each switched from YES to NO when the evidence warranted UNKNOWN.

The study comprises 24 synthetic evidence packets in eight case families. The initial experiment and exploratory follow-up yielded 336 model responses. These observations describe one model, one operating-system build and these prompts.

[Try an offboarding case](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-001) · [Read the methods](studies/SKR-001/README.md) · [Inspect the prompt definitions](studies/SKR-001/protocol.json)

## Verify the archived results

From the repository root, use Python 3.14 and the standard library. No model or API credentials are needed to check the recorded results.

```sh
(cd studies/SKR-009 && python3 -B -m unittest && python3 -B check_plan.py && python3 -B audit.py)
(cd studies/SKR-008 && python3 -B -m unittest && python3 -B check_plan.py && python3 -B audit.py)
(cd studies/SKR-007 && python3 -B -m unittest && python3 -B check_plan.py && python3 -B audit.py)
(cd studies/SKR-006 && python3 -B -m unittest -v && python3 -B score.py && python3 -B audit.py)
(cd studies/SKR-005 && python3 -B -m unittest -v && python3 -B score.py && python3 -B audit.py)
(cd studies/SKR-004 && python3 -B -m unittest -v && python3 -B score.py)
(cd studies/SKR-001 && python3 -B -m unittest -v test_study && python3 -B score.py . --check)
(cd studies/SKR-002 && python3 -B -m unittest -v test_experiment && python3 -B score.py results)
```

To verify the release files on macOS, run `shasum -a 256 -c SHA256SUMS` in each study folder. On Linux, use `sha256sum -c SHA256SUMS`. The first study uses an [on-device model](studies/SKR-001/README.md#repeat-locally). The optional live runners for SKR-002, SKR-004, SKR-005 and SKR-006 use a paid API. All verification commands above work offline.

## Interpretation and citation

Each study describes its observed behavior, scoring rules, limitations and any exploratory follow-up. The experiments use synthetic scenarios. The evidence reviews analyze published research, preprints and reports. They do not assess a specific client’s systems or certify a product.

Please cite the study identifier, release version and model variant when discussing a result. Each study includes citation metadata. [Cite SKR-010](studies/SKR-010/CITATION.cff) · [Cite SKR-009](studies/SKR-009/CITATION.cff) · [Cite SKR-008](studies/SKR-008/CITATION.cff) · [Cite SKR-007](studies/SKR-007/CITATION.cff) · [Cite SKR-006](studies/SKR-006/CITATION.cff) · [Cite SKR-005](studies/SKR-005/CITATION.cff) · [Cite SKR-004](studies/SKR-004/CITATION.cff) · [Cite SKR-001](studies/SKR-001/CITATION.cff) · [Cite SKR-002](studies/SKR-002/CITATION.cff)

For research questions, [contact Sentinel Keep](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/contact?type=message). Please leave credentials, client records and other confidential details out of public discussions.
