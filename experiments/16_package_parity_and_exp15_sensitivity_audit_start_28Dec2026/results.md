# Experiment 16 Results: `zip_fit` v1.1.0 Package Parity, Memory Scaling, and Exp 13/15 Reviewer-2 Statistical Closure (12-28-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results.md>

Date: 12-28-2026
**Status:** COMPLETE (`12-28-2026 16:35 CST`)
**Last updated:** 12-28-2026 16:35 CST

| Phase | Status | Scope & Artifact |
|---|---|---|
| Part A: `zip_fit` v1.1.0 clean-venv wheel + ProofNet parity + memory audit | `DONE` | `run_local_package_audit.py` -> `results/local_package_parity_and_memory.json` (`28 passed, 1 skipped` local; `26 passed, 2 skipped` installed wheel in isolated temporary `venv`, immediately removed) |
| Part B: SNAP `skampere3` CPU Exp 13/15 missing-label, `TOST`, two-level bootstrap & `114,656`-doc stdlib `zlib zdict` audit | `DONE` | `run_snap_exp15_closure_audit.py` -> `results/exp13_15_statistical_and_zdict_closure.json` (`8.781 s` CPU, `$0.00` spend, `0` GPU contention) |

## Bottom Line

`zip_fit` v1.1.0 (`ZIPFIT`, `compute_zipfit_alignment`, `build_target_zdict`, `compute_zdict_gain`) reproduces the `experiments/10_dmlr_submission_v2_start_29Nov2026/` ProofNet mechanics benchmark to exact floating-point parity (`max |diff| = 0.0` across all `432` mixed-length and `372` matched-length items for `gzip`, `lz4`, `lz4_block`, and `scoring_mode='zdict'`), eliminates the legacy empty-string header artifact (`""` previously scored `0.8000` against `"hello"` and `0.1462` against the `185` ProofNet validation targets, outscoring `30/30 = 100%` of 15-theorem `Long_ProofNet` Lean 4 documents; now `0.0000` with `0` blank selections), cuts peak Python heap memory during `N = 2,000 x n = 185` (`370,000`-pair) ranking by **`28.19x`** (`11.750 MiB -> 0.417 MiB`), and scores all `114,656` Lean 4 ProofNet# pool documents with stdlib `32 KiB` raw-DEFLATE `zdict` in **`5.89 s` single-thread CPU**. Across the frozen `186`-problem `Qwen/Qwen2.5-7B` Lean 4 evaluations (`experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/` and `experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/`), `100.0%` (`434/434`) of unparsed `Qwen3.6-27B` judge entries arise from `max_tokens=512` chain-of-thought truncation; both primary target-dictionary Zstandard (`zstd`) compression contrasts (`zstd_dict_gain - length_matched_random = +1.85 pp [+0.86, +2.97]` and `zstd_dict_lenstrat - random = +1.92 pp [+0.94, +3.14]`) remain Holm-significant under **100% worst-case adversarial missing-label imputation** (`+1.47 pp [+0.50, +2.56]`, `Holm_5 p = 0.0040`; and `+1.40 pp [+0.39, +2.64]`, `Holm_5 p = 0.0096`) as well as **two-level `(seed x problem)` cluster bootstrap** (`p = 0.0020` and `p = 0.0010`), while Two One-Sided Tests (`TOST`) formally establish **`±1.5 pp` equivalence** on `faithful@1` between `zstd_dict_gain` (`0.98 s` CPU) and `zipfit_gzip_l6` (`40.6 s` CPU; `90% CI [-0.12, +1.28] pp`) alongside a `+1.70 pp [+0.46, +2.97]` (`p = 0.0056`) `zstd_dict_gain` gain on judge-free `compile@1`.

## Part A: `zip_fit` v1.1.0 Package Parity, Empty-String Guard, and Memory Scaling

| `zip_fit` v1.1.0 Mode (`max_workers=1`) | Max `|Diff|` vs Exp 10 Ref | Matched AUROC (`n = 372`) | Mixed AUROC (`n = 432`) | Mixed `Precision@30` | Mixed `Precision@60` (`60` Lean) | `Long_PN` Mean | `Short_Prose` Mean | Mixed Time (`ms`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `compression_algorithm='gzip'` (level `1`) | `0.0000` | `1.0000` | `0.5694` | `1.0000` | `0.5000` (`30/60`) | `+0.0693` | `+0.1890` | `854.71` |
| `compression_algorithm='lz4'` (frame, level `0`) | `0.0000` | `1.0000` | `0.5694` | `1.0000` | `0.5000` (`30/60`) | `+0.0496` | `+0.1288` | `142.54` |
| **`compression_algorithm='lz4_block'`** (headerless) | `0.0000` | `1.0000` | **`0.9982`** | `1.0000` | **`0.9833` (`59/60`)** | `+0.0335` | `-0.0009` | `149.90` |
| **`scoring_mode='zdict'`** ($O(N)$ raw DEFLATE `32 KiB`) | `0.0000` | `1.0000` | **`1.0000`** | `1.0000` | **`1.0000` (`60/60`)** | `+0.0906` | `-0.0941` | **`15.60`** |

- **Empty-string guard verification:** Under unguarded `gzip-1` NCD, an empty candidate `""` (`20 B` gzip header/footer) scores `0.8000` against `"hello"` and `0.1462` against the `185` ProofNet validation targets, beating `30/30` (`100.0%`, max `0.0936`) of 15-theorem `Long_ProofNet` documents. In `zip_fit` v1.1.0, `filter_empty=True` rejects empty/whitespace candidates before ranking (`0/30` selected from a 60-blank + 30-Lean polluted pool), and the zero-payload NCD guard assigns `0.0000` whenever `(s1 == "") != (s2 == "")` even under `filter_empty=False`.
- **$O(N)$ memory & throughput benchmark (`N = 2,000` candidates $\times$ `n = 185` targets $= 370,000$ pairs, single thread):** Replacing `defaultdict(list)` pairwise score retention (`11.750 MiB` peak Python heap) with running `float64` accumulators cuts peak heap usage to **`0.417 MiB`** (`28.19x` reduction) for `lz4_block` (`2,537.73 ms`) and **`0.476 MiB`** for `scoring_mode='zdict'` (`136.43 ms`, `18.60x` faster than `lz4_block`).
- **Stdlib `zlib zdict` on the full `114,656`-doc Lean 4 ProofNet# pool (`skampere3` CPU):** Single-thread `32,768 B` raw-DEFLATE `zdict` (`level=1`, zero optional C dependencies) scores all `114,656` pool documents against the `185` ProofNet# validation targets in **`5.89 s`** (`Spearman(score, word_len) = -0.5307`, weaker length bias than `zstd_dict_gain` `-0.7134` and `zipfit_gzip_l6` `-0.8200`).

## Part B: Paired Unparsed-Judge Sensitivity, Two-Level Bootstrap, and `TOST` Equivalence on Exp 13 + Exp 15 (`n = 186` ProofNet#-test, `3` seeds)

- **Root cause of unparsed judge verdicts:** Across `11,278` unique `Qwen3.6-27B` judge cache entries, `434` (`3.85%`) lacked a parsed `VERDICT:` token; **`434/434` (`100.0%`)** hit the full `500`-character saved tail signature from `max_tokens=512` chain-of-thought truncation (`162/434` already contained explicit negative wording such as `"not faithful"` / `"NOT equivalent"`, `102/434` positive-only cues, `170/434` mid-derivation cutoff).

| Contrast (`A - B`) | Baseline `faithful@1` (`unparsed=False`) `[95% CI]` | Worst-Case Adversarial vs `A` (`A=0, B=1`) `[95% CI]` (`Holm_5 p`) | Two-Level `(Seed x Problem)` `[95% CI]` (`p`) | `90% CI` (`±1.5 pp` / `±2.0 pp` `TOST` Equiv.) | Judge-Free `compile@1` `[95% CI]` (`p`) |
|---|---|---|---|---|---|
| **`zstd_dict_gain` - `length_matched_random`** (Primary) | **`+1.85 pp`** `[+0.86, +2.97]` (`Holm_5 0.0008`) | **`+1.47 pp`** `[+0.50, +2.56]` (**`0.0040`**) | **`[+0.68, +3.23]`** (`0.0020`) | `[+1.00, +2.79]` (Superior) | **`+4.65 pp`** `[+3.26, +6.16]` (`<0.0001`) |
| **`zstd_dict_lenstrat` - `random`** (Primary, `KS=0.012`) | **`+1.92 pp`** `[+0.94, +3.14]` (`Holm_5 <0.0001`) | **`+1.40 pp`** `[+0.39, +2.64]` (**`0.0096`**) | **`[+0.71, +3.35]`** (`0.0010`) | `[+1.08, +2.92]` (Superior) | **`+6.27 pp`** `[+4.41, +8.25]` (`<0.0001`) |
| **`embedding_knn` - `random`** (Primary, `KS=0.039`) | **`+1.74 pp`** `[+0.52, +3.11]` (`Holm_5 0.0102`) | `+1.22 pp` `[-0.01, +2.60]` (`0.1012`) | **`[+0.40, +3.28]`** (`0.0076`) | `[+0.68, +2.86]` (Superior) | **`+3.56 pp`** `[+1.78, +5.44]` (`0.0002`) |
| `zstd_dict_gain` - `zstd_dict_lenstrat` (Primary) | `+1.19 pp` `[+0.08, +2.44]` (`Holm_5 0.0716`) | `+0.37 pp` `[-0.78, +1.64]` (`0.5622`) | `[-0.13, +2.80]` (`0.0860`) | `[+0.25, +2.22]` (Non-inf.) | **`+2.24 pp`** `[+0.73, +3.92]` (`0.0040`) |
| `embedding_knn` - `zipfit_gzip_l6` (Primary) | `-0.81 pp` `[-2.08, +0.31]` (`Holm_5 0.1672`) | `-1.51 pp` `[-3.04, -0.20]` (`0.0720`) | `[-2.15, +0.37]` (`0.2020`) | `[-1.86, +0.15]` (**`±2.0 pp` Equiv.**; fails `±1.5 pp`) | **`-3.25 pp`** `[-5.31, -1.36]` (`0.0002`) |
| **`zstd_dict_gain` - `zipfit_gzip_l6`** (Exploratory `H15b`) | `+0.56 pp` `[-0.27, +1.41]` (`p = 0.1858`) | `-0.15 pp` `[-1.08, +0.75]` (`p = 0.7602`) | `[-0.36, +1.62]` (`0.2404`) | **`[-0.12, +1.28]` (`±1.5 pp` `TOST` EQUIV.)** | **`+1.70 pp`** `[+0.46, +2.97]` (`0.0056`) |
| `embedding_knn` - `zstd_dict_lenstrat` (Exploratory) | `-0.18 pp` `[-1.44, +1.11]` (`p = 0.7724`) | `-1.00 pp` `[-2.45, +0.44]` (`p = 0.1748`) | `[-1.51, +1.19]` (`0.7944`) | **`[-1.24, +0.90]` (`±1.5 pp` `TOST` EQUIV.)** | **`-2.71 pp`** `[-4.84, -0.60]` (`0.0114`) |
| `ncd_top_lenstrat` - `random` (Exp 13, `KS=0.005`) | **`+1.23 pp`** `[+0.27, +2.37]` (`p = 0.0084`) | `+0.72 pp` `[-0.27, +1.87]` (`p = 0.1656`) | **`[+0.13, +2.51]`** (`0.0288`) | `[+0.40, +2.17]` (Non-inf.) | **`+5.59 pp`** `[+3.53, +7.71]` (`<0.0001`) |
| `zipfit_gzip_l6` - `length_matched_random` (Exp 13) | **`+1.29 pp`** `[+0.34, +2.37]` (`p = 0.0070`) | `+0.91 pp` `[-0.00, +1.96]` (`p = 0.0514`) | **`[+0.19, +2.51]`** (`0.0190`) | `[+0.49, +2.16]` (Non-inf.) | **`+2.95 pp`** `[+1.58, +4.32]` (`<0.0001`) |
| `zipfit_gzip_l6` - `gzip_level0_control` (Exp 13) | **`+1.21 pp`** `[+0.45, +2.06]` (`p = 0.0012`) | `+0.69 pp` `[-0.18, +1.60]` (`p = 0.1186`) | **`[+0.37, +2.14]`** (`0.0038`) | `[+0.55, +1.92]` (Non-inf.) | **`+2.23 pp`** `[+1.19, +3.33]` (`<0.0001`) |

## Caveats & Scope Boundaries
- All 8 NVIDIA B200 GPUs on `skampere3` were at `98%–100%` utilization during this audit (`12-28-2026`), so per `compute-launch` Rule 80 we avoided GPU contention and bounded the `434` `max_tokens=512`-truncated judge outputs via exact per-problem worst-case adversarial and best-case optimistic imputation rather than launching a GPU re-judge job; re-judging those `434` items at `max_tokens=2048` on an idle 80+ GB GPU remains a `< 2`-minute zero-cost run when a `skampere3` GPU frees up.
- Two-level `(seed x problem)` cluster bootstrap (`3` seeds $\times$ `186` problems) captures training/sampling seed variance conditional on the fixed `114,656`-doc Lean 4 pool, not cross-corpus or cross-architecture variance.

**TLDR-end:** [ZIP-FIT: Exp 16 package parity & Exp 13/15 statistical sensitivity closure] Verified `0.0` floating-point parity, `28.19x` heap reduction, empty-string protection, and `5.89 s` `114,656`-doc stdlib `zlib zdict` throughput for `zip_fit` v1.1.0, and proved that Exp 15's primary `zstd` target-dictionary gains survive both 100% adversarial unparsed-judge imputation (`Holm_5 p <= 0.0096`) and two-level `(seed x problem)` bootstrap (`p <= 0.0020`) while achieving `±1.5 pp` `TOST` equivalence to `gzip-6` NCD at `41.4x` lower CPU runtime.
