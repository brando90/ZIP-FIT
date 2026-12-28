# Checkpoint: Experiment 16 & DMLR v2 / Package / Ranked Guide Hardening

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/CKPT_exp16.md>

- **Created:** 12-28-2026 16:20 CST
- **Last updated:** 12-28-2026 16:36 CST
- **Owner:** Antigravity (`e385ccec-2751-45cb-8fb5-81a7a25fd786`)
- **Repository:** `brando90/ZIP-FIT` (`origin`), synced with `stair-lab/ZIP-FIT` (`upstream`, `no_push`, `7c3153f`) and `origin/main` (`cfc81932`).

## Completed Milestones
1. Synced `origin/main` (`cfc81932`) + `upstream/main` (`7c3153f`, Exps 11–15) on `main`; configured `upstream` push URL to `no_push`.
2. Fixed all `[p 9/10]` `zip_fit/zipfit.py` & `zip_fit/__init__.py` bugs (`1.1.0` synchronized with `setup.py`/`pyproject.toml`, immutable properties + cache invalidation guard, fail-fast `load_jsonl` + atomic `run()`, empty-string zero-payload guard + `filter_empty=True`, headerless `lz4_block`, separately named $O(N)$ `zdict` via `build_target_zdict`/`compute_zdict_gain`/`scoring_mode='zdict'`, $O(N)$ running-sum memory, `max_workers`, `token_budget`, `include_scores`); verified `28 passed, 1 skipped` locally and `26 passed, 2 skipped` against built wheel in clean temporary `venv` (removed immediately).
3. Executed Experiment 16 Part A (`results/local_package_parity_and_memory.json`) and Part B (`results/exp13_15_statistical_and_zdict_closure.json` on `skampere3` CPU, `$0.00` spend, `0` GPU contention).

## Remaining Steps in Turn
1. Update `paper_latex/DMLR_2026_ZipFit_v2/` (`00_dmlr_zipfit_v2.tex`, `01_abstract.tex`, `02_introduction.tex`, `06b_mechanics.tex`, new `06c_deconfounded_validation.tex`, `07_conclusion.tex`, `99_appendix.tex`) and `experiments/10_dmlr_submission_v2_start_29Nov2026/openreview_checklist_v2.md` to resolve all `[p 10/10]` claim/code blockers and integrate verified Exps 11–16 evidence; rebuild `00_dmlr_zipfit_v2.pdf` + `DMLR_2026_ZipFit_v2_source.tar.gz`.
2. Build `paper_latex/mega_tech_report/mega_tech_report.pdf` (Rule 93) across numbered experiments `09`–`16`.
3. Update `AGENTS.md` / `CLAUDE.md` (byte-identical) and root `README.md` (above `---` fork separator, keeping upstream README byte-identical below) with the sorted **Ranked Experiment-Impact Guide** (`Ranks 1–12` covering Exps `00`–`16`) and **Honest Venue & Award Readiness Assessment**.
4. Run deterministic verification + independent `agy` (`gemini-4-carbon-high`) and opposite-family `codex` (`personal-codex`) QA, apply verified fixes, create Companion Google Doc (`gdocs`), push to `origin/main`, update `~/agent-sync`, and email `[RUN DONE]`.

## Brando To-Do (Human-Only Gates)
- Revoke historical 2024 HuggingFace token from `experiments/rebuttals/zipfit/ft_and_eval.py` git history on <https://huggingface.co/settings/tokens>.
- Obtain 7-author consent (Elyas Obbad, Brando Miranda, Iddah Mlauzi, Rylan Schaeffer, Kamal Obbad, Suhana Bedi, Sanmi Koyejo) + assign named discussion-window owner before uploading arXiv v3 / Stanford Digital Repository (SDR) / TMLR or DMLR submission; coordinate with Elyas Obbad for PyPI `zip-fit==1.1.0` publication.
