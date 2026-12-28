VERDICT: FAIL
CRITICAL_ISSUES: 2
MAJOR_ISSUES: 16
MINOR_ISSUES: 13

**Commit audited:** `23b4045001949cdfac4e22a8f1430288b9396b63`

**Recommendation:** Hold the DMLR v2 submission and arXiv v3 replacement pending corrections. The package improvements are largely sound, and the positive Zstandard results deserve reporting. The principal blockers are the interpretation of the preregistered hypotheses, statistical reporting, and discrepancies between the manuscript and its supporting artifacts.

The audit was strictly read-only. I made no repository changes, generated no files, and ran no training, compilation, or external judging jobs.

For readability, file references below use these directory abbreviations.

| Prefix | Exact directory |
|---|---|
| `P/` | `paper_latex/DMLR_2026_ZipFit_v2/` |
| `R/` | `paper_latex/mega_tech_report/results/` |
| `E10/` | `experiments/10_dmlr_submission_v2_start_29Nov2026/` |
| `E11/` | `experiments/11_tmlr_major_revision_phase1_start_29Nov2026/` |
| `E12/` | `experiments/12_lean4_autoformalization_length_control_start_02Dec2026/` |
| `E13/` | `experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/` |
| `E14/` | `experiments/14_humaneval_target_eval_leakage_audit_start_13Dec2026/` |
| `E15/` | `experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/` |
| `E16/` | `experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/` |

## Critical issues

### C1. [CRITICAL] Experiment 13's preregistered verdict is INVALID

**Files:** `P/06c_deconfounded_validation.tex:86,89`, `README.md:36`, `R/13_lean4_7b_powered_length_structure.tex:5,8`.

**Evidence:** `E13/aggregate.json:4–9` explicitly records:

```json
"invalid": ["judge controls"],
"H13": "INVALID (judge controls)",
"H13a": "INVALID (judge controls)",
"H13b": "INVALID (judge controls)"
```

`E13/PREREG.md:27,48` requires an unparsed rate of at most 2% and gives failed controls precedence over positive outcomes. The observed rate was 244/6,853 = 3.56%.

The manuscript acknowledges the breached threshold but presents Experiment 13's conclusions as established findings. Furthermore, `E16/results.md:45–46` shows that the two pivotal comparisons lose statistical significance under adverse imputation.

| Contrast | Original gain | Adverse gain | Adverse raw p |
|---|---:|---:|---:|
| gzip-6 − length-matched random | +1.29 pp | +0.91 pp | 0.0514 |
| gzip-6 − gzip-0 | +1.21 pp | +0.69 pp | 0.1186 |

Both original gains also fall below the stated 1.5-percentage-point practical margin.

**Minimal fix:** Explicitly report the preregistered `INVALID` outcome everywhere Experiment 13 is summarized. Retain its numerical results as exploratory evidence, distinguish compiler-only outcomes, and report both adverse sensitivity results. A later rejudging analysis should retain the original verdict in the historical record.

### C2. [CRITICAL] Experiment 15 does not satisfy H15a as written

**Files:** `P/06c_deconfounded_validation.tex:87`, `E15/results.md:12–15`, `R/15_deconfounded_zstd_dict_vs_bge_knn.tex:5,8`, `README.md:33`.

**Evidence:** `E15/PREREG.md:34–36` requires one eligible deconfounded selector, `zstd_dict_lenstrat` or `ncd_ols_resid`, to beat **both** random and length-matched random under the superiority rule.

The manuscript combines two different selectors to claim success.

| Selector | Comparator | Gain | Outcome |
|---|---|---:|---|
| Raw Zstd dictionary | Length-matched random | +1.85 pp | Positive |
| Stratified Zstd dictionary | Random | +1.92 pp | Positive |
| Stratified Zstd dictionary | Length-matched random | **+0.66 pp** | **Fails** |

`E15/aggregate15.json:1369–1398` gives the third comparison's 95% confidence interval of **[−0.74, +2.12] pp**, raw `p=0.3652`, exploratory Holm `p=1.0`, and relative gain of 12.83%.

Amendment A1 at `E15/PREREG.md:42–47` establishes a five-comparison primary family. It does not explicitly rewrite H15a's conjunction. Additionally, the two adverse-imputation gains of +1.47 and +1.40 pp fall below the 1.5 pp practical margin.

**Minimal fix:** Report H15a as unsupported under its original formulation. Report the two successful A1 primary contrasts individually. Remove “clears all preregistered bars” and distinguish statistical superiority over zero from practical superiority.

## Major issues

### M1. [MAJOR] Bootstrap p-values exceed the available numerical resolution

**Files:** `E16/run_snap_exp15_closure_audit.py:55–69,92`, `E15/aggregate15.py:37–43`, `P/01_abstract.tex:13`, `P/06c_deconfounded_validation.tex:29–35,86–87`.

**Evidence:** The implementation calculates

\[
\hat p=2\min\{\Pr_*(\Delta^*\leq0),\Pr_*(\Delta^*\geq0)\}
\]

using 10,000 resamples. Its smallest positive two-sided estimate is 0.0002. Zero observed tail events do not establish an underlying Holm-adjusted `p<0.0001`.

Indeed, the same Zstd comparison reported as Holm `p<0.0001` in Experiment 15 gives raw `0.0002` and Holm `0.0008` with Experiment 16's bootstrap seed, as recorded in `E16/results/exp13_15_statistical_and_zdict_closure.json:116–133`.

**Minimal fix:** Report zero-tail counts and resampling resolution, use a finite-resampling correction, and increase the number of draws for extreme-tail claims. Recompute Holm adjustments from the corrected values. Clearly identify these as bootstrap-based approximate tests.

### M2. [MAJOR] Equivalence is exploratory and sensitive to missing-label assumptions

**Files:** `P/06c_deconfounded_validation.tex:87`, `E16/results.md:16,42,52`, `README.md:37`.

**Evidence:** The two one-sided tests (TOST) confidence-interval criterion is implemented correctly for a nominal 5% test using the 90% percentile interval.

The interpretation exceeds the evidence.

| Zstd dictionary − gzip-6 | 90% CI, pp | ±1.5 pp equivalence |
|---|---:|---|
| Baseline missing-as-false | [−0.1232, +1.2769] | Pass |
| Zstd missing-as-true, gzip missing-as-false | [+0.5376, +2.2625] | Fail |

The latter also fails ±2.0 pp equivalence. See `E16/results/exp13_15_statistical_and_zdict_closure.json:641–657,704–716`.

`E15/results.md:17` explicitly acknowledges that no equivalence margin was prespecified.

**Minimal fix:** Describe the result as exploratory equivalence under the baseline imputation policy. Report the failing sensitivity scenario and avoid presenting equivalence as an unconditional closure of H15b.

### M3. [MAJOR] The asserted cause of all 434 unparsed judgments is unproven

**Files:** `E16/run_snap_exp15_closure_audit.py:149,159`, `E16/results.md:33,49`, `P/06c_deconfounded_validation.tex:60,89`.

**Evidence:** The audit checks whether the retained reply contains at least **480 characters**. The judge writer at `E13/judge.py:79,83–88` stores only `txt[-500:]` and requests `enable_thinking=False` when supported.

Neither the generated token count nor the generation finish reason is retained. A long saved character suffix cannot establish that decoding reached exactly 512 tokens or that chain-of-thought exhaustion caused the missing verdict.

The verified observation is 434 unparsed entries among 11,278 unique cache entries, all with saved replies of at least 480 characters.

**Minimal fix:** Replace causal assertions with “consistent with possible output-length truncation.” Save generated token counts, finish reasons, and parser outcomes in future judgments. Rejudge using a versioned cache because `E13/judge.py:69` otherwise skips existing failures.

### M4. [MAJOR] Judge missingness denominators describe different populations

**Files:** `P/01_abstract.tex:13`, `P/06c_deconfounded_validation.tex:89`, `E13/judge.py:48–68,91–95`.

**Evidence:** The quoted 244/6,853 and 226/5,847 rates are calculated over deduplicated judge items including controls and greedy generations. The manuscript describes them as fractions of compiled sampled outputs.

Summing the actual per-arm sample counts in `E16/results/exp13_15_statistical_and_zdict_closure.json:13–112` produces:

| Population | Experiment 13 | Experiment 15 |
|---|---:|---:|
| Judge-item counts | 244/6,853 = 3.56% | 226/5,847 = 3.87% |
| Compiled sampled-output counts | 263/8,040 = **3.27%** | 239/6,512 = **3.67%** |

**Minimal fix:** Report both populations and explicitly define deduplication, controls, greedy generations, and sampled-output weighting. Preserve the judge-item rate for evaluating the original gate.

### M5. [MAJOR] Experiment 16 silently accepts incomplete statistical inputs

**Files:** `E16/run_snap_exp15_closure_audit.py:80,121–137,175–176,183,212–214,249–250,288–296`.

**Evidence:** The script silently ignores corrupted cache records, treats missing compiler records as compilation failures, skips duplicate generation cells, skips absent comparison arms, and compares seed counts without checking seed identities.

Missing an arm can shrink the Holm family while the resulting field remains named `holm_primary5`.

**Minimal fix:** Require the complete arm-by-seed manifest, exact paired seed IDs, 186 consistent problem IDs, 16 samples per problem, unique or identical duplicate records, compiler-cache coverage, and exactly five primary comparisons. Abort on violations.

### M6. [MAJOR] Experiment 16's selection-distribution audit did not execute successfully

**Files:** `E16/run_snap_exp15_closure_audit.py:351–369`, `E15/select15.py:127–136`, `E16/results/exp13_15_statistical_and_zdict_closure.json:1477–1479`.

**Evidence:** The consumer searches for `selections/*.jsonl`. The producer writes `selections/*.json` containing an `ids` array.

The saved result contains:

```json
"discovered_selection_files": [],
"ks_distances": {},
"zlib_zdict_32k_jaccard_vs_exp13_15_arms": {}
```

Consequently, this audit supplies no independent Kolmogorov–Smirnov (KS) or Jaccard confirmation of the selected subsets. The manuscript's raw Zstd KS of 0.0736 is present in narrative reporting but lacks the claimed Experiment 16 verification.

**Minimal fix:** Read the actual JSON selection schema, resolve IDs against the frozen pool, require every expected selection, and regenerate the missing comparisons.

### M7. [MAJOR] The full-pool raw-DEFLATE comparison uses incompatible length and target definitions

**Files:** `E16/run_snap_exp15_closure_audit.py:308–318,339–347`, `E16/results.md:29`, `E15/select15.py:154–160`.

**Evidence:** Experiment 16 falls back to whitespace word counts and constructs a target using `-- {nl}\n{formal}`. Experiment 15 loads the frozen tokenizer counts from `ntok.npy` and constructs targets using `statement_doc(..., strip_header(...))`.

The reported comparison between correlations −0.5307, −0.7134, and −0.8200 therefore mixes different length measures and target representations. The saved 31,221-document “top 2M” result also uses the fallback budget.

**Minimal fix:** Use the same frozen target rendering, token counts, pool IDs, and budget-filling convention for all scorers. Retain 5.89 seconds as a standalone throughput observation with its actual input definition.

### M8. [MAJOR] The 41.4× timing claim disagrees with the committed measurement

**Files:** `P/01_abstract.tex:13`, `P/06c_deconfounded_validation.tex:52–56,60,67–70,87`, `README.md:33`, `R/15_deconfounded_zstd_dict_vs_bge_knn.tex:5,8`.

**Evidence:** The actual `E15/selection_summary.json:47–58` contains:

| Measurement | Manuscript | Saved JSON |
|---|---:|---:|
| Zstd dictionary | 0.98 s | **0.9945364 s** |
| Dense BGE retrieval | 155.7 s | **147.2042 s** |
| Trained Zstd dictionary | 52 KB | 51,999 B |
| gzip-6 | 40.6 s | No corresponding same-run measurement located |

Even accepting 40.6 seconds, the recorded Zstd time gives **40.82×**, not 41.4×.

`E15/select15.py:78,171–183` also times scoring separately from sorting and saving selections. The dense retrieval timing includes additional model-related work.

**Minimal fix:** Identify and commit the specific timing source behind each reported value, use consistent measurement boundaries, and distinguish CPU from GPU measurements. Otherwise use the saved times and remove the unsupported cross-run ratio.

### M9. [MAJOR] Package parity is overstated across two different dictionary algorithms

**Files:** `README.md:37`, `P/06b_mechanics.tex:59`, `P/06c_deconfounded_validation.tex:55,87`, `zip_fit/zipfit.py:228–239`, `E15/select15.py:60–79`.

**Evidence:** The shipped scorer computes raw-DEFLATE gain:

\[
g_{\text{DEFLATE}}(x)=
\frac{C_{\rm raw}(x)-C_D(x)}{|x|_{\rm UTF8}}.
\]

The Experiment 15 headline scorer trains a Zstandard dictionary and computes:

\[
g_{\text{Zstd}}(x)=
\frac{C_{\rm raw}(x)-C_D(x)}{C_{\rm raw}(x)}.
\]

The compressors, dictionary construction, dictionary sizes, normalization, and levels differ. Package parity with Experiment 10 cannot establish parity with Experiment 15.

**Minimal fix:** Scope the bit-for-bit parity claim to the four verified Experiment 10 configurations. Give the exact Experiment 15 equation separately and reference its research implementation.

### M10. [MAJOR] The 28.19× heap reduction is attributed to the wrong benchmark

**Files:** `P/06c_deconfounded_validation.tex:87`, `E16/run_local_package_audit.py:157–198`, `E16/results.md:28–29`.

**Evidence:**

| Measurement | Peak Python heap |
|---|---:|
| Synthetic legacy list retention, 2,000 × 185 | 11.750 MiB |
| Running-sum `lz4_block`, 2,000 × 185 | 0.417 MiB |
| Raw-DEFLATE `zdict`, 2,000 × 185 | 0.476 MiB |
| Full 114,656-document `zdict` run | No heap measurement |

The 28.19× ratio belongs to `lz4_block`. The equivalent dictionary comparison is approximately 24.7×. The legacy baseline synthesizes retained floats rather than executing the full historical ranker.

**Minimal fix:** Separate the two heap measurements from the full-pool throughput result and describe the legacy baseline accurately.

### M11. [MAJOR] The mixed-length mechanics pool is miscounted

**Files:** `P/06b_mechanics.tex:20,57`, `E16/results.md:16,20`, `R/10_dmlr_v2_cpu_mechanics_study.tex:8`, `R/16_package_v110_parity_and_exp15_closure.tex:8`.

**Evidence:** `E16/run_local_package_audit.py:65–71` constructs:

| Component | Actual count |
|---|---:|
| Short ProofNet | 30 |
| Long ProofNet | 30 |
| Short prose | 186 |
| Long prose | 30 |
| **Total** | **276** |

The matched pool contains 372 items. The mixed pool contains **276**, rather than 432.

Thus the actual mixed-pool comparison count is:

\[
276\times185=\mathbf{51,060},
\]

rather than 79,920.

The saved parity check at `E16/run_local_package_audit.py:113–119` compares exact scores for the mixed pool and reports only the matched-pool area under the receiver operating characteristic curve (AUROC). I independently confirmed exact score parity on both actual pools.

**Minimal fix:** Correct every pool and pair count, describe the short-ProofNet subsampling, and add a matched-pool exact-score assertion.

### M12. [MAJOR] The claimed causal decomposition exceeds the experimental design

**Files:** `P/06c_deconfounded_validation.tex:86,88`, `README.md:36`, `R/13_lean4_7b_powered_length_structure.tex:5,8`.

**Evidence:** The arithmetic decomposition of +2.54 pp into +1.25 pp and +1.29 pp is valid. The interpretation of the latter component as isolated syntactic structure is unsupported.

`E13/PREREG.md:52` explicitly limits the estimand because the Lean-Workbook source proportions differ substantially.

| Selection | Lean-Workbook share |
|---|---:|
| Top within-length NCD | 16.4% |
| Bottom within-length NCD | 2.6% |
| Raw gzip | 24.0% |
| gzip-0 | 32.4% |

The comparison includes source-composition changes. The explanation attributing BGE's lower compilation rate to prose-oriented embedding semantics is also untested.

**Minimal fix:** Present the decomposition descriptively and describe the within-length effect as including source shifts. Identify both proposed mechanisms as hypotheses.

### M13. [MAJOR] HumanEval results support a narrower conclusion than “purely length” and “no memorization”

**Files:** `P/01_abstract.tex:7,13`, `P/06c_deconfounded_validation.tex:42–43`, `P/07_conclusion.tex:14,21`, `README.md:34,38`, `R/14_humaneval_leakage_audit.tex:5,8`.

**Evidence:** The gzip-6 versus length-matched random result is −1.00 pp with a 95% interval of [−2.44, +0.43]. This supports failure to demonstrate additional benefit. It cannot identify the entire causal mechanism.

Experiment 14 studies a reconstructed Python pool. Within-Alpaca overlap is similar to random, but residual overlap is present elsewhere. The CodeParrot overlap is approximately 1.41% versus 0.47%–0.70% under random selection. Ten-gram evaluation overlap also remains elevated.

Ranking stability across target choices does not exclude memorization by the trained models or reconstruct the exact historical training exposure.

**Minimal fix:** State that length and source composition explain much of the observed enrichment on the audited pool, that gzip-6 failed the length-control comparison, and that the leakage audit cannot rule out historical instance-level memorization.

### M14. [MAJOR] The unified 7B candidate count and individual confidence intervals lack reproducible provenance

**Files:** `P/06c_deconfounded_validation.tex:49,67–77`, `E13/aggregate.json:1616`, `E15/aggregate15.py:115–121`, `E15/results.md:6,26–36`.

**Evidence:** The manuscript reports 68,295 unique verified 7B candidates.

- Experiment 13 records 50,849 unique candidates.
- Experiment 15 reports 34,188 unique candidates.
- Experiment 12 records 34,107 candidates for the earlier 1.5B study.
- **34,107 + 34,188 = 68,295**, suggesting a possible cross-experiment count substitution.

The actual deduplicated 7B union cannot be established from these counts alone.

Additionally, all 22 per-arm `faithful@1` and `compile@1` confidence intervals in Table 5 are not reconstructible from `aggregate15.json`, which retains per-seed summaries and contrast intervals. The underlying 7B problem-level matrices and judge caches are absent from this commit.

**Minimal fix:** Compute the actual unique union using normalized candidate keys, explicitly distinguish controls and greedy outputs, and commit sanitized per-problem outcome matrices plus the per-arm bootstrap script and results.

### M15. [MAJOR] Small-sample Spearman significance is materially overstated

**Files:** `P/04_interventional.tex:24–29`, `E10/run_cpu_mechanics_study.py` in the Figure 3 reanalysis.

**Evidence:** The reported Spearman p-values use an asymptotic approximation for samples of only five to seven corpora. I independently enumerated the rank permutations.

| Subset | Reported p | Exact two-sided p |
|---|---:|---:|
| GPT-2, all seven | 0.00045 | 0.00278 |
| GPT-2, leave-one-out | 0.00480 | 0.01667 |
| GPT-2, five shared | **0.03739** | **0.08333** |
| Mistral-7B, all six | **0.04156** | **0.05833** |
| Mistral-7B, leave-one-out | 0.18812 | 0.23333 |

Two nominal significance calls change at the 5% threshold. The ordinary least-squares estimates and leverage diagnosis remain supported.

**Minimal fix:** Replace the asymptotic Spearman p-values with exact permutation results and retain the manuscript's observational interpretation.

### M16. [MAJOR] The DMLR workshop-extension disclosure is inaccurate

**Files:** `E10/openreview_checklist_v2.md:55`, `README.md:17`, `E16/HONEST_VENUE_AND_AWARD_ASSESSMENT_12-28-2026.md:30`.

**Evidence:** The checklist states that the workshop covered only legacy code generation and describes autoformalization and the LESS comparison as additions. The [official ICML 2025 poster abstract](https://icml.cc/virtual/2025/48702) already discusses autoformalization and reports the 18.86% versus 18.06% comparison.

The [DMLR submission policy](https://data.mlr.press/submissions.html) specifies **more than 30%** new material for extended submissions. The checklist says at least 30%.

**Minimal fix:** Correct the workshop history and identify the genuinely new material, particularly the mechanics study, leverage reanalysis, disjoint evaluations, length controls, and sensitivity analyses. Document the extension against the actual workshop artifact.

## Minor issues

### m1. [MINOR] The header-floor terminology needs a mathematical qualification

**Files:** `P/03_zip_fit.tex:36–56`, `P/01_abstract.tex:11`, `P/06b_mechanics.tex:57,59`.

**Evidence:** The identity and conditional length ceiling are correct. The header contribution is a guaranteed lower bound only under payload subadditivity. Additive compression gives equality. Unrelatedness alone does not imply either condition.

The default concatenation also need not satisfy \(C(xy)=C(yx)\), making “symmetric NCD” inaccurate for the ordered implementation.

**Minimal fix:** Call the term an additive-baseline header contribution, state the required subadditivity condition for a lower bound, and distinguish ordered from explicitly symmetrized NCD.

### m2. [MINOR] Container sizes are confused with fixed header sizes

**Files:** `P/06b_mechanics.tex:57`, `P/99_appendix.tex:44`, `README.md:35`, `R/10_dmlr_v2_cpu_mechanics_study.tex:5,8`.

**Evidence:**

| Compressor | Observed bytes | Correct interpretation |
|---|---:|---|
| gzip, empty | 20 | 18 framing bytes plus 2 empty DEFLATE bytes |
| LZ4 frame, empty | 11 | Frame header and end marker |
| LZ4 frame, nonempty | 23 | Typical single-block framing with stored content size |
| LZ4 block, empty | 1 | Empty block token |

The 23-byte value depends on framing options and block count.

**Minimal fix:** Use “empty compressed stream size” and distinguish fixed container overhead from payload and block overhead.

### m3. [MINOR] Mechanics captions overgeneralize the observed results

**Files:** `P/06b_mechanics.tex:24,35,51,59`, `P/99_appendix.tex:45`.

**Evidence:**

- LZMA records 0.9703 matched AUROC and 0.5407 mixed AUROC, contradicting the caption's universal 1.0000 → 0.5694 claim.
- The longest prose tier is approximately 23,289 bytes, while the 42,911-byte Lean tier has only one item. Matched separation beyond 32 KiB is consequently unestablished.
- The reported prose Jaccard mean/max of 0.0118/0.1379 uses the first 60 items, as documented by `E10/run_cpu_mechanics_study.py:293–307`. Across all 186, my recomputation gives approximately **0.01243/0.14815**.

**Minimal fix:** Name the specific compressors, disclose tier sample counts and the unmatched longest tier, and label the first-60 Jaccard calculation.

### m4. [MINOR] Several selection diagnostics have incorrect values or comparators

**Files:** `P/06c_deconfounded_validation.tex:42–43,71`, `E16/results.md:44`, `README.md:38`.

| Diagnostic | Reported | Verified correction |
|---|---:|---:|
| Exp 11 gzip-6/gzip-0 Jaccard | 0.92 | **0.906426 → 0.91** |
| Exp 14 A82/B82 Spearman | 0.9999 | **0.9994167 → 0.9994** |
| Exp 13 gzip-0 median tokens | 104 | **94** |
| Exp 16 top NCD/random KS | 0.005 | **≈0.0123** |

The 0.005 KS value belongs to top versus bottom within-length NCD. The 0.9999 correlation applies to all-164 versus either half.

**Minimal fix:** Use the exact comparator-specific values from `E11/final_executor_fix_11-30-2026/diagnostics/selection_summary.json:1325,1444`, `E14/results/leakage_audit.json:495–507`, and `E13/PREREG.md:52`.

### m5. [MINOR] Legacy HumanEval rounding and uncertainty calculations need correction

**Files:** `P/05_efficient.tex:25,32–41,49–50`, `E10/run_cpu_mechanics_study.py:503–512`, `R/09_tmlr_10742_reviews_and_plan.tex:14–18`.

**Evidence:**

| Fraction | Reported | Nearest 0.01% |
|---|---:|---:|
| 20/164 | 12.19% | 12.20% |
| 15/164 | 9.14% | 9.15% |
| 10/164 | 6.09% | 6.10% |
| 889/4,920 | 18.06% | 18.07% |
| 885/4,920 | 17.98% | 17.99% |

The first full-fine-tuning difference is 39/4,920 = 0.7927 pp. Also, the simple binomial standard error at 10/164 is approximately 1.87 pp, outside the caption's claimed 2.55–3.05 pp range.

The independent-proportion error approximation ignores shared problems and the sample structure underlying Pass@k.

**Minimal fix:** Label preserved historical percentages as truncated, or recompute consistently from counts. Report task-paired uncertainty when raw predictions exist and qualify the existing calculations as approximations.

### m6. [MINOR] Sample counts and preregistration labels need qualification

**Files:** `P/06c_deconfounded_validation.tex:8,14,25–35,49,60,77`, `R/11_disjoint_humaneval_phase1.tex:8`.

**Evidence:** Experiment 11 comprises 30 fine-tuned cells plus three untuned evaluations. Experiment 13's base uses only seed 42. The random-selection document count and median shown in Table 4 are seed-specific. The 30,000 + 18,612 source counts are before removal of 11 duplicates and 1,529 contaminated documents.

Experiment 12's stricter `autoImplicit` analysis is post hoc, and Experiments 14 and 16 are retrospective audits.

**Minimal fix:** Distinguish training from evaluation counts, specify seed-specific selection summaries, show the pool filtering arithmetic, and identify each confirmatory versus retrospective analysis.

### m7. [MINOR] The adverse bounds and crossed bootstrap require precise scope

**Files:** `E16/run_snap_exp15_closure_audit.py:73–93,191–200,260–269`, `E16/results.md:49–52`.

**Evidence:** The lower and upper imputation formulas are correct as per-arm outer bounds. If the same missing judge key occurs in both arms, opposing assignments can require contradictory labels for that key. The two-level bootstrap is computed only under baseline imputation, and its reported p-values are unadjusted.

**Minimal fix:** Label these as conservative outer bounds, or enforce shared-key consistency. Identify the bootstrap as a separate sensitivity analysis. Compute the joint adverse-imputation and crossed-bootstrap analysis if claiming simultaneous robustness.

### m8. [MINOR] JSONL decoding diagnostics do not consistently identify physical lines

**Files:** `zip_fit/zipfit.py:121–133,479–491`.

**Evidence:** The malformed JSON wrapper includes the physical line in its message, but the resulting exception's `.lineno` remains relative to the one-line string. Invalid UTF-8 can fail during buffered text decoding before the physical line is identified.

**Minimal fix:** Decode binary input one physical line at a time, preserve the physical line number in structured diagnostics, and add tests for invalid UTF-8 after valid records.

### m9. [MINOR] Dictionary-mode filtering and argument validation are inconsistent

**Files:** `zip_fit/zipfit.py:270–277,306–321,405–411,568–579,731–739`.

**Evidence:**

- Empty candidate lists bypass dictionary-size and target validation.
- `compute_zdict_gain(..., filter_empty=True)` filters targets but can produce nonzero scores for whitespace-only candidates.
- The alignment helper explicitly overrides `filter_empty=False`.
- Dictionary mode accepts an NCD backend setting that scoring ignores, while `precompute_gzip_sizes()` can still use that backend.

**Minimal fix:** Validate configuration before early returns, define consistent whitespace semantics for public scoring helpers, and explicitly prohibit incompatible pairwise precomputation in dictionary mode.

### m10. [MINOR] Ranking complexity, token-budget behavior, and output schema need clearer documentation

**Files:** `zip_fit/zipfit.py:337–339,460,590–604,638–646,779–784`.

**Evidence:** Dictionary scoring is linear for bounded candidate lengths, but full sorting is \(O(N\log N)\). The budget implementation skips an oversized initial item and stops at the first oversized subsequent item. The `include_scores` property documents `source_id`, whereas the writer emits `id`.

**Minimal fix:** Separate scoring and ranking complexity, document the exact budget policy, and align the documented output key with the tested `id` schema.

### m11. [MINOR] The tests do not exercise the claimed multiprocessing and atomic-write failure paths

**Files:** `tests/test_zipfit.py:224–234,283–308`, `zip_fit/zipfit.py:320,575,660,773–792`.

**Evidence:** The closure test uses too few inputs to enter a multiprocessing pool. The code's serial thresholds are 64 precomputation items, 128 pairs, and 256 dictionary candidates.

The existing output-preservation test fails during input loading, before creating or writing a temporary output.

I independently confirmed worker pickle round-trips and exercised failure cleanup through in-memory mocks. Real macOS `spawn` execution remains untested.

**Minimal fix:** Add explicit spawn-context integration tests above all three thresholds, plus injected serialization, write, and replacement failures with an existing output sentinel.

### m12. [MINOR] Installation and deterministic verification instructions overpromise reproducibility

**Files:** `pyproject.toml:13,27`, `setup.py:23–25`, `README.md:5,69–71`, `E10/openreview_checklist_v2.md:66`, `E16/README.md:13–15`, `E16/verify_numbers.py:58–105,124–158`.

**Evidence:**

- The advertised Python ≥3.6 floor conflicts with [NumPy 1.21's Python ≥3.7 requirement](https://pypi.org/project/numpy/1.21.0/).
- The public [PyPI release](https://pypi.org/project/zip-fit/) is 1.0.9, not 1.1.0 or 1.0.0.
- The checklist installs a moving Git revision.
- Experiment 16's reproduction instructions omit Part B and its frozen inputs. The local audit also needs scientific dependencies beyond the declared development extras.
- The 50-check verifier passes selected numerical assertions without validating most manuscript claims, Experiment 12, the complete inferential results, or the technical report. Its README invariant silently skips a missing marker.

**Minimal fix:** Set a tested supported Python floor, add a commit-pinned source installation above the immutable upstream README section, document audit dependencies and Part B input requirements, and make the verifier fail on missing evidence.

### m13. [MINOR] Submission metadata, bibliography, and venue probabilities require cleanup

**Files:** `P/00_dmlr_zipfit_v2.tex:40,54–55,66`, `P/references_rylan.bib:76–80`, `P/iclr2025_conference.bib:384–391`, `E10/openreview_checklist_v2.md:12–13,67–69`, `README.md:17–22,172`, `E16/HONEST_VENUE_AND_AWARD_ASSESSMENT_12-28-2026.md:29–33`.

**Evidence:**

- The rendered manuscript exposes an `XXXX` OpenReview identifier and a `TBD` editor.
- The checklist contains a machine-local PDF link and outstanding funding, competing-interest, and conflict fields.
- The manuscript author order differs from the [existing arXiv record](https://arxiv.org/abs/2410.18194) and the preserved README citation.
- The bibliography should identify the intended revisions of [Standardizing the Measurement of Text Diversity](https://arxiv.org/abs/2403.00553) and [Beyond Scale](https://arxiv.org/abs/2306.13840), whose later author lists differ.
- Award probability below 0.05%, ICML acceptance of 10%–18%, journal probabilities of 55%–78%, guaranteed deposit readiness, and a sub-two-minute rejudge have no calibrated supporting measurements.

**Minimal fix:** Suppress publication placeholders in preprints, use portable artifact references, preserve coauthor credit while confirming agreed ordering, pin or update bibliography versions, and identify venue forecasts as subjective judgments. Remove unjustified precision and unconditional upload-readiness claims.

## Verified Checks

### Package v1.1.0

- [x] Version `1.1.0` agrees across `pyproject.toml`, `setup.py`, and `zip_fit/__init__.py`.
- [x] All eight documented read-only configuration properties reject public reassignment.
- [x] `_cache_config` includes the relevant compressor, compression level, and scoring mode for the single-string compression cache.
- [x] `cache_size` resizing and disabling correctly prune or clear cached entries.
- [x] Missing-file, malformed middle-record, non-object JSON, missing-text, and non-string-text handling work as intended, subject to m8.
- [x] Same-directory temporary-file replacement protects existing output under the inspected and mocked failure paths.
- [x] Default selection removes empty and whitespace-only records.
- [x] `lz4_block` uses headerless block compression.
- [x] Dictionary construction preserves the trailing 32,768 UTF-8 bytes, validates the size bound, defaults to level 1, and rejects store level 0.
- [x] The serial pairwise ranker uses `np.float64` running sums and avoids retaining all pair scores.
- [x] Worker functions are module-level and pickle successfully with their actual primitive argument structures.

### Mathematics and experimental results

- [x] The proposition's exact algebraic decomposition and conditional length-ratio inequalities are correct. It is **Proposition 1 in Section 2.3** in this manuscript.
- [x] Independently reproduced exact package/reference parity for all four scoring configurations on the actual matched and mixed pools.
- [x] Found zero monotonicity violations across the actual 51,060 mixed-pool pairs per inspected compressor.
- [x] Reproduced the reported mechanics AUROCs, including 0.5694, 0.9982, and 1.0000, and the 68.9× and 4.7× scaling ratios.
- [x] Confirmed the Experiment 11 HumanEval scores, paired differences, and the independently recomputed bootstrap results for all 33 cells.
- [x] Confirmed Experiment 12's default outcome summaries and strict-control findings, including 1/5 → 0/5 negative-control compilations, +2.96 pp compilation improvement, and +0.72 pp faithfulness improvement.
- [x] Confirmed the Experiment 15 per-arm means, `faithful@16` values, main signed differences, and available win/loss/tie counts.
- [x] Independently checked Experiment 16's adverse-imputation arithmetic across all 13 stored contrasts and the five-primary-comparison Holm calculations.

The two strongest adverse-imputation results are numerically supported.

| Contrast | Adverse gain | 95% CI, pp | Holm-adjusted p |
|---|---:|---:|---:|
| Zstd dictionary − length-matched random | +1.47 pp | [+0.50, +2.56] | **0.0040** |
| Stratified Zstd dictionary − random | +1.40 pp | [+0.39, +2.64] | **0.0096** |

- [x] The Holm running-maximum calculation is mathematically correct for a complete family.
- [x] The crossed seed-by-problem bootstrap correctly resamples both dimensions while preserving arm pairing, provided identical seed and problem identities are supplied.
- [x] The distinction between cross-length domain separation and strict length invariance is appropriately recognized in the mechanics discussion.

### Manuscript, checklist, report, and repository

- [x] The manuscript PDF contains 31 pages.
- [x] Checked 73 internal references against 43 labels without finding unresolved or duplicate labels.
- [x] All 47 distinct cited bibliography keys resolve.
- [x] Named authors, acknowledgments, and repository links are compatible with [DMLR's single-blind review model](https://data.mlr.press/). A separate anonymized wrapper remains necessary for TMLR.
- [x] The single-active-archival-venue recommendation is correct.
- [x] All twelve README ranks cover the numbered experiments and legacy directories, with placement recommendations and rationales.
- [x] Technical-report entries 09–16 are present and chronologically organized.
- [x] `AGENTS.md` and `CLAUDE.md` are byte-identical.
- [x] The preserved upstream README section matches the locally available upstream reference.

**Verification boundary:** An exhaustive raw-data certification of every historical and manuscript number is impossible from this commit alone. Missing evidence includes the underlying 7B per-problem outcome matrices, original judge caches, complete timing provenance, and several legacy cross-entropy and training-run measurements. I did not treat agreement between two narrative documents as independent verification. The strict read-only constraint also excluded full pytest execution, wheel rebuilding, PDF rebuilding, and genuine multiprocessing integration runs.

**Final assessment:** The strongest defensible contribution is the combination of a reproducible compression-mechanics analysis, a negative HumanEval length-control result, and two promising positive Zstandard comparisons on Lean 4. The current manuscript overstates what those results establish. Correcting C1 and C2 is the highest priority before submission.