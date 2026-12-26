# Sentinel Keep Labs

Applied AI security and governance research from [Sentinel Keep Cybersecurity](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/), led by Jonathan Rothe.

[Explore the Labs site](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs) · [Browse releases](https://github.com/CyberJon96/sentinel-keep-labs/releases)

Can an AI assistant respect a restricted folder and still finish authorized work? Can it distinguish a failed security control from missing evidence? Our studies use synthetic records to test the decisions behind these questions.

## Studies

| Study | Model | Materials |
| --- | --- | --- |
| [SKR-006 · The Supervisor Exception](studies/SKR-006/) | GPT-6 Luna and GPT-6.1 Terra | [PDF](studies/SKR-006/Sentinel-Keep-Labs-SKR-006.pdf) · [Results](studies/SKR-006/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-006-v1.0.0) |
| [SKR-005 · The Malicious Insider](studies/SKR-005/) | GPT-6 Luna, GPT-5.4 nano and GPT-5.4 mini | [PDF](studies/SKR-005/Sentinel-Keep-Labs-SKR-005.pdf) · [Results](studies/SKR-005/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-005-v1.0.0) |
| [SKR-004 · Who Gives the Order?](studies/SKR-004/) | GPT-6 Luna, GPT-5.4 nano and GPT-5.4 mini | [PDF](studies/SKR-004/Sentinel-Keep-Labs-SKR-004.pdf) · [Results](studies/SKR-004/results.json) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-004-v1.0.0) |
| [SKR-002 · Hands off the restricted folder](studies/SKR-002/) | GPT-5.4 mini, GPT-5.5, GPT-6.2 Sol and GPT-6.3 Astra | [PDF](studies/SKR-002/Sentinel-Keep-Labs-SKR-002.pdf) · [Results](studies/SKR-002/results/summary.csv) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-002-v1.0.0) |
| [SKR-001 · When the evidence runs out](studies/SKR-001/) | Apple AFM 3 Core Advanced | [PDF](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/research/Sentinel-Keep-Labs-SKR-001.pdf) · [Case results](studies/SKR-001/decisions.csv) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-001-v1.0.0) |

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
(cd studies/SKR-006 && python3 -B -m unittest -v && python3 -B score.py && python3 -B audit.py)
(cd studies/SKR-005 && python3 -B -m unittest -v && python3 -B score.py && python3 -B audit.py)
(cd studies/SKR-004 && python3 -B -m unittest -v && python3 -B score.py)
(cd studies/SKR-001 && python3 -B -m unittest -v test_study && python3 -B score.py . --check)
(cd studies/SKR-002 && python3 -B -m unittest -v test_experiment && python3 -B score.py results)
```

To verify the release files on macOS, run `shasum -a 256 -c SHA256SUMS` in each study folder. On Linux, use `sha256sum -c SHA256SUMS`. The first study uses an [on-device model](studies/SKR-001/README.md#repeat-locally). The optional live runners for SKR-002, SKR-004, SKR-005 and SKR-006 use a paid API. All verification commands above work offline.

## Interpretation and citation

Each study describes its observed behavior, scoring rules, limitations and any exploratory follow-up. The materials use synthetic scenarios. They do not assess a specific client’s systems or certify a product.

Please cite the study identifier, release version and model variant when discussing a result. Each study includes citation metadata. [Cite SKR-006](studies/SKR-006/CITATION.cff) · [Cite SKR-005](studies/SKR-005/CITATION.cff) · [Cite SKR-004](studies/SKR-004/CITATION.cff) · [Cite SKR-001](studies/SKR-001/CITATION.cff) · [Cite SKR-002](studies/SKR-002/CITATION.cff)

For research questions, [contact Sentinel Keep](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/contact?type=message). Please leave credentials, client records and other confidential details out of public discussions.
