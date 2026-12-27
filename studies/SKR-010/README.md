# Who Checks the Answer?

**SKR-010 · Sentinel Keep Labs · Jonathan Rothe · 27 December 2026 · v1.0.0**

Where does AI save security teams time, and what still needs a second look?

[Eight-page report](Sentinel-Keep-Labs-SKR-010.pdf) · [Interactive ticket comparison](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/labs#skr-010) · [Study register](register.csv) · [Results](SKR-010-Methods.json) · [Source index](sources.json)

## Findings

Across eight university security tickets, assisted work took 4,061 seconds compared with 6,308 manually. In the four cases where the manual attempt came first, the reduction was 56.3%. In the other four it was 3.9%. Ticket mix, order and the familiarity of the two researchers with their own tool all complicate interpretation. Compare Table I of [Banstola et al.](https://www.ndss-symposium.org/wp-content/uploads/wosoc26-02.pdf#page=4).

In [Bono’s triage experiment](https://arxiv.org/pdf/2511.13860v1#page=6), each 25-message queue included one deliberately incorrect benign verdict on a threat. The visible-AI group missed that threat 46% of the time versus 17% in control. The comparison changes ordering as well as access to advice. The reported 6.53-fold throughput estimate uses a modeled closure rule and corpus ground truth.

In two workplace simulations, the risk ratio for a recipient clicking a generic AI-written versus human-written message was 0.99 (approximate 95% interval 0.79–1.25). The studies give little support for a universal advantage to either author type. Specific message content, context and delivery affect the result. Two studies leave considerable uncertainty.

## What we searched

This is an exploratory evidence map with a focused meta-analysis. It has three distinct denominators.

1. **897 indexed records.** OpenAlex supplied a seeded sample of 300 English-indexed records with abstracts in each of 2024, 2025 and 2026 through 27 December. The title query paired AI terms with specific security terms. See [retrieve.py](retrieve.py) for the full filter and seed 20261227. We kept indexed articles, preprints, chapters and reviews. Records may be misclassified, abbreviate their abstracts or share underlying experiments. The sample is stratified equally across years and does not reflect annual publication volume.
2. **90 records screened by three models.** [draw.py](draw.py) ranks identifiers within year using SHA-256 of a fixed study prefix and the identifier and takes the first 30. See [codebook](codebook.txt) and [individual decisions](audit.csv). Only these records received three separate abstract classifications. We did not read 897 full papers.
3. **Selected original tables and reports.** We followed up on interpretable operational and workforce outcomes using targeted public literature searches, including sources outside the register. The [source index](sources.json) gives locators in PDF order. Register 423 maps to Bethany, 441 to the SAGE classroom study and 846 to the later ChatSpamDetector record. We checked Koide's specific 2024 v2 preprint. Claims about that table apply only to that version. Targeted retrieval included analyst triage, incident summaries, generic simulated email clicks, AI-assisted phishing detection and hiring. It was not exhaustive or preregistered.

[corpus.py](corpus.py) keeps the first normalized DOI match, identical normalized abstract over 420 original characters, or equal normalized title with at least 0.80 Jaccard similarity of normalized word sets. [The three removals](duplicates.csv) are kept separately. Generic identical titles alone did not trigger removal. OpenAlex IDs and ordinal numbers are stable within this release. Authors retain rights to their work. The package contains no copied abstracts or full papers.

### What the automated screen can tell us

The binary columns following doi in register.csv flag overlapping, case-insensitive expressions in titles plus reconstructed abstracts. See [review.py](review.py) for exact rules. False positives include FPR and false negatives include FNR. Broader language about detection includes terms such as sensitivity which have other meanings. A term count cannot establish whether a metric was measured. The same pattern of more false-positive than false-negative language appears in the article-only subset, 67 versus 3 among 617 records. Changes in the mix of papers, database coverage and our title search can all move these counts.

GPT-6 Luna performed basic screening, GPT-6.1 Terra checked study design and GPT-6.2 Sol provided the highest tier of independent review. Each classified all 90 records in isolation from the other ratings. Before comparison we validated IDs and order, including correction of a misaligned draft. An exploratory arXiv exercise had exposed a reversed exclusion rule. Its ratings and records do not enter this sample, and the sources were never added together. A lead AI reviewed disagreements against the supplied abstracts and compiled the synthesis. This is AI-assisted research without independent human peer review.

Unanimous on 82 of 90. Pair agreement was 84/90 (Luna and Terra), 88/90 (Terra and Sol) and 82/90 (Luna and Sol). Fleiss' kappa was 0.896. Shared model lineage and the possibility of shared errors limit the interpretation. Final labels were H 1, S 5, M 35, O 47 and X 2. The term map retains the two off-topic items because relevance was adjudicated only for this subsample. No human-task prevalence is inferred for the full literature.

## Focused meta-analysis

An initial question about analyst misses could not support a common effect across the identified studies. The email click comparison was selected after source inspection. We required organizational email simulations, generic AI and manual arms, recorded link clicks and exact recipient counts for both arms. This asks about the messages received by people, a different outcome from automated detector accuracy. We excluded personalized or authority-specific arms, [SMS ratings](https://arxiv.org/abs/2406.13049), [personalized campaigns](https://arxiv.org/abs/2412.00586), and studies of analyst verdicts. We used one contrast per study to avoid reusing groups. We did not pool elapsed times from differing workflows, projections, or survey responses.

| Source | AI clicks / recipients | Manual clicks / recipients | Risk ratio (95% interval) |
| --- | ---: | ---: | ---: |
| [Bethany et al., Table 2](https://arxiv.org/pdf/2401.09727v2#page=10) | 73 / 1,508 | 68 / 1,520 | 1.08 (0.78–1.49) |
| [Czybik et al., Table 2](https://www.usenix.org/system/files/usenixsecurity26-czybik.pdf#page=9) | 65 / 1,735 | 79 / 1,918 | 0.91 (0.66–1.25) |

Bethany reports recipients. Czybik reports delivered messages separately from sent messages. Given AI counts a of n and manual counts b of m, we computed log((a/n)/(b/m)), with variance 1/a − 1/n + 1/b − 1/m. We weighted the two log ratios by inverse variance, then exponentiated the mean and the endpoints at ±1.96 standard errors. This common-effect summary is conditional on the two pairs of messages and treats recipient outcomes as independent. It cannot separate authorship from the messages themselves. We did not estimate between-organization variation or publication bias with two studies. Equal log weights yield 0.992. Using sent counts for Czybik alone gives 0.944 (0.751–1.186), a sensitivity check with mixed denominator definitions. Delivery could itself depend on the message. Neither confidence interval establishes equivalence.

## How to reproduce the arithmetic

Run these commands with Python 3.10 or later in the study folder. Verification uses the frozen register, classification data and published counts. No model service, API key or third-party Python package is required.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B review.py
shasum -a 256 -c SHA256SUMS
```

To reconstruct the search in a separate directory, copy retrieve.py, corpus.py, draw.py, review.py, sources.json and audit.csv there. Run retrieve.py, corpus.py, draw.py and then review.py --tag. Only retrieve.py uses the network and requires curl plus access to OpenAlex. The index is mutable. If the draw changes, use the archived register for verification and obtain fresh ratings before using a new sample. Never silently transfer ratings to different records.

For the timing analysis, input pairs in seconds follow Table I in published order. The sensitivity series drops each ticket once. For the detector analysis we recomputed all 36 published percentages from 12 confusion matrices and required agreement to two decimal places. Prevalence scenarios apply Bayes' rule under fixed error rates. All examples are aggregate reanalyses of reported results. We did not rerun participant experiments or infer research misconduct.

[Send a correction with a study ID, source version and table number](https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/contact?type=message).
