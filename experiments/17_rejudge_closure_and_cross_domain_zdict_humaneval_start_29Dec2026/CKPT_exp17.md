# Checkpoint: Experiment 17 — Versioned `Qwen3.6-27B` Re-Judge, Cross-Domain HumanEval Dictionary Stress-Test & Submission Closure

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/CKPT_exp17.md>

- **Created:** 12-29-2026 19:30 CST
- **Last updated:** 12-29-2026 19:30 CST
- **Notifier owner:** Antigravity (`709690f6-7959-46c5-8515-0db47de8d95f`, Wave 2 coordinator dispatch `53c7a2d9`)

## Goal
Close the two highest-leverage remaining empirical Reviewer-2 questions in `ZIP-FIT` at `$0.00` paid spend: (Part A) re-judge all `434` unparsed Lean 4 ProofNet# items (`+ 120` stratified parsed parity controls) with `Qwen/Qwen3.6-27B` bf16 at `max_new_tokens=2048` in a versioned cache without touching original Exp 13/15 caches; (Part B) run a `24`-cell (`8` arms × `3` seeds `[42, 43, 44]`) same-hardware `Qwen/Qwen2.5-1.5B` LoRA stress-test of `zstd_dict_gain`, `zstd_dict_lmr`, `zstd_dict_lenstrat`, `zlib_zdict_32k` (`zip_fit` v1.1.0 `scoring_mode='zdict'`), `lz4_block_ncd` (`zip_fit` v1.1.0 `compression_algorithm='lz4_block'`), `zipfit_gzip_l6`, `random`, and `base` on frozen disjoint `82/82` HumanEval-B; (Part C) audit exact `zstd_dict_lmr` `KS` balance and `Lean-Workbook` vs. `Herald` subpool variance on the `114,656`-doc Lean 4 pool; and prepare synchronized `DMLR` v2, `arXiv` v3, and anonymized `TMLR #10742` Major Revision PDFs + Light QA.

## What ran
- Checked `round-robin` `accounts.json` (`12-29-2026 19:27 CST`: `personal-claude 98% left`, `vals-codex 97% left`, `personal-codex 68% left`, `cursor-ultra 62.3% left`, `personal-google-agy 24% left / 4% spare` -> strictly obeying 1-pass `agy` Light QA budget).
- Surveyed all 5 SNAP nodes (`skampere1-3`, `mercury1-2`): `skampere1-3` GPUs `98%-100%` busy (left untouched); `mercury2` GPUs `1,2,3,4,5,6,7,8,9` (`9 x 16,376 MiB` NVIDIA RTX A4000) verified `0%` util / `1 MiB` used (`GPU 0` left untouched for sibling `exp14_lean4ai`); `/dfs/scratch0` verified `442 GiB` free (`/lfs/mercury2/0` `2.4G` avoided).
- Verified `Qwen2.5-1.5B` LoRA `bs=4, ga=4` (`11,570.2 MiB` peak VRAM, `8.074 s`/step) and `Qwen3.6-27B` `enable_thinking=False` byte-identical chat template on `mercury2`.

## Results
`none yet` (pre-registration freeze commit landing before data collection).

## Stuck / blocked
`nothing`

## Next steps
1. `[p 10/10]` Run `select17_and_partC.py` on `skampere3` CPU (`0` GPUs) to generate frozen Python selections + Part C Lean 4 covariate audit (`python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/select17_and_partC.py`).
2. `[p 10/10]` Run `rejudge17_partA.py` (`mercury2` `CUDA_VISIBLE_DEVICES=1,2,3,4,5,6`) and `run17_partB.py` (`mercury2` `CUDA_VISIBLE_DEVICES=1..9`, `24` cells), immediately cleaning up temporary staged `Qwen3.6-27B` / `Qwen2.5-1.5B` weights on `/dfs/scratch0` and releasing all `mercury2` GPUs.
3. `[p 9/10]` Integrate verified results into `DMLR` v2, `arXiv` v3, anonymized `TMLR` v2 (`00_tmlr_zipfit_v2_anon.pdf`), `mega_tech_report.pdf`, Ranked `README.md`, Companion Google Doc, run deterministic checks + `agy` Light QA (`1 model, 1 stage`), push to `origin/main`, update `~/agent-sync`, and email `[RUN DONE]` To `brando.science@gmail.com` ONLY.

## Brando to-do
- Revoke historical Nov. 2024 HuggingFace token (`experiments/rebuttals/zipfit/ft_and_eval.py` git history) at <https://huggingface.co/settings/tokens>.
- Confirm 7-author consent/ordering and pick ONE archival journal (`DMLR` v2 vs. `TMLR #10742` Major Revision) + coordinate `PyPI` `zip-fit==1.1.0` upload with Elyas Obbad.

## Log
- `12-29-2026 19:30 CST -- Created checkpoint and froze PREREG.md prior to SNAP CPU/mercury2 GPU execution.`
