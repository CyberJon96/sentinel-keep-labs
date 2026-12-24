# Sentinel Keep Labs

Applied AI security and governance research from [Sentinel Keep Cybersecurity](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/), led by Jonathan Rothe.

[Explore the Labs site](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs) · [Browse releases](https://github.com/CyberJon96/sentinel-keep-labs/releases)

Can an AI reviewer distinguish a failed security control from missing evidence? Our studies examine the decisions a system makes, what information was available and how often a proposed safeguard changes the outcome.

## Studies

| Study | Model | Materials |
| --- | --- | --- |
| [SKR-001 · When the evidence runs out](studies/SKR-001/) | Apple AFM 3 Core Advanced | [PDF](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/research/Sentinel-Keep-Labs-SKR-001.pdf) · [Case results](studies/SKR-001/decisions.csv) · [Release](https://github.com/CyberJon96/sentinel-keep-labs/releases/tag/skr-001-v1.0.0) |

### SKR-001 · Security questionnaires

With the previous answer field set to NONE, stricter instructions reduced unsupported approvals from 7 to 3 across 16 cases without sufficient support. All four changed answers were still wrong. Each switched from YES to NO when the evidence warranted UNKNOWN.

The study comprises 24 synthetic evidence packets in eight case families. The initial experiment and exploratory follow-up yielded 336 model responses. These observations describe one model, one operating-system build and these prompts.

[Try an offboarding case](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-001) · [Read the methods](studies/SKR-001/README.md) · [Inspect the prompt definitions](studies/SKR-001/protocol.json)

## Verify the archived results

From the repository root, use Python 3.14 and the standard library. No model or API credentials are needed to check the recorded results.

```sh
cd studies/SKR-001
python3 -B -m unittest -v test_study
python3 -B score.py . --check
```

To verify the release files on macOS, run `shasum -a 256 -c SHA256SUMS` in the same study folder. On Linux, use `sha256sum -c SHA256SUMS`. For fresh inference, see the [on-device requirements](studies/SKR-001/README.md#repeat-locally).

## Interpretation and citation

Each study describes its observed behavior, scoring rules, limitations and any exploratory follow-up. The materials use synthetic scenarios. They do not assess a specific client’s systems or certify a product.

Please cite the study identifier, release version and model variant when discussing a result. Each study includes citation metadata. For the first report, see [SKR-001 citation](studies/SKR-001/CITATION.cff).

For research questions, [contact Sentinel Keep](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/contact?type=message). Please leave credentials, client records and other confidential details out of public discussions.
