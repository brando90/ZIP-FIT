# Experiment 17 results for ZIP-FIT — Python transfer and Lean 4 controls (12-30-2026)


**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results.md>
**Companion Google Doc:** <https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.sogostebeods>

**As of 12-30-2026.** The HumanEval stress test is complete. Zstandard dictionary selection lowered Pass@1 by 2.20 percentage points against its own length-matched control. The Lean 4 agreement check passed. The missing-verdict rerun stopped at 32/434. No new paid spend.

**Protocol.** [Frozen plan](PREREG.md) at [e631239](https://github.com/brando90/ZIP-FIT/commit/e63123907d27112433baaa2b6cfed309c7218f6b). The 24 Python cells and their analyses came from the original run. Wave 3 recovered and replayed the records without retraining. The diversity audit (C2) is exploratory.

| Phase | Status | Scope & Verified Artifact |
|---|---|---|
| Phase 0: Pre-registration & sanity checks (`PREREG.md`, `ICML2027_...md`, `TRAINING_SANITY_CHECKS.md`) | `DONE` | Frozen on `brando90/ZIP-FIT:main` (`e631239`) before any execution (`outputs_exist_at_freeze = false`, `$0.00` spend) |
| Part C1: Lean 4 (`114,656`-doc) exact `20`-bin `zstd_dict_lmr` Kolmogorov–Smirnov (`KS`) & subpool variance decomposition + Python (`47,072`-doc) short-subpool saturation audit | `DONE` | `select17_and_partC.py` -> [`results/partC_lean4_and_python_selection_audit.json`](results/partC_lean4_and_python_selection_audit.json) (`87 s` CPU, `0` GPUs on `skampere3`) |
| Part C2: Intra-selection lexical `Distinct-1/3/5`, shuffled whole-selection redundancy, `5`-gram near-duplicate concentration, & exact `185`/`82`-target coverage entropy (`TMLR #10742` Reviewer `6hRP` W2) | `DONE` | `run_partC2_diversity_and_coverage_audit.py` -> [`results/partC2_diversity_and_redundancy_audit.json`](results/partC2_diversity_and_redundancy_audit.json) (`241.25 s` CPU, `0` GPUs on `skampere3`) |
| Phase D: `MANIFEST.in` sdist/wheel `30/30` clean-venv verification + `00_dmlr_zipfit_v2.pdf`, `00_arxiv_zipfit_v3.pdf`, zero-leak `00_tmlr_zipfit_v2_anon.pdf`, `[TBD]`-free TMLR response, `mega_tech_report.pdf`, Ranked `README.md`, Companion Google Doc & Light QA | `DONE` | [`MANIFEST.in`](../../MANIFEST.in) (`30/30` clean-venv `pytest`), [`00_tmlr_zipfit_v2_anon.pdf`](../../paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf) (`0` leaks), [`tmlr_10742_major_revision_response_v2.md`](tmlr_10742_major_revision_response_v2.md) |
| Part A, Lean 4 re-judge | Partial, stopped | 119/120 agreement (κ = 0.98291). 32/434 missing verdicts rerun, 402 remain. No active jobs. [Resume and harvest](CKPT_exp17.md). |
| Part B, HumanEval-B | Complete | [24 cell summaries, matrices and contrasts](results/partB_humaneval_dictionary_stress_test.json) and [offline replay](verify_partB.py) |

## Part A — Registered cross-engine check

**The prespecified parity gate passed.** The [120-item parity subset](results/partA_metadata.jsonl) had 120 parsed responses. The two engines agreed on 119 (99.17%, threshold 114/120), with Cohen’s κ = 0.98291 (threshold 0.90). Of 60 original candidates, one changed from unfaithful to faithful. All 60 controls agreed. The first and last regex matches gave identical verdicts on the 120 items. These controls measure agreement with cached outputs, not correctness against expert labels.

Pearson, Spearman and Kendall correlations were all 0.98305. Both single-measure intraclass correlations were 0.98305, mean absolute error was 0.00833 and mean bias was +0.00833 (Transformers minus vLLM, with faithful coded 1). The [checkpoint](results/partA_checkpoint.json) records both parsers and hashes. Run `python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/harvest_partA.py` to verify the released metadata offline. The exporter joins each record to the frozen key and drops prompt and response text.

The runner wrote 152/554 complete records by the 20:08 Central stop on 12-30-2026. All 32 completed reruns of the 434 previously unparsed items yielded a verdict. Fifteen exceeded 512 output tokens. None reached the 2,048-token cap. There are 402 items left. The batches are ordered by prompt length. These counts do not estimate the recovery rate or decide any of the three Part A hypotheses.

The timeout and Python worker exited. At 20:08 Central, all six devices (1–6) showed 1 MiB used and no ZIP-FIT process. The temporary model copy was removed from shared memory. No inference server or watcher remains for this experiment.

The run used Transformers 5.24.1 and the 2,048-token cap. The alternate same-engine watcher never produced a verdict. The first batch size (40) exceeded device memory before writing any records. The restart used batches of 16 with the same pinned inputs, model and greedy decoding. Keep the historical caches and original failed gate unchanged. Retrieve the completed records with the following command.

```bash
scratch=$(mktemp -d)
job=brando9@mercury2.stanford.edu:/dfs/scratch0/brando9/zipfit_exp17/partA_rejudge
scp "$job/items_to_judge_554.jsonl" "$job/transformers_2048.jsonl" "$scratch/"
python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/harvest_partA.py --export "$scratch/items_to_judge_554.jsonl" "$scratch/transformers_2048.jsonl" --dest "$scratch/verified"
```

## Part B — Does a target dictionary improve Python generation beyond length?

**No in this setting.** We recovered all 24 cells from mercury2, including 21 fine-tuned runs and three untuned baselines. Each tested Qwen2.5-1.5B on the same 82 HumanEval-B problems using 20 samples per problem (39,360 sampled completions altogether). The 82 HumanEval-A selection targets are disjoint. The fine-tuned runs used 122 steps of 16,384 tokens each (1,998,848 total) on RTX A4000 hardware. Sampling used temperature 0.8, top-p 0.95 and a 384-token cap. Each cell checked the first canonical solution before evaluation. The harness did not check all 82 canonical solutions per cell.

| Selector minus comparator | Pass@1 (%) | Difference in percentage points [95% interval] | Holm p | Seed and problem resampling [95% interval] |
|---|---|---|---:|---|
| H17B-1 Zstandard minus its 20-bin length match | 33.86 vs 36.06 | −2.20 [−3.60, −0.83] | 0.00360 | [−4.63, −0.10] |
| H17B-2 Stratified Zstandard minus uniform random | 29.76 vs 31.32 | −1.57 [−2.78, −0.43] | 0.01088 | [−3.48, +0.18] |
| H17B-3 Zstandard minus gzip-6 | 33.86 vs 36.00 | −2.13 [−3.25, −1.08] | 0.00020 | [−3.64, −0.69] |
| H17B-4 32 KiB raw DEFLATE dictionary minus gzip-6 | 30.67 vs 36.00 | −5.33 [−7.01, −3.76] | 0.00020 | [−7.38, −3.41] |
| H17B-5 Headerless LZ4 minus gzip-6 | 35.24 vs 36.00 | −0.75 [−1.87, +0.37] | 0.18936 | [−2.34, +0.91] |

The primary analysis averages seeds 42–44 within each task, then resamples paired tasks 50,000 times (seed 20261229). Intervals are marginal percentiles. Two-sided bootstrap tail probabilities use the plus-one correction and Holm adjustment over the five comparisons at 0.05. Differences use unrounded scores. All five differences were negative in each seed. The first four meet the registered negative criterion. For H17B-1 the selector won on 19 problems, lost on 38 and tied on 25. The exploratory resampling of seeds and problems includes zero for H17B-2. With only three seeds, inference about new training runs remains limited.

For H17B-5 the 90% problem interval [−1.69, +0.18] lies within the prespecified ±2-point equivalence margin. This conclusion is specific to the margin and resampling unit. The untuned baseline scored 30.77%. Against the earlier cluster run, gzip-6, uniform random and base changed by +0.75, +0.12 and −0.63 points respectively. Those differences are diagnostic only. The earlier 35.24% gzip-6 score and the current 35.24% headerless LZ4 score come from different runs.

**Interpretation.** The Python reversal limits the Lean 4 claim. It cannot isolate domain as the cause because the model size, task and evaluation also differ. High overlap among short selections does not imply equal downstream performance. Even the stratified selector, which took only 9.91% of the short-instruction pool, trailed random on this split.

**Provenance.** All four held-out and target identity and content digests were rechecked directly on the stored JSONL files. The remote job ended on 12-30-2026 at 02:41 Central. The split file matched Experiment 11 byte for byte. Replaying the original aggregation on the 24 individual result files reproduced the [cluster receipt](results/partB_humaneval_dictionary_stress_test.json) byte for byte (SHA-256 `6bb17d6951462d67996d239234602a9de2ad6e072a7f8747ee7e0285a18b0f49`). Run `python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/verify_partB.py` from the repository root with NumPy and SciPy. The archived matrices suffice to reproduce the primary comparisons without model weights or generated code.

## Release verification (12-30-2026)

[Light QA](qa/stanford_claude_light_12-30-2026.md) used one Stanford Claude Opus 5.5 review. Corrections distinguish the two controls, the Python encoder, the memory factors and the provenance of the selection diagnostics. The source archive check now covers editorial comments and figure metadata.

The prior archives omitted `plots/fig_length_window_ablation.pdf` and `plots/fig_zdict_scaling.pdf`. [The builder](../../paper_latex/build_zipfit_sources.py) now compiles each manuscript twice, once from clean source and again from its own extracted archive. Both builds produced the same rendered text in each case. The DMLR and arXiv archives have 27 files each (32 pages), and the anonymous TMLR archive has 29 files (25 pages). The anonymous author block, metadata, URLs and source checks exclude identifying affiliations and project links. Ordinary citations to authors' prior work remain.

Each extracted archive compiled without overfull lines or undefined references. The following SHA-256 values identify the tested local archives. A second clean build regenerated all three archives and all three PDFs byte for byte from the tracked sources, with a fixed archive timestamp. Different TeX or bibliography toolchains may change the generated bibliography.

| Tested source archive | SHA-256 |
|---|---|
| `DMLR_2026_ZipFit_v2_source.tar.gz` | `79abc0dc9b7553a1d99a37338ea455a04cf60cdee84d99de2e35ffc4e52d1d57` |
| `arXiv_ZipFit_v3_source.tar.gz` | `91a177af93e704e23c31db2dfd6995564d02eec5783ee360567db6bf5292381e` |
| `TMLR_2026_ZipFit_v2_anon_source.tar.gz` | `2f958a57afafde440cb6a1609195babbc84715ea89ec406061ba90019fb3f674` |

The first isolated test lacked `setuptools`, which the packaging test imports. Both development extras now declare it. The source distribution and installed 1.1.0 wheel each passed 30/30 tests with the compression extras. All 31 wheel package files matched the source distribution byte for byte. The host environment skipped one optional compression test. The clean environment with both compression extras ran it. The separate number checker passed 147/147 assertions. No package or manuscript was submitted.

## Parts C1 and C2 — Selection diagnostics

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

## Appendix — Wave 2 environment and packaging history

- **Synchronous CPU Environment:** Stanford SNAP `skampere3.stanford.edu` (`CUDA_VISIBLE_DEVICES=""`, `0` GPUs, `/lfs/skampere3/0/brando9/zipfit_exp12/venv/bin/python`, Python `3.12`, `zstandard`, `lz4`, `numpy`, `scipy`; `87 s` Part C1 + `241.25 s` Part C2 = `328.25 s` total CPU wall-clock, `$0.00` spend).
- **Clean-Venv Tarball & Wheel Verification:** Added [`MANIFEST.in`](../../MANIFEST.in) so `python -m build` includes `example.py` and `example2.py` in `zip_fit-1.1.0.tar.gz`; verified **`30/30` `pytest` tests passing (`0.56 s`)** inside an unpacked `zip_fit-1.1.0.tar.gz` directory against the installed `zip_fit-1.1.0-py3-none-any.whl` wheel (with `zstandard` and `brotli` installed), then immediately deleted `/tmp/zipfit_wave2_venv` to preserve local disk headroom.
