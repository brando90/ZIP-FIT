# Lean 4 lexical gain by statement length (01-01-2027)

**As of 01-01-2027.** The lexical gain persists across all four suffix-length quartiles against both matched controls. Weighting each scored suffix token equally increases the mean gain by 0.02240 nats per token against the 20-bin control and 0.02791 against the exact length-and-source control. The longest 10 problems account for 13.14% and 16.50% of the respective pooled gains. After excluding all 46 problems in the longest quartile, the token-pooled gains remain +0.26201 and +0.23577. The longest quartile contributes 42.24% and 46.49% of the respective gains on 39.45% of the tokens. These are retrospective lexical estimates from [Experiment 18](../18_lean4_zstd_matched_control_start_31Dec2026/results.md).

## Full-panel contrasts

The replay used all 1,302 loss values, from one Zstandard fit and six control fits across 186 ProofNet# problems. Each fit has 13,883 scored suffix tokens. Gain is the control loss minus the paired Zstandard loss in natural log units (nats) per suffix token. Each control family averages seeds 42, 43 and 44 within each problem. Equal-problem means use denominator 186. Token-pooled means weight each problem's gain by its suffix-token count and use denominator 13,883. The Zstandard mean losses were 5.12818 equal-problem and 5.06139 token-pooled. The equal-problem contrast estimates, control losses, seed estimates and win/tie/loss counts reproduce the published values within 10⁻¹² for numerical estimates and exactly for counts.

| Random control | Equal-problem gain [95% interval] | Token-pooled gain [95% interval] | Token-pooled minus equal [95% interval] | Wins / ties / losses |
|---|---:|---:|---:|---:|
| 20 length bins | +0.25227 [0.20437, 0.30081] | +0.27467 [0.22524, 0.32485] | +0.02240 [0.00472, 0.04050] | 148 / 0 / 38 |
| Exact length and source | +0.23887 [0.19036, 0.28734] | +0.26678 [0.21476, 0.31821] | +0.02791 [0.00805, 0.04832] | 146 / 0 / 40 |

The 50,000-draw bootstrap sampled paired problems with replacement. Each draw reused the same problem positions for the treatment, all controls and both weightings, and recomputed the pooled token denominator. The 20-bin gain minus the exact-control gain was +0.01340 [−0.01464, +0.04169] with equal problem weights and +0.00790 [−0.02024, +0.03675] with token weights. The intervals are marginal percentile intervals, with no new p-values. The prespecified Python random stream differs from Experiment 18's NumPy stream, which accounts for the small differences in the equal-problem interval endpoints. [Preregistered replay](PREREG.md) · [Machine-readable results](report.json).

## Paired omissions

Each problem omission removes the same problem in the treatment and all controls and recomputes both denominators over the remaining 185 problems. Each seed omission leaves two control seeds with equal weight, the fixed Zstandard treatment, and all 186 problems. The ranges are minimum and maximum estimates over those omissions.

| Random control | Leave one problem out, equal | Leave one problem out, token-pooled | Leave one control seed out, equal | Leave one control seed out, token-pooled |
|---|---:|---:|---:|---:|
| 20 length bins | [0.24723, 0.25841] | [0.26760, 0.27945] | [0.23998, 0.27016] | [0.25745, 0.30037] |
| Exact length and source | [0.23339, 0.24448] | [0.25904, 0.27313] | [0.23261, 0.24363] | [0.26003, 0.27481] |

| Omitted control seed | 20 bins, equal / token-pooled | Exact, equal / token-pooled |
|---|---:|---:|
| 42 | +0.23998 / +0.25745 | +0.24037 / +0.26549 |
| 43 | +0.27016 / +0.30037 | +0.24363 / +0.27481 |
| 44 | +0.24667 / +0.26620 | +0.23261 / +0.26003 |

## Fixed suffix-length quartiles and longest problems

The nearest-rank quartile cutoffs are 49, 69 and 92 suffix tokens. The numbers of problems at those cutoffs are 8, 3 and 3. Each tied length goes into the lower group. Full-panel counts include all 186 problems and all loss ties are exact zeros.

| Suffix tokens | Problems | Scored tokens | 20 bins, equal / pooled | 20 bins, win / tie / loss | Exact, equal / pooled | Exact, win / tie / loss |
|---|---:|---:|---:|---:|---:|---:|
| ≤49 | 47 | 1,975 | +0.13943 / +0.15058 | 32 / 0 / 15 | +0.14357 / +0.16066 | 33 / 0 / 14 |
| 50–69 | 48 | 2,832 | +0.26917 / +0.26825 | 37 / 0 / 11 | +0.24843 / +0.25068 | 38 / 0 / 10 |
| 70–92 | 45 | 3,599 | +0.31136 / +0.31825 | 37 / 0 / 8 | +0.25898 / +0.26526 | 34 / 0 / 11 |
| ≥93 | 46 | 5,477 | +0.29213 / +0.29411 | 42 / 0 / 4 | +0.30660 / +0.31435 | 41 / 0 / 5 |

The share is the tail's signed gain summed over its tokens divided by the full-panel signed gain summed over all tokens. Each of the three longest-problem cutoffs selected its target count after including ties.

| Longest subset | Scored tokens | 20 bins, gain share | 20 bins, remaining equal / pooled | Exact, gain share | Exact, remaining equal / pooled |
|---|---:|---:|---:|---:|---:|
| 1 problem (≥173 tokens) | 173 | 2.89% | +0.25020 / +0.27012 | 4.11% | +0.23541 / +0.25904 |
| 5 problems (≥151 tokens) | 814 | 5.77% | +0.25206 / +0.27495 | 7.93% | +0.23596 / +0.26092 |
| 10 problems (≥135 tokens) | 1,544 | 13.14% | +0.24816 / +0.26845 | 16.50% | +0.23026 / +0.25063 |
| 46 problems (≥93 tokens) | 5,477 | 42.24% | +0.23917 / +0.26201 | 46.49% | +0.21662 / +0.23577 |

## Limits and remaining gate

The intervals condition on the observed treatment and the six control selections. Resampling assumes exchangeable problems. Dependencies between similar problems, alternative benchmarks, and unseen control selections are outside these intervals. Suffix length can covary with other problem characteristics. The five-gram model can benefit from short shared fragments, and these loss summaries measure local token prediction. They provide no estimate of faithful Lean statement generation. The dated Experiment 18 receipt records **0/3 neural control fits**. The existing device eligibility, all-three-seed completion, compilation and judging requirements, strict unparsed-verdict fraction and adverse-assignment bound still govern the registered neural test. Live availability was outside this local replay. [Frozen registration](../18_lean4_zstd_matched_control_start_31Dec2026/PREREG.md) · [Dated readiness receipt](../19_lean4_matched_control_readiness_start_31Dec2026/results.md).

## Offline reproduction and implementation checks

Run from the repository root with Python 3.10 or newer, Git with `--no-lazy-fetch`, and the pinned blobs present locally.

```bash
E=experiments/20_lean4_lexical_length_sensitivity_start_01Jan2027
python3 -B -m unittest discover -s "$E" -v
python3 -B "$E/analyze.py" | cmp "$E/report.json" -
```

The implementation passed 14 synthetic tests and one integration test against the published receipts. A separate direct recomputation matched all 32 omission range endpoints and quartile point estimates. The package suite passed 29 tests with one optional Zstandard backend skip. The offline package demo, byte comparison of the upstream README section and identical agent files also passed. The broader Experiment 16 verifier reads neural outcome matrices outside this assignment. The replay reads just the two lexical receipts from the pinned Git revision and uses the Python standard library. The report contains aggregate statistics.
