# Checkpoint: Experiment 16 & DMLR v2 / Package / Ranked Guide Hardening

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/CKPT_exp16.md>
**Companion Google Doc:** <https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.e5bpa7leq0iy>

- **Created:** 12-28-2026 16:20 CST
- **Last updated:** 12-28-2026 17:18 CST
- **Status:** COMPLETE & POST-QA VERIFIED (`[RUN DONE]` notifier owner: Antigravity `e385ccec-2751-45cb-8fb5-81a7a25fd786`)
- **Repository:** `brando90/ZIP-FIT` (`origin`), synced with `stair-lab/ZIP-FIT` (`upstream`, `no_push`, `7c3153f`).

## Completed Milestones
1. Synced `origin/main` (`cfc81932`) + `upstream/main` (`7c3153f`, Exps 11–15) on `main`; configured `upstream` push URL to `no_push`.
2. Hardened `zip_fit` `1.1.0` (`python_requires >= 3.8` synchronized across `pyproject.toml`, `setup.py`, and `zip_fit/__init__.py`; immutable properties + `_cache_config` invalidation; strict `scoring_mode='zdict'` rejection of incompatible pairwise `compression_algorithm` values; binary-line fail-fast `load_jsonl` with physical `.lineno` and UTF-8 line reporting + atomic `run()` output preservation; empty-string zero-payload guard + `filter_empty=True`; headerless `lz4_block`; separately named $O(N)$ `zdict` via `build_target_zdict`/`compute_zdict_gain`; $O(N)$ running-sum memory; `max_workers`, `token_budget`, `include_scores`); verified `29 passed, 1 skipped` locally (`30` tests including multiprocessing pools above `64`/`128`/`256` thresholds and atomic mid-write failure) and clean-wheel install in an isolated temporary `venv` (removed immediately).
3. Executed Experiment 16 Part A (`results/local_package_parity_and_memory.json`) and post-QA hardened Part B (`results/exp13_15_statistical_and_zdict_closure.json` + `results/exp13_15_per_arm_problem_matrices.json` on `skampere3` CPU, `18.70 s`, `$0.00` spend, `0` GPU contention).
4. Integrated Experiments `11`–`16` and resolved every verified finding from independent dual-family QA (`personal-codex` `gpt-6.3-astra high` `qa/qa_personal_codex.md` + `agy` `gemini-4-carbon-high` `qa/qa_agy_carbon_high.md`, picked via `round-robin` `pick_account.py`: `personal-codex` `81%` weekly / `61%` spare; `personal-google-agy` `76%` weekly / `56%` spare) across `paper_latex/DMLR_2026_ZipFit_v2/00_dmlr_zipfit_v2.pdf` (`31` pp.), `00_arxiv_zipfit_v3.pdf` (`31` pp. clean preprint without OpenReview/Editor placeholders), `DMLR_2026_ZipFit_v2_source.tar.gz`, `paper_latex/mega_tech_report/mega_tech_report.pdf` (`10` pp.), `openreview_checklist_v2.md`, `README.md` Ranked Experiment-Impact Guide (`Ranks 1–12`), `AGENTS.md` == `CLAUDE.md`, and Companion Google Doc `1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg` (`tab=t.e5bpa7leq0iy`).

## Brando To-Do (Human-Only Gates)
- Revoke historical Nov. 2024 HuggingFace token from `experiments/rebuttals/zipfit/ft_and_eval.py` git history on <https://huggingface.co/settings/tokens>.
- Confirm final 7-author ordering & obtain explicit 7-author consent (Elyas Obbad, Brando Miranda, Iddah Mlauzi, Rylan Schaeffer, Kamal Obbad, Suhana Bedi, Sanmi Koyejo) + designate a named discussion-window owner before uploading `00_arxiv_zipfit_v3.pdf` (`arXiv` v3 / Stanford Digital Repository [`SDR`]) and choosing ONE journal (`DMLR` v2 `00_dmlr_zipfit_v2.pdf` vs. `TMLR` `#10742` Major Revision); coordinate with Elyas Obbad for PyPI `zip-fit==1.1.0` publication.
