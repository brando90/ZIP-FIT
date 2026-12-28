# Experiment 16: `zip_fit` v1.1.0 Package Parity, Memory Scaling & Exp 13/15 Reviewer-2 Statistical Closure (12-28-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/README.md>
**Companion Google Doc:** <https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.e5bpa7leq0iy>

Date: 12-28-2026
**As of:** 12-28-2026 17:18 CST

**TLDR:** Deterministic local and Stanford Network Analysis Project (`SNAP`) central processing unit (`CPU`) closure study verifying `zip_fit` v1.1.0 public application programming interface (`API`) parity (`max |diff| = 0.0` vs. `experiments/10_dmlr_submission_v2_start_29Nov2026/` across `372` matched and `276` mixed ProofNet items), `28.19x` peak heap reduction (`2,000 x 185`), empty-string header-artifact elimination, `5.77 s` single-thread stdlib `32 KiB` `zlib zdict` scoring across all `114,656` Qwen2.5 Byte-Pair Encoding (`BPE`) tokenized Lean 4 ProofNet# pool documents, and `50,000`-resample Phipson–Smyth shared-key-consistent and outer adversarial unparsed-judge bounds, exploratory Two One-Sided Tests (`TOST`), two-level `(seed x problem)` cluster bootstrap intervals, and offline-reproducible per-problem `11`-arm outcome matrices (`results/exp13_15_per_arm_problem_matrices.json`) across `experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/` and `experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/`.

## Reproduction

```bash
# Local package tests & deterministic claim/number verification (requires pip install -e ".[dev]" + scikit-learn/scipy for Part A AUROC):
python3 -m pytest -v
python3 experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/run_local_package_audit.py
python3 experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/verify_numbers.py

# Part B regeneration on SNAP skampere3 CPU against frozen Exp 13 & Exp 15 outputs (/lfs/skampere3/0/brando9/zipfit_exp13 & zipfit_exp15):
python3 experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/run_snap_exp15_closure_audit.py \
  --exp13_out /lfs/skampere3/0/brando9/zipfit_exp13/out \
  --exp15_out /lfs/skampere3/0/brando9/zipfit_exp15/out \
  --out_json experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/exp13_15_statistical_and_zdict_closure.json \
  --out_matrices_json experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/exp13_15_per_arm_problem_matrices.json
```

See [results.md](results.md), [CKPT_exp16.md](CKPT_exp16.md), and `qa/` (`qa_personal_codex.md`, `qa_agy_carbon_high.md`) for full tables, QA receipts, and continuation notes.
