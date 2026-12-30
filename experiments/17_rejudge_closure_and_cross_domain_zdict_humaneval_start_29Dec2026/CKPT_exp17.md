# Checkpoint: Experiment 17 — Versioned `Qwen3.6-27B` Re-Judge, Cross-Domain HumanEval Dictionary Stress-Test & Submission Closure

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/CKPT_exp17.md>

- **Created:** 12-29-2026 19:30 CST
- **Last updated:** 12-29-2026 19:47 CST
- **Notifier owner:** Antigravity (`709690f6-7959-46c5-8515-0db47de8d95f`, Wave 2 coordinator dispatch `53c7a2d9`)

## Goal
Close the two highest-leverage remaining empirical Reviewer-2 questions in `ZIP-FIT` at `$0.00` paid spend: (Part A) re-judge all `434` unparsed Lean 4 ProofNet# items (`+ 120` stratified parsed parity controls) with `Qwen/Qwen3.6-27B` bf16 at `max_new_tokens=2048` in a versioned cache without touching original Exp 13/15 caches; (Part B) run a `24`-cell (`8` arms × `3` seeds `[42, 43, 44]`) same-hardware `Qwen/Qwen2.5-1.5B` LoRA stress-test of `zstd_dict_gain`, `zstd_dict_lmr`, `zstd_dict_lenstrat`, `zlib_zdict_32k` (`zip_fit` v1.1.0 `scoring_mode='zdict'`), `lz4_block_ncd` (`zip_fit` v1.1.0 `compression_algorithm='lz4_block'`), `zipfit_gzip_l6`, `random`, and `base` on frozen disjoint `82/82` HumanEval-B; (Part C) audit exact `zstd_dict_lmr` `KS` balance and `Lean-Workbook` vs. `Herald` subpool variance on the `114,656`-doc Lean 4 pool; and prepare synchronized `DMLR` v2, `arXiv` v3, and anonymized `TMLR #10742` Major Revision PDFs + Light QA.

## What ran
- Froze `PREREG.md` (`e631239`) and runner/aggregation scripts (`d0fae5f`) on `brando90/ZIP-FIT:main` before any data collection (`outputs_exist_at_freeze = false`).
- Completed `select17_and_partC.py` on `skampere3` CPU (`87 s`, `0` GPUs), saving `results/partC_lean4_and_python_selection_audit.json`, `554/554` hash-verified Part A prompts (`items_to_judge_554.jsonl`), and `11/11` hash-verified Part B selections (`4/4` HumanEval split SHA-256s + exact `47,072`-doc pool + `16,610`-doc `zipfit_gzip_l6` parity).
- Built and verified double-blind `paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf` (`0` LaTeX issues, `0` anonymity leaks across `78,636` extracted characters).
- Detected sibling `compel-exp09-m2` claiming `mercury2` GPUs `0..8` at `17:37 PST` (`GPU 9` still empty) before Part A launched; aborted `Qwen3.6-27B` copy immediately so zero sibling GPUs were touched, and probing Sherlock `-p owners` (`sherlockctl` online, `/scratch/users/brando9/zipfit_p1/` verified intact) + `mercury2` `GPU 9` per `compute-launch` Step 6.

## Results
- **Part C (`DONE`, `114,656`-doc Lean 4 & `47,072`-doc Python pools):** Exact 20-bin `zstd_dict_lmr` cuts `KS` vs. `zstd_dict_gain` `9.2x` (`0.0736 -> 0.0078–0.0081`), overlaps `length_matched_random_seed42` at `Jaccard = 0.8236` (`Lean-Workbook` share `19.91%` vs. `19.58%`), and leaves `72.2%–72.6%` non-overlapping freedom (`Jaccard = 0.2738–0.2778` with `zstd_dict_gain`); subpool identity (`Lean-Workbook` vs. `Herald`) explains only `R² = 2.28%` of `zstd_dict_gain` variance ($\Delta R^2 = +0.00008$ beyond length). On bimodal Python, the entire decontaminated `Alpaca` subpool holds only `17,361` docs (`2.47M` tokens), so unstratified `2M`-token short-doc selectors saturate `70.8%–91.1%` of `Alpaca` (`Jaccard = 0.8520` `zstd_dict_gain` vs. `gzip-6`; `0.7008` vs. `zstd_dict_lmr`), whereas `100`-bin `zstd_dict_lenstrat` (`KS = 0.0098` vs. `random`) uses `9.91%` of `Alpaca` (`Jaccard = 0.0414` with `random`).
- **Part A & Part B:** `pending GPU run completion`.

## Stuck / blocked
`nothing`

## Next steps
1. `[p 10/10]` Dispatch Part B (`24` cells) and Part A (`554` deterministic `Qwen3.6-27B` items) on empty Sherlock `-p owners` GPUs (via `sherlockctl` with `#SBATCH --mail-type=END,FAIL --mail-user=brando.science@gmail.com` per Rule 78) and/or empty SNAP GPUs.
2. `[p 9/10]` Aggregate `partA_rejudge_closure.json` and `partB_humaneval_dictionary_stress_test.json`, update `DMLR` v2 / `arXiv` v3 / `TMLR` v2 anon PDFs, `mega_tech_report.pdf`, Ranked `README.md`, and Companion Google Doc, run deterministic checks + `agy` Light QA (`1 model, 1 stage`), push to `origin/main`, log to `~/agent-sync`, and email `[RUN DONE]`.

## Brando to-do
- Revoke historical Nov. 2024 HuggingFace token (`experiments/rebuttals/zipfit/ft_and_eval.py` git history) at <https://huggingface.co/settings/tokens>.
- Confirm 7-author consent/ordering and pick ONE archival journal (`DMLR` v2 vs. `TMLR #10742` Major Revision) + coordinate `PyPI` `zip-fit==1.1.0` upload with Elyas Obbad.

## Log
- `12-29-2026 19:30 CST -- Created checkpoint and froze PREREG.md prior to SNAP CPU/mercury2 GPU execution.`
- `12-29-2026 19:47 CST -- Completed Part C Lean 4 & Python covariate/saturation audit (87s CPU on skampere3), built clean double-blind 00_tmlr_zipfit_v2_anon.pdf, protected sibling compel-exp09-m2 on mercury2 GPUs 0..8, and routing Part A & Part B to idle Sherlock owners / empty SNAP GPUs.`
