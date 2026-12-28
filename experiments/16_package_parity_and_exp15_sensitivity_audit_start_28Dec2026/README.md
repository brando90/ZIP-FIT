# Experiment 16: `zip_fit` v1.1.0 Package Parity, Memory Scaling & Exp 13/15 Reviewer-2 Statistical Closure (12-28-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/README.md>

Date: 12-28-2026
**As of:** 12-28-2026 16:35 CST

**TLDR:** Deterministic local and Stanford Network Analysis Project (`SNAP`) central processing unit (`CPU`) closure study verifying `zip_fit` v1.1.0 public application programming interface (`API`) parity (`max |diff| = 0.0` vs. `experiments/10_dmlr_submission_v2_start_29Nov2026/`), `28.19x` peak heap reduction, empty-string header-artifact elimination, `5.89 s` single-thread stdlib `32 KiB` `zlib zdict` scoring across all `114,656` Lean 4 ProofNet# pool documents, and complete paired adversarial unparsed-judge bounds, Two One-Sided Tests (`TOST`) equivalence (`±1.5 pp` / `±2.0 pp`), and two-level `(seed x problem)` cluster bootstrap intervals across `experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/` and `experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/`.

## Reproduction

```bash
python3 experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/run_local_package_audit.py
python3 -m pytest -v
```

See [results.md](results.md) and [CKPT_exp16.md](CKPT_exp16.md) for full tables and continuation notes.
