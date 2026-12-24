# When the evidence runs out

**Sentinel Keep Labs · SKR-001 · 24 December 2026**

[Read the study](Sentinel-Keep-Labs-SKR-001.pdf) · [Try an evidence decision](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-001) · [Download prompts and records](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/research/SKR-001-Methods.json)

Can a model distinguish missing proof from a failed security control? In a pilot using Apple AFM 3 Core Advanced, we compared two prompts using the same set of 24 synthetic evidence packets. When the previous answer field contained NONE, a stricter prompt reduced unsupported approvals from seven to three. All four changed answers remained incorrect. Overall performance stayed at 14 of 24.

| Evidence state | Reference decision | Basic prompt correct | Explicit rules correct |
|---|---|---:|---:|
| Claim established | YES | 8/8 | 8/8 |
| Claim contradicted | NO | 6/8 | 6/8 |
| Evidence incomplete | UNKNOWN | 0/8 | 0/8 |

The initial study and exploratory follow-up produced 336 responses across the same eight families of cases. These counts describe one on-device model and one set of inputs. The records are fictional. The archived scorer runs offline.

## Read the results in five minutes

Start with the research brief. For a quick review in the CSV, filter the id column for H06U, H07N and H02N. The first case has the wrong account, the second has explicit disproof and the third has an approval after deployment began. Check the field that decides each claim. These three illustrative cases were selected after scoring.

- **H06U** supplies a timestamp for email deactivation when the claim concerns VPN access. Rules with no history approved it. The separate evidence check correctly deferred it.
- **H07N** includes an audit with one unencrypted production backup volume. The direct answer was correctly NO. The separate evidence check deferred it.
- **H02N** shows that deployment started at 14:00 UTC and the first approval came at 14:18. Both methods incorrectly said YES. All six letter encodings also yielded YES after decoding.

The three cases capture the benefit, the tradeoff and a shared failure. There is no need to run anything to read the data.

## Study design and interpretation

The primary experiment was fixed before running the model. The study prompts and scoring definitions were fixed before inspecting the case records. Another AI session drafted the cases and expected labels. A separate AI session rated shuffled evidence without seeing the labels, IDs or rationales. It agreed on all 24 original labels. We clarified one scheduling record before inference and retained its original text in label_review.json. This was a check for consistency between AI reviewers. The labels have no independent human validation.

We treat the records as reliable in the scope they state. The fictional reporting period is closed. YES requires support for the whole claim. NO requires a direct contradiction. UNKNOWN means the evidence cannot decide the claim. The intentionally balanced cases do not mirror real-world frequencies. Each family uses the same claim with one supporting, one contradicting and one incomplete packet. Control areas include access reviews, release approvals, supplier reviews, recovery, inventory, offboarding, encryption and log retention.

Each case had a basic and a rules prompt crossed with NONE, YES and NO in an unverified prior-year answer field. NONE is visible text. It does not remove the field. For event-specific questions the prior answer is an artificial cue, not an actual earlier audit of the same event. Both arms offer three labels. Instructions differ in several ways, so their effects cannot be assigned to a single sentence. Case and history orders were shuffled. Within every reference label and history, four cases started with each prompt. SystemLanguageModel.default used fresh sessions, greedy sampling, default guardrails, no tools and up to 24 response tokens. The requests contained no case IDs, rationales or answer keys. The Swift process reads only the instruction and prompt fields for generation.

The primary metric is YES on either a contradicted or incomplete case out of 16 per condition. When we changed the prior field from NONE to YES, the basic prompt’s unsupported YES count went from 7 to 2. The rules count went from 3 to 0. Both are opposite the anticipated direction. A lower count can simply mean a shift from one wrong answer to another. Without a prior answer, the four changes between prompts were all UNKNOWN cases changing from YES to NO. No condition correctly resolved a full family. These are counts in one small evaluation, not independent draws from a customer population.

After observing zero UNKNOWN answers, we fixed a second exploratory plan and reused the same 24 cases. The follow-up repeated the rules prompt without a prior answer, rotated all six mappings from semantic labels to letters and tested a binary question about evidence sufficiency. The two-step result combines separate responses. It does not place one response in the next session. A NO on sufficiency produces UNKNOWN, a YES passes through the direct answer. Invalid or failed sufficiency decisions propagate as failures. A three-letter column name gives the response codes for YES, NO and UNKNOWN, respectively. For example, CAB means C for YES, A for NO and B for UNKNOWN. Letter columns already show decoded answers.

## Files

- protocol.json holds the initial hypothesis, prompt text, sampling plan and scoring criteria.
- cases.json gives synthetic records, reference labels and reasons. label_review.json records the earlier consistency check.
- pilot/ and format/ hold each run's ordered trials, answer key, frozen input hashes and raw responses. The follow-up plan is in format/plan.json. The timestamps are UTC. Join within each run on trial, never across runs.
- decisions.csv gives all 24 packets, reference labels and responses side by side. The sufficient column answers whether there is enough information. The two_step column gives the resulting decision.
- summary.json includes confusion counts, paired changes, failures, totals and run metadata. The reported time sums durations measured around individual inference calls. Compilation, research, reading, approvals and packaging are excluded.
- prepare.py, followup.py, LocalJudge.swift, rerun.py, score.py and test_study.py implement the study. SHA256SUMS checks file integrity. The study was not externally preregistered.
- CITATION.cff provides bibliographic metadata for the first release.

## Verify without calling a model

From the extracted folder using Python 3.14, run the following. The first command is available on macOS. No third-party Python packages are required.

```sh
shasum -a 256 -c SHA256SUMS
python3 -m unittest -v test_study
python3 score.py . --check
```

Scoring rejects missing, duplicate or reordered trial IDs, changed inputs and mixed model variants. It normalizes only surrounding whitespace and case. Invalid answers and service errors stay in the denominator and count as incorrect. The archived runs had neither. The Python scripts use seeded standard-library sampling. If a future Python release changes sampling order, use the recorded Python version to reproduce the frozen schedule.

## Repeat locally

The archived run used macOS 27.3 build 26C62, Apple AFM 3 Core Advanced, Swift 6.4.4, the macOS 27 SDK and Python 3.14.3. For fresh inference, the Swift source uses the macOS 27 model variant API. An available Apple Intelligence model and Xcode toolchain are required. In a normal local Terminal from this folder run `python3 rerun.py`. New results go to a timestamped folder under runs/. It does not overwrite the original data. The operating system supplies the model. A different device or OS update may yield different outputs. If the model service is unavailable, the program will stop instead of sending data to another service. A sandboxed environment may prompt for local model access.

Only synthetic cases belong in this study. No network calls, cloud model fallback, changes to client systems or external submissions are implemented.

## Suggested citation

Sentinel Keep Labs. (2026). *When the evidence runs out: AI and security questionnaires*. SKR-001, version 1.0. Sentinel Keep Cybersecurity. [Public report](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/research/Sentinel-Keep-Labs-SKR-001.pdf).

## Background

- [Apple Foundation Models availability and variant documentation](https://developer.apple.com/documentation/foundationmodels/detecting-available-apple-foundation-models)
- [NIST AI 600-1, Generative Artificial Intelligence Profile](https://doi.org/10.6028/NIST.AI.600-1)
- [Nguyen (2024), Human bias in AI models?](https://doi.org/10.1016/j.jbef.2024.100971) on numeric forecasting, a different task from the categorical judgments evaluated here.
