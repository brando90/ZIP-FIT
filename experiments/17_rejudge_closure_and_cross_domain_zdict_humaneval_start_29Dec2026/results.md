# Experiment 17 Results: Subpool Covariate & Short-Subpool Saturation Audit, Intra-Selection Diversity & 185-Target Coverage Audit (`Reviewer 6hRP` W2), TMLR `#10742` Anonymized Package, and Queued GPU Re-Judge / HumanEval Dictionary Stress-Test

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results.md>
**Companion Google Doc:** <https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit>

Date: 12-29-2026
**Status:** RUNNING — Synchronous CPU Parts `C1` & `C2`, `MANIFEST.in` sdist/wheel `30/30` clean-venv verification, `DMLR` v2 / `arXiv` v3 / double-blind `TMLR #10742` PDFs, and `agy` Light QA `COMPLETE`; GPU Parts `A` & `B` `QUEUED` in polite `0`-GPU SNAP `tmux` watchers (`44/44` open SNAP GPUs actively occupied at launch; pre-registered in [`PREREG.md`](PREREG.md) at [`e631239`](https://github.com/brando90/ZIP-FIT/commit/e63123907d27112433baaa2b6cfed309c7218f6b))
**Last updated:** 12-29-2026 20:10 CST

| Phase | Status | Scope & Verified Artifact |
|---|---|---|
| Phase 0: Pre-registration & sanity checks (`PREREG.md`, `ICML2027_...md`, `TRAINING_SANITY_CHECKS.md`) | `DONE` | Frozen on `brando90/ZIP-FIT:main` (`e631239`) before any execution (`outputs_exist_at_freeze = false`, `$0.00` spend) |
| Part C1: Lean 4 (`114,656`-doc) exact `20`-bin `zstd_dict_lmr` Kolmogorov–Smirnov (`KS`) & subpool variance decomposition + Python (`47,072`-doc) short-subpool saturation audit | `DONE` | `select17_and_partC.py` -> [`results/partC_lean4_and_python_selection_audit.json`](results/partC_lean4_and_python_selection_audit.json) (`87 s` CPU, `0` GPUs on `skampere3`) |
| Part C2: Intra-selection lexical `Distinct-1/3/5`, shuffled whole-selection redundancy, `5`-gram near-duplicate concentration, & exact `185`/`82`-target coverage entropy (`TMLR #10742` Reviewer `6hRP` W2) | `DONE` | `run_partC2_diversity_and_coverage_audit.py` -> [`results/partC2_diversity_and_redundancy_audit.json`](results/partC2_diversity_and_redundancy_audit.json) (`241.25 s` CPU, `0` GPUs on `skampere3`) |
| Phase D: `MANIFEST.in` sdist/wheel `30/30` clean-venv verification + `00_dmlr_zipfit_v2.pdf`, `00_arxiv_zipfit_v3.pdf`, zero-leak `00_tmlr_zipfit_v2_anon.pdf`, `[TBD]`-free TMLR response, `mega_tech_report.pdf`, Ranked `README.md`, Companion Google Doc & Light QA | `DONE` | [`MANIFEST.in`](../../MANIFEST.in) (`30/30` clean-venv `pytest`), [`00_tmlr_zipfit_v2_anon.pdf`](../../paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf) (`0` leaks), [`tmlr_10742_major_revision_response_v2.md`](tmlr_10742_major_revision_response_v2.md) |
| Part A: Versioned-cache `Qwen3.6-27B` bf16 re-judge (`434` unparsed + `120` stratified parity controls at `max_tokens=2048`) | `QUEUED (0-GPU watcher)` | `skampere3` `tmux` `zipfit17_partA_sk3_watch` (`watch_and_run_partA_sk3.sh`, `554/554` prompts ready; waits for 1 verified empty B200 across two checks `45 s` apart, runs in `~2.5 min`, emails `[RUN DONE]`) |
| Part B: `24`-cell (`8` arms × `3` seeds) `Qwen2.5-1.5B` Low-Rank Adaptation (`LoRA`) disjoint `82/82` HumanEval-B dictionary & `zip_fit` v1.1.0 stress-test | `QUEUED (0-GPU watcher)` | `mercury2` `tmux` `zipfit17_partB` (`watch_and_run_partB_m2.sh`, `11/11` selections & `4/4` split SHA-256s verified; waits for empty RTX A4000 GPUs `1..9`, cleans `2.9 GB` `hf_models`, emails `[RUN DONE]`) |

---

## Bottom Line

Across two completed deterministic central processing unit (`CPU`) audits on Stanford SNAP `skampere3` (`0` graphics processing units [`GPUs`], `$0.00` spend), Experiment 17 closes three open Reviewer-2 methodological questions across Sections 7.1, 7.2, and 8 of the manuscript while bringing `TMLR #10742` (`00_tmlr_zipfit_v2_anon.pdf` + `[TBD]`-free point-by-point response) and `zip-fit` v1.1.0's source distribution (`MANIFEST.in`, `30/30` clean-venv tests) to 100% submission readiness:

1. **Refutation of Subpool Confounding & `KS` Mismatch on `114,656`-Doc Lean 4 (`Part C1`):** Matching a dedicated 20-bin random control (`zstd_dict_lmr`, `seeds 42, 43, 44`) directly to `zstd_dict_gain` reduces `KS` distance **`9.2x`** (`0.0736 -> 0.0078–0.0081`, median `100.0` vs. `100.0` tokens), overlaps Experiment 15's `length_matched_random_seed42` at **`Jaccard = 0.8236`** (`Lean-Workbook` share `19.91%` vs. `19.58%`, compared to `22.13%` for `zstd_dict_gain`), and overlaps `zstd_dict_gain` at only **`Jaccard = 0.2738–0.2778`** (`>72%` non-random selection freedom). Across all `114,656` documents (`101,323` `Herald` + `13,333` `Lean-Workbook`), binary subpool identity explains only **`R² = 2.28%`** (`0.0228`) of `zstd_dict_gain` variance (`6.51%` `zipfit_gzip_l6`, `6.78%` `lz4_block_ncd`, `8.33%` `zlib_zdict_32k`, `1.70%` `bge-base-en-v1.5`), adding **$\Delta R^2 = +0.00008$** (`0.52482 -> 0.52490`) beyond polynomial token length.
2. **Short-Subpool Saturation Law on Bimodal `47,072`-Doc Python (`Part C1`):** Because the entire 13-gram-decontaminated `python_code_instructions_18k_alpaca` subpool holds only **`17,361` documents (`2,466,947` tokens, median `106` tokens)** vs. `29,711` `codeparrot-clean-valid` files (`22,188,994` tokens, median `849` tokens), *every* unstratified `2,000,000`-token short-document-preferring selector nearly exhausts `Alpaca`: `zipfit_gzip_l6` selects **`91.14%`** (`15,823/17,361`), `zstd_dict_gain` (`0.910 s` 1-CPU, `26,185 B` dictionary) selects **`83.88%`** (`14,563/17,361`, `Jaccard = 0.8520` with `gzip-6` and `0.7008` with `zstd_dict_lmr` [`KS = 0.0066`]), `zlib_zdict_32k` (`18.25 s` multi-CPU [`Pool(os.cpu_count())`], `Spearman = +0.0022` with length inside `codeparrot`) selects **`80.27%`** (`Jaccard = 0.8058` with `zstd_dict_gain`), and `lz4_block_ncd` (`2.93 s` 32-CPU) selects **`70.84%`**. Only `100`-bin pool-length-stratified **`zstd_dict_lenstrat`** (`KS = 0.0098` vs. `random_seed42`, median `475` vs. `471.5` tokens) avoids saturation, consuming **`9.91%`** (`1,720/17,361`) of `Alpaca` and overlapping `random` at **`Jaccard = 0.0414`**.
3. **Intra-Selection Diversity, Near-Duplicate Redundancy, & Exact Per-Target Coverage Audit (`Part C2`, Closing `TMLR #10742` Reviewer `6hRP` W2):** Evaluating whether independent top-$K$ scoring causes near-duplicate clustering or mode-collapse onto a few targets across all frozen `2M`-token Lean 4 (`185` ProofNet#-valid targets) and Python (`82` HumanEval-A targets) selections shows the opposite for Zstandard (`zstd`) target dictionaries:
   - On Lean 4, `zstd_dict_gain` (`7.00%` `faithful@1`, `#1`) retains **`95.7%`** of `zstd_dict_lmr`'s shuffled `200k`-lexical-token `Distinct-5` (`0.5391` vs. `0.5631`, compared to `0.4233` for `110M`-parameter `embedding_knn` and `0.3341–0.3599` for `ncd_ols_resid`/`ncd_top_lenstrat`), exhibits **`2.5x` lower near-duplicate `5`-gram concentration than `embedding_knn`** (`2.08%` vs. `5.25%` of `1,200` sampled docs with nearest-neighbor Jaccard $\ge 0.50$), and leads all `14` arms in mean (`0.1685`) and worst-decile P10 (`0.1157`) lexical `3`-gram target coverage across all `185` targets.
   - `zstd_dict_lenstrat` (`5.81%` `faithful@1`) achieves the **`#1` highest nearest-target assignment Shannon entropy of all `14` selectors (`84.30` effective targets $\exp(H)$ out of `185`, normalized entropy `0.8495`, `4.99%` max single-target share, vs. `71.28` `random`, `53.30` `embedding_knn`, and `25.70` [`24.93%` max share!] for mode-collapsed `ncd_ols_resid`)**—explaining *why* naive OLS residualization (`ncd_ols_resid`, `4.42%` `faithful@1`) underperformed!

---

## Table 1: Lean 4 (`114,656` Docs, `185` Targets, `2M`-Token Budget) Subpool Variance & Intra-Selection Diversity / Coverage (`Parts C1 & C2`)

| Selector | Subpool $R^2$ (`LW` vs. `Herald`) | Shuffled `Distinct-3` / `Distinct-5` (`200k` tok × 5) | Shuffled `zstd-3` / `gzip-6` Corpus Ratio | Near-Dup Frac (`5`-gram Jac $\ge 0.50$ / $\ge 0.80$) | Mean Target Top-1 `Jac_3` (Worst-Decile P10) | Effective Covered Targets $\exp(H)$ (Norm. Entropy, Max Target Share) |
|---|---:|---:|---:|---:|---:|---:|
| **`zstd_dict_gain`** (`7.00%` `f@1`, `#1`) | `0.0228` ($\Delta R^2 = +0.00008$) | `0.2431` / `0.5391` | `0.2421` / `0.2694` | **`2.08%`** / `1.33%` | **`0.1685`** (**`0.1157`**) | `54.12 / 185` (`0.7646`, `12.89%`) |
| **`zstd_dict_lenstrat`** (`5.81%` `f@1`) | `0.0228` (100-bin strat) | `0.2359` / `0.5351` | `0.2373` / `0.2689` | **`2.17%`** / `1.17%` | `0.1647` (`0.1113`) | **`84.30 / 185`** (**`0.8495`**, **`4.99%`**) |
| `zstd_dict_lmr_seed42` (`KS = 0.0081`) | length-matched control | `0.2641` / `0.5631` | `0.2602` / `0.2834` | `1.33%` / `0.50%` | `0.1612` (`0.1083`) | `42.66 / 185` (`0.7190`, `19.23%`) |
| `length_matched_random_seed42` (`5.15%` `f@1`) | length-matched control | `0.2635` / `0.5614` | `0.2604` / `0.2835` | `1.33%` / `1.17%` | `0.1609` (`0.1097`) | `44.86 / 185` (`0.7286`, `18.07%`) |
| `zipfit_gzip_l6` (`6.44%` `f@1`) | `0.0651` ($\Delta R^2 = +0.0108$) | `0.2004` / `0.4763` | `0.2377` / `0.2585` | `2.50%` / `1.75%` | `0.1658` (`0.1146`) | `47.98 / 185` (`0.7415`, `7.36%`) |
| `zlib_zdict_32k` (`zip_fit` v1.1.0, `1.10 s` multi-CPU / `5.77 s` 1-CPU) | `0.0833` ($\Delta R^2 = +0.0160$) | `0.2102` / `0.4924` | `0.2391` / `0.2642` | `2.75%` / `1.17%` | `0.1650` (`0.1117`) | `42.88 / 185` (`0.7199`, `12.81%`) |
| `lz4_block_ncd` (`zip_fit` v1.1.0, `1.10 s` 32-CPU) | `0.0678` ($\Delta R^2 = +0.0120$) | `0.1973` / `0.4662` | `0.2355` / `0.2572` | `3.50%` / `1.83%` | `0.1661` (`0.1146`) | `46.27 / 185` (`0.7345`, `9.14%`) |
| `embedding_knn` (`bge-base-en-v1.5`, `5.63%` `f@1`) | `0.0170` ($\Delta R^2 = +0.0148$) | `0.1697` / `0.4233` | `0.2402` / `0.2690` | `5.25%` / `2.00%` | `0.1541` (`0.1028`) | `53.30 / 185` (`0.7616`, `14.49%`) |
| `embedding_knn_lenmatched` | `0.0170` (len-matched) | `0.1762` / `0.4359` | `0.2413` / `0.2714` | `5.42%` / `3.67%` | `0.1569` (`0.1029`) | `56.43 / 185` (`0.7726`, `12.99%`) |
| `gzip_level0_control` (`5.23%` `f@1`) | pure length control | `0.2163` / `0.4987` | `0.2396` / `0.2664` | `3.08%` / `1.83%` | `0.1625` (`0.1065`) | `37.71 / 185` (`0.6954`, `14.81%`) |
| `ncd_top_lenstrat` (`5.13%` `f@1`) | `0.0651` (100-bin top) | `0.1346` / `0.3599` | `0.2302` / `0.2404` | `4.42%` / `2.83%` | `0.1536` (`0.1051`) | `38.61 / 185` (`0.6998`, `14.35%`) |
| `ncd_ols_resid` (`4.42%` `f@1`, mode-collapsed) | `0.0378` (OLS resid.) | `0.1222` / `0.3341` | `0.2257` / `0.2355` | `5.25%` / `3.42%` | `0.1379` (`0.0884`) | `25.70 / 185` (`0.6219`, **`24.93%`**) |
| `random_seed42` (`3.90%` `f@1`) | uniform baseline | `0.2705` / `0.5835` | `0.2777` / `0.2980` | `0.67%` / `0.33%` | `0.1442` (`0.1041`) | `71.28 / 185` (`0.8173`, `9.23%`) |
| `ncd_bottom_lenstrat` (`1.29%` `f@1`) | `0.0651` (100-bin bottom) | `0.3031` / `0.5987` | `0.2575` / `0.2990` | `2.00%` / `0.17%` | `0.1131` (`0.0828`) | `52.76 / 185` (`0.7597`, `19.76%`) |

---

## Table 2: Python (`47,072` Decontaminated Docs, `82` HumanEval-A Targets, `2M`-Token Budget) Subpool Exhaustion & Diversity (`Parts C1 & C2`)

| Selector | Selected Docs (Med. Tok) | `Alpaca` Share of Selected Docs | **`Alpaca` Pool Exhaustion (`of 17,361`)** | Jaccard vs. `zstd_dict_gain` / `gzip-6` | Shuffled `Distinct-5` (`200k` tok × 5) | Near-Dup Frac ($\ge 0.50$) | Effective Covered Targets $\exp(H)$ (`of 82`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `zipfit_gzip_l6` | `16,610` (`103.0`) | `95.26%` | **`91.14%`** (`15,823`) | `0.8520` / `1.0000` | `0.7034` | `0.50%` | `59.82 / 82` (`82/82` nearest) |
| `zstd_dict_gain` (`0.910 s` 1-CPU, `26 KB` dict) | `15,621` (`101.0`) | `93.23%` | **`83.88%`** (`14,563`) | `1.0000` / `0.8520` | `0.7035` | `0.42%` | `59.52 / 82` (`82/82` nearest) |
| `zstd_dict_lmr_seed42` (`KS = 0.0066` vs. `zstd`) | `15,534` (`102.0`) | `90.34%` | **`80.84%`** (`14,034`) | `0.7008` / `0.7620` | `0.7208` | `0.50%` | `60.96 / 82` (`82/82` nearest) |
| `zlib_zdict_32k` (`18.25 s` multi-CPU, `32 KiB` dict) | `14,830` (`98.0`) | `93.96%` | **`80.27%`** (`13,935`) | `0.8058` / `0.7873` | `0.7328` | `0.67%` | `58.90 / 82` (`82/82` nearest) |
| `lz4_block_ncd` (`2.93 s` 32-CPU) | `13,843` (`109.0`) | `88.84%` | **`70.84%`** (`12,298`) | `0.7405` / `0.7040` | `0.7201` | `1.08%` | `58.20 / 82` (`82/82` nearest) |
| `dsir_seed42` | `14,328` (`98.0`) | `93.75%` | **`77.37%`** (`13,433`) | — | `0.7096` | `0.33%` | `59.57 / 82` (`82/82` nearest) |
| **`zstd_dict_lenstrat`** (`KS = 0.0098` vs. `random`) | `3,861` (`475.0`) | `44.55%` | **`9.91%`** (`1,720`) | `0.1205` / `0.0924` | `0.6905` | `0.83%` | `55.74 / 82` (`82/82` nearest) |
| `random_seed42` | `3,828` (`471.5`) | `37.15%` | **`8.19%`** (`1,422`) | `0.0700` / `0.0707` | `0.7332` | `1.58%` | `56.60 / 82` (`82/82` nearest) |
| `bm25` | `2,749` (`914.0`) | `29.21%` | **`4.63%`** (`803`) | — | `0.7721` | `1.25%` | `43.49 / 82` (`78/82` nearest) |

---

## Appendix: Methods, Harness, Packaging Verification, and Queued Watchers

- **Synchronous CPU Environment:** Stanford SNAP `skampere3.stanford.edu` (`CUDA_VISIBLE_DEVICES=""`, `0` GPUs, `/lfs/skampere3/0/brando9/zipfit_exp12/venv/bin/python`, Python `3.12`, `zstandard`, `lz4`, `numpy`, `scipy`; `87 s` Part C1 + `241.25 s` Part C2 = `328.25 s` total CPU wall-clock, `$0.00` spend).
- **Clean-Venv Tarball & Wheel Verification:** Added [`MANIFEST.in`](../../MANIFEST.in) so `python -m build` includes `example.py` and `example2.py` in `zip_fit-1.1.0.tar.gz`; verified **`30/30` `pytest` tests passing (`0.56 s`)** inside an unpacked `zip_fit-1.1.0.tar.gz` directory against the installed `zip_fit-1.1.0-py3-none-any.whl` wheel (with `zstandard` and `brotli` installed), then immediately deleted `/tmp/zipfit_wave2_venv` to preserve local disk headroom.
- **Polite Zero-Footprint GPU Watchers (`44/44` open SNAP GPUs busy at launch; `[RUN START] zipfit-exp17-async` sent To `brando.science@gmail.com` ONLY):**
  - `skampere3` `tmux` `zipfit17_partA_sk3_watch`: runs `watch_and_run_partA_sk3.sh` (`Qwen/Qwen3.6-27B` snapshot `6a9e13bd6fc8f0983b9b99948120bc37f49c13e9`, `vLLM` bf16 greedy `temperature=0.0`, `enable_thinking=False`, `max_tokens=2048` on `554` items = `434` unparsed + `120` stratified parity controls) as soon as `1` B200 GPU passes two empty checks `45 s` apart, writes `partA_rejudge_closure.json`, releases the GPU, and emails `[RUN DONE]`.
  - `mercury2` `tmux` `zipfit17_partB`: runs `watch_and_run_partB_m2.sh` (`Qwen/Qwen2.5-1.5B` snapshot `8faed761d45a263340a0528343f099c05c9a4323`, `24` LoRA cells = `8` arms × `3` seeds `[42, 43, 44]`, `1,998,848` trained tokens/run, `n = 82` HumanEval-B × `n = 20` samples @ `T = 0.8`) across empty RTX A4000 GPUs `1..9` (2-pass `45 s` check, `GPU 0` excluded), writes `partB_humaneval_dictionary_stress_test.json`, cleans `2.9 GB` `hf_models`, and emails `[RUN DONE]`.

**TLDR-end:** [ZIP-FIT: Exp 17 subpool/saturation & diversity/coverage audits + TMLR v2 closure] Completed SNAP CPU Parts C1 & C2 (`R² = 2.28%` Lean 4 subpool variance, `80.3%–91.1%` Python Alpaca saturation, `95.7%` `Distinct-5` retention, `2.5x` lower near-duplicates than `BGE-kNN`, and `#1` `84.30/185` target-coverage entropy), verified `30/30` clean-venv `sdist`+`wheel` tests and zero-leak `00_tmlr_zipfit_v2_anon.pdf`, and queued polite `0`-GPU SNAP `tmux` watchers for Parts A & B (`$0.00` spend).
