# Checkpoint: Experiment 17 — Subpool/Saturation & Diversity/Coverage Closure, TMLR `#10742` Anonymized Build, and Polite Queued SNAP GPU Watchers

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/CKPT_exp17.md>

- **Created:** 12-29-2026 19:30 CST
- **Last updated:** 12-29-2026 20:10 CST
- **Notifier owner:** Antigravity (`709690f6-7959-46c5-8515-0db47de8d95f`, Wave 2 coordinator dispatch `53c7a2d9`; automated watcher `[RUN DONE]` emails owned by `zipfit17_partA_sk3_watch` on `skampere3` and `zipfit17_partB` on `mercury2`)

## Goal
Close the highest-leverage Reviewer-2 empirical, packaging, and venue-readiness gaps in `ZIP-FIT` at `$0.00` paid spend: (C1) audit exact `20`-bin `zstd_dict_lmr` Kolmogorov–Smirnov (`KS`) balance, `Lean-Workbook` vs. `Herald` subpool variance decomposition, and Python `Alpaca` short-subpool saturation; (C2) audit intra-selection lexical `Distinct-1/3/5`, shuffled whole-corpus redundancy, `5`-gram near-duplicate concentration, and exact `185`/`82`-target coverage entropy (`TMLR #10742` Reviewer `6hRP` W2); (D) verify `zip-fit` v1.1.0 sdist/wheel packaging in a clean venv, synchronize `00_dmlr_zipfit_v2.pdf`, `00_arxiv_zipfit_v3.pdf`, zero-leak `00_tmlr_zipfit_v2_anon.pdf`, `[TBD]`-free TMLR response, `mega_tech_report.pdf`, Ranked `README.md`, and Companion Google Doc, and run `agy` Light QA (`1 model, 1 stage`); and (A & B) queue polite `0`-GPU SNAP `tmux` watchers for the `554`-item `Qwen3.6-27B` `max_tokens=2048` re-judge and `24`-cell `Qwen2.5-1.5B` disjoint `82/82` HumanEval-B dictionary stress-test while all `44/44` open SNAP GPUs are occupied.

## What ran
- Froze `PREREG.md` (`e631239`) + ICML 2027 Rigor 12 form answers and runner/aggregation scripts (`d0fae5f`) on `brando90/ZIP-FIT:main` before data collection.
- Completed `select17_and_partC.py` on `skampere3` CPU (`87 s`, `0` GPUs -> `results/partC_lean4_and_python_selection_audit.json`, `674bc91`).
- Completed `run_partC2_diversity_and_coverage_audit.py` on `skampere3` CPU (`241.25 s`, `0` GPUs -> `results/partC2_diversity_and_redundancy_audit.json`, `5a2f62f`).
- Caught and fixed missing `example2.py`/`example.py` in `zip_fit-1.1.0.tar.gz` via [`MANIFEST.in`](../../MANIFEST.in); verified `30/30` `pytest` tests passing (`0.56 s`) inside unpacked sdist against installed wheel in `/tmp/zipfit_wave2_venv`, then immediately removed `/tmp/zipfit_wave2_venv`.
- Surveyed all clusters (`skampere1..3` `24/24` busy, `mercury1..2` `20/20` busy = `44/44` SNAP GPUs occupied; `ilc` `showaccount` empty; Sherlock `-p gpu` at `100/100` `QOSMaxSubmitJobPerUserLimit`, `-p owners` disallowed). Launched polite `0`-GPU `tmux` watchers `zipfit17_partA_sk3_watch` (`skampere3`, `2`-pass `45 s` empty-B200 guard) and `zipfit17_partB` (`mercury2`, `2`-pass `45 s` empty-A4000 guard on `GPUs 1..9`, `GPU 0` excluded) and sent `[RUN START] zipfit-exp17-async` To `brando.science@gmail.com` ONLY (`no Cc/Bcc`).
- Rebuilt `00_dmlr_zipfit_v2.pdf`, `00_arxiv_zipfit_v3.pdf`, zero-leak `00_tmlr_zipfit_v2_anon.pdf`, `DMLR_2026_ZipFit_v2_source.tar.gz`, and `mega_tech_report.pdf`.

## Results
- **Part C1 (`DONE`):** Dedicated `20`-bin `zstd_dict_lmr` cuts `KS` vs. `zstd_dict_gain` `9.2x` (`0.0736 -> 0.0078–0.0081`), overlaps `length_matched_random_seed42` at `Jaccard = 0.8236`, and binary subpool identity explains only `R² = 2.28%` ($\Delta R^2 = +0.00008$ beyond length). On Python (`47,072` docs), decontaminated `Alpaca` has only `17,361` docs (`2.47M` tokens), so unstratified `2M`-token short-doc selectors exhaust `70.8%–91.1%` of `Alpaca` vs. `9.91%` for `100`-bin `zstd_dict_lenstrat` (`KS = 0.0098` vs. `random`).
- **Part C2 (`DONE`, `Reviewer 6hRP` W2):** On Lean 4 (`185` targets), `zstd_dict_gain` retains `95.7%` of `zstd_dict_lmr` `Distinct-5` (`0.5391` vs. `0.5631`), has `2.5x` lower near-duplicate `5`-gram concentration than `110M`-param `embedding_knn` (`2.08%` vs. `5.25%` at Jaccard $\ge 0.50$), and leads all `14` arms in mean (`0.1685`) and P10 (`0.1157`) per-target coverage, while `zstd_dict_lenstrat` achieves `#1` target-coverage entropy (`84.30/185` effective targets, `0.8495` normalized entropy, `4.99%` max target share vs. `25.70` [`24.93%` share] for mode-collapsed `ncd_ols_resid`).
- **Parts A & B (`QUEUED`):** Polite `0`-GPU watchers live (`tmux ls` verified on `skampere3` and `mercury2`); each auto-aggregates JSON, cleans scratch, and emails `[RUN DONE]` To `brando.science@gmail.com` ONLY upon completion.

## Stuck / blocked
`nothing` (all synchronous deliverables complete; async GPU watchers waiting politely for `44/44` occupied SNAP GPUs to drain without touching active sibling/labmate jobs).

## Next steps
1. `[p 9/10]` When `[RUN DONE] zipfit-exp17-partA-rejudge` and `[RUN DONE] zipfit-exp17-partB` arrive at `brando.science@gmail.com`, `scp` `/dfs/scratch0/brando9/zipfit_exp17/results_out/part{A,B}_*.json` into `experiments/17_.../results/` and commit.
2. `[p 10/10]` Human sign-off gates (`Brando To-Do` below) -> upload `arXiv` v3 (`00_arxiv_zipfit_v3.pdf`) + `SDR` and submit **ONE** journal package (`00_tmlr_zipfit_v2_anon.pdf` to `TMLR #10742` recommended, or `00_dmlr_zipfit_v2.pdf` to `DMLR`).

## Brando to-do
- Revoke historical Nov. 2024 HuggingFace token (`experiments/rebuttals/zipfit/ft_and_eval.py` git history) at <https://huggingface.co/settings/tokens>.
- Confirm 7-author consent/ordering + named OpenReview discussion owner, upload `arXiv` v3 + `SDR`, submit ONE archival journal (`TMLR #10742` or `DMLR` v2), and coordinate `PyPI` `zip-fit==1.1.0` upload with Elyas Obbad.

## Log
- `12-29-2026 19:30 CST -- Froze PREREG.md (e631239) prior to execution.`
- `12-29-2026 19:47 CST -- Completed Part C1 Lean 4 & Python covariate/saturation audit (87s CPU) and built 00_tmlr_zipfit_v2_anon.pdf.`
- `12-29-2026 20:03 CST -- Completed Part C2 intra-selection diversity/redundancy & 185/82-target coverage audit (241.25s CPU), fixed MANIFEST.in (30/30 clean-venv sdist+wheel pytest), launched polite 0-GPU tmux watchers on skampere3 & mercury2, and sent To-only [RUN START].`
