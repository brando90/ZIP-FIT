# Statistical testing disclosure for ZIP-FIT (12-30-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/ICML2027_AND_JOURNAL_PREREGISTRATION_FORM_ANSWERS.md>

**As of 12-30-2026.** The International Conference on Machine Learning (ICML) 2027 [statistical testing question](https://blog.icml.cc/2026/12/28/introducing-protections-against-p-hacking-and-llm-based-p-hacking/) applies even though the recommended venue is Transactions on Machine Learning Research.

**Does the submission report statistical analyses or hypothesis tests on newly collected data? Yes.** We tested newly generated model outputs with executable Python tests and the Lean 4 compiler, and used model-generated judgments of formalization faithfulness. No new human ratings enter these comparisons.

**Preregistration and deviations.** We recorded Experiment 17's prompts, models, sampling, gates and five primary contrasts per part in [the repository plan](PREREG.md) at [e631239](https://github.com/brando90/ZIP-FIT/commit/e631239) before these runs. No anonymous external registration link has been verified. Do not represent this repository timestamp as an independent public registry deposit.

For HumanEval we reused an existing 82/82 split, with results from prior experiments already known. Of the 24 cells, 21 were fine-tuned and three were untuned baselines. All five registered comparisons are reported, including four significant losses. Each cell ran the first canonical solution as an executor check. We did not independently verify all 82 canonical solutions per cell. The diversity analysis in Part C2 is exploratory. The original Experiment 13 judge-control failure stands. The two Experiment 15 Amendment A1 contrasts do not establish its original conjunctive hypothesis. The 120-item cross-engine agreement check passed (119 matches, Cohen’s κ = 0.98291). The time-limited rerun covered 32/434 previously unparsed items in order of prompt length. We report these progress counts only. We did not run the resolved-cache tests.

## Original planning questionnaire (historical, 12-29-2026)

The following records the intended design at freeze time. See [results](results.md) for what ran. The original plan is unchanged. Two historical shortcuts need clarification. The 434 unresolved items comprised 425 candidates, seven corrupt controls and two gold controls. The 24 Python cells included three untuned baselines.

1. **Data collection — Have any data been collected for this study already?**
   - *No outputs exist yet for Experiment 17 (`outputs_exist_at_freeze = false` at commit freeze on `12-29-2026`).* Experiment 17 Part A re-judges `434` previously unparsed compiled Lean 4 theorem candidates (plus `120` stratified already-parsed cross-engine parity controls) from frozen read-only caches of Experiments 13 and 15; Experiment 17 Part B trains and evaluates `24` new `Qwen/Qwen2.5-1.5B` Low-Rank Adaptation (`LoRA`) cells (`8` arms × `3` seeds `[42, 43, 44]`) on the frozen 13-gram-decontaminated `47,072`-document Python pool and disjoint `82/82` HumanEval split from Experiment 11.

2. **Hypothesis — What's the main question being asked or hypothesis being tested?**
   - **Part A (`H17A-1` & `H17A-2`):** Raising `Qwen/Qwen3.6-27B` deterministic greedy decoding (`temperature=0.0`, `enable_thinking=False`) from `512` to `2,048` maximum new tokens in a versioned cache resolves `>= 80%` (`>= 348/434`) of previously unparsed Lean 4 ProofNet# judge items with `output_tokens > 512` (lowering unparsed rates below `2.0%` while passing `>= 95%` / $\kappa \ge 0.90$ parity on `120` stratified already-parsed controls), and preserves both Amendment-A1 primary Zstandard (`zstd`) target-dictionary wins (`zstd_dict_gain - length_matched_random` and `zstd_dict_lenstrat - random`) at `Holm_5 p < 0.05`, `>= +1.5` percentage points (`pp`), `>= +25%` relative gain, and `3/3` positive seeds.
   - **Part B (`H17B-1`..`H17B-5`):** On the frozen disjoint `82/82` HumanEval split (`Qwen/Qwen2.5-1.5B` LoRA, `1,998,848` trained tokens/run, `3` seeds), do $O(N)$ target-dictionary selectors (`zstd_dict_gain`, `zstd_dict_lenstrat`, and `zip-fit` v1.1.0's stdlib `32 KiB` raw-DEFLATE `zlib_zdict_32k`) or headerless `lz4_block_ncd` improve held-out HumanEval-B `Pass@1` over exact length-matched random (`zstd_dict_lmr`), uniform `random`, and pairwise `zipfit_gzip_l6`?

3. **Dependent variable — Describe the key dependent variable(s) specifying how they will be measured.**
   - **Part A:** `faithful@1` on `n = 186` held-out ProofNet#-test problems (`3` seeds × `16` samples at `T=0.8`), defined as compiling in Lean 4 v4.18 + Mathlib with `set_option autoImplicit false` AND receiving `VERDICT: FAITHFUL` from blinded `Qwen/Qwen3.6-27B` under the exact prompt template of Experiment 13 (`compile@1` reported alongside as a judge-free secondary metric).
   - **Part B:** Unbiased execution `Pass@1` (`n = 20` samples at `T=0.8, top_p=0.95, max_new_tokens=384`, `10 s` subprocess timeout) on `n = 82` held-out HumanEval-B problems averaged across `3` seeds (`42, 43, 44`); `Pass@10`, greedy `Pass@1`, and canonical-solution Cross-Entropy (`CE`) are secondary metrics.

4. **Conditions — How many and which conditions will participants/items be assigned to?**
   - **Part A:** All `11` frozen 7B Lean 4 arms (`10` fine-tuned selectors × `3` seeds `[42, 43, 44]` + untuned `base` seed `42` = `31` cells) evaluated across the same `186` ProofNet#-test problems.
   - **Part B:** `8` Python arms × `3` seeds (`42, 43, 44`) = `24` cells on identical NVIDIA RTX A4000 GPUs (`bs=4, ga=4`, `SEQ=1024`, `122` steps = `1,998,848` tokens, `LoRA r=64, alpha=128, lr=2e-4`): `zstd_dict_gain`, `zstd_dict_lmr`, `zstd_dict_lenstrat`, `zlib_zdict_32k`, `lz4_block_ncd`, `zipfit_gzip_l6`, `random`, and untuned `base`.

5. **Analyses — Specify exactly which analyses you will conduct to examine the main question/hypothesis.**
   - `50,000`-resample paired bootstrap over held-out test problems (`n = 186` ProofNet#-test in Part A; `n = 82` HumanEval-B in Part B) on seed-averaged problem scores, two-sided Phipson–Smyth finite-sample $p$-values $p = \min(1, 2(k+1)/(B+1))$ (`RNG seed = 20261229`), and **Holm–Bonferroni step-down adjustment** across each part's prespecified 5-contrast primary family:
     - *Part A primary 5-contrast family:* `{embedding_knn - zipfit_gzip_l6, embedding_knn - random, zstd_dict_lenstrat - random, zstd_dict_gain - length_matched_random, zstd_dict_gain - zstd_dict_lenstrat}`.
     - *Part B primary 5-contrast family:* `{zstd_dict_gain - zstd_dict_lmr, zstd_dict_lenstrat - random, zstd_dict_gain - zipfit_gzip_l6, zlib_zdict_32k - zipfit_gzip_l6, lz4_block_ncd - zipfit_gzip_l6}`.

6. **Outliers and exclusions — Describe exactly how outliers will be defined and handled, and your precise rule(s) for excluding observations.**
   - Zero test problems are excluded (`186/186` in Part A; `82/82` in Part B). In Part A, any residual unparsed judge items (`< 2.0%` required by `G17A-controls`) default to `False` in the primary point estimate and are accompanied by shared-key-consistent and outer adversarial imputation bounds. In Part B, timed-out or crashing candidate programs count as failed unit tests (`False`), after asserting `100%` canonical-solution pass on the positive control.

7. **Sample size — How many observations will be collected or what determines sample size?**
   - Fixed by the frozen held-out benchmark splits (`n = 186` ProofNet#-test problems × `3` seeds × `16` samples in Part A; `n = 82` disjoint HumanEval-B problems × `3` seeds × `20` samples across `8` arms = `24` cells in Part B) and `434` unparsed + `120` parity-control unique judge items in Part A (`554` deterministic `Qwen3.6-27B` calls).

8. **Other — Anything else you would like to pre-register (e.g., secondary analyses, exploratory analyses)?**
   - Two-level `(seed x problem)` cluster bootstrap CIs, Two One-Sided Tests (`TOST`) `90% CI` equivalence checks (`±1.5 pp` in Part A, `±2.0 pp` in Part B), cross-cluster `mercury2` vs. `Sherlock` parity diagnostics on `zipfit_gzip_l6`/`random`/`base`, and deterministic CPU subpool (`Lean-Workbook` vs. `Herald_statements`; `Alpaca` vs. `CodeParrot`) covariate decompositions (Part C) are explicitly designated exploratory/diagnostic.
