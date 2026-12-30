# Experiment 17: Versioned-Cache `Qwen3.6-27B` Unparsed Re-Judge, Cross-Domain Target-Dictionary & `zip_fit` v1.1.0 HumanEval (`82/82`) Stress-Test, and Lean 4 Subpool Audit

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/README.md>
**As of:** 12-29-2026

**Project Goal Alignment:** Directly tests `ZIP-FIT`'s core claim—when embedding-free CPU target-dictionary compression and headerless Normalized Compression Distance (`NCD`) capture genuine beyond-length downstream fine-tuning signal versus acting as length/subpool filters—by (A) empirically resolving all `434` truncated/unparsed `Qwen3.6-27B` Lean 4 ProofNet# judge verdicts (`max_new_tokens=2048` + `120`-item cross-engine parity control) in a separate versioned cache, (B) evaluating `zstd_dict_gain`, `zstd_dict_lmr`, `zstd_dict_lenstrat`, and `zip_fit` v1.1.0's shipped `zlib_zdict_32k` (`scoring_mode="zdict"`) and `lz4_block_ncd` (`compression_algorithm="lz4_block"`) on the frozen 13-gram-decontaminated disjoint `82/82` HumanEval benchmark (`Qwen/Qwen2.5-1.5B` Low-Rank Adaptation [`LoRA`] × 3 seeds = `24` same-hardware cells), and (C) decomposing exact `zstd_dict_lmr` Kolmogorov–Smirnov (`KS`) balance and within-subpool variance on the `114,656`-document Lean 4 pool.

## Contents
- [`PREREG.md`](PREREG.md) — Pre-registered hypotheses (`H17A-1..3`, `H17B-1..5`), control gates (`G17A-parity`, `G17A-controls`), exact prompts, decoding parameters, and 5-contrast Holm–Bonferroni families frozen on `origin/main` before data collection.
- [`ICML2027_AND_JOURNAL_PREREGISTRATION_FORM_ANSWERS.md`](ICML2027_AND_JOURNAL_PREREGISTRATION_FORM_ANSWERS.md) — Anonymous Open Science Framework (`OSF`) / `AsPredicted` pre-registration packet and accurate ICML 2027 / journal statistical-testing disclosure (Scientific Rigor 12).
- [`TRAINING_SANITY_CHECKS.md`](TRAINING_SANITY_CHECKS.md) — Pre-sweep verification checks (`ml-training-recipe` Rule 98).
- [`CKPT_exp17.md`](CKPT_exp17.md) — Live checkpoint, GPU allocation log, and recovery commands (`worker-recovery` Rule 44).
- [`results.md`](results.md) — Live results ledger (`expt-results` Rules 37 & 92).
