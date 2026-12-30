# Pre-Registration Draft (OSF / AsPredicted) & Venue Form Answers — `ZIP-FIT` (`12-29-2026`)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/ICML2027_AND_JOURNAL_PREREGISTRATION_FORM_ANSWERS.md>
**As of:** 12-29-2026 (aligned with International Conference on Machine Learning [`ICML`] 2027 p-hacking protection policy, `12-28-2026`, Scientific Rigor 12)

**TLDR:** Accurate venue form answers regarding statistical hypothesis testing on newly collected Large Language Model (`LLM`)-generated fine-tuning / judge evaluations across `ZIP-FIT` (`Experiments 11, 12, 13, 15, and 17`), together with a ready-to-paste anonymous Open Science Framework (`OSF`) / `AsPredicted` pre-registration packet matching the pre-run committed `PREREG.md` files. *(Note: `ZIP-FIT`'s recommended submission targets remain `arXiv` v3 + Stanford Digital Repository [`SDR`] and ONE archival journal — Journal of Data-centric Machine Learning Research [`DMLR`] v2 OR Transactions on Machine Learning Research [`TMLR`] Major Revision `#10742` — rather than `ICML` 2027 main track; this packet ensures full compliance regardless of venue.)*

---

## 1. Accurate Answer to the ICML 2027 Statistical Testing & Pre-Registration Form Question

- **Form Question 1 — *Does this submission contain statistical analyses or hypothesis tests that rely on newly collected data (human data, LLM-generated annotations or judge scores, or synthetic/simulated data)?***
  - **Accurate Answer:** **`Yes`** (specifically, paired bootstrap hypothesis tests with Holm–Bonferroni multiple-comparison adjustments over newly generated LLM fine-tuning continuations executed in Python/Lean 4 and, for Lean 4 semantic faithfulness `faithful@1`, blinded `Qwen/Qwen3.6-27B` LLM-judge annotations; zero human-subjects data were collected).
- **Form Question 2 — *Optional Anonymous Pre-Registration Link (OSF / AsPredicted) & Explanation:***
  ```text
  Prior to final GPU evaluation and LLM-judge scoring in each multi-seed deconfounding phase (Experiments 11, 12, 13, 15 + Pre-Results Amendment A1, and Experiment 17), we froze and timestamped exact data-split SHA-256 digests, model checkpoints, prompts, decoding parameters, primary metrics, paired bootstrap resampling units, and Holm-Bonferroni multiple-comparison families in version-controlled PREREG.md files (mirrored in our anonymous pre-registration packet). All protocol deviations and negative or unmet preregistered gates—including Experiment 11's negative HumanEval length-control outcome (-1.00 pp vs. length-matched random), Experiment 13's historical INVALID judge-control gate (3.56% > 2.0% unparsed outputs at max_tokens=512, resolved separately in Experiment 17's versioned max_new_tokens=2048 cache while preserving the historical verdict), and Experiment 15's unmet original conjunctive H15a wording (+0.66 pp vs. shorter length-matched random alongside the two positive Amendment-A1 Zstandard target-dictionary contrasts)—are reported verbatim without post-hoc metric switching.
  ```

---

## 2. Ready-to-Paste Anonymous `AsPredicted` / `OSF` Pre-Registration Text (8-Question Standard Format)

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
