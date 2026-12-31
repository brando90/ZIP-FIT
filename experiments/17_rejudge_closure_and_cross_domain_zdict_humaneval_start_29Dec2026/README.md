# Experiment 17 — Python transfer and Lean 4 controls (12-30-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/README.md>
**As of 12-30-2026.** [All 24 HumanEval-B cells](results.md) are complete. The Lean 4 agreement check passed (119/120). The missing-verdict run stopped after 32/434 with 402 still pending.

**Goal.** Test whether compression improves downstream accuracy beyond document length. The Python test uses disjoint selection and evaluation tasks. Part A tests whether the Lean 4 estimates survive a longer judge response budget with the registered cross-engine controls.

The [cluster receipt](results/partB_humaneval_dictionary_stress_test.json) and [offline verifier](verify_partB.py) cover the five preregistered Python comparisons. Parts C1 and C2 describe the selections. C2 was exploratory. Keep this folder active for the Part A cache and the journal response.

[Part A metadata](results/partA_metadata.jsonl) and the [offline verifier](harvest_partA.py) cover the 120-item agreement gate. See [the checkpoint](CKPT_exp17.md) for the separate 434-item rerun.

## Contents
- [`PREREG.md`](PREREG.md) — Pre-registered hypotheses (`H17A-1..3`, `H17B-1..5`), control gates (`G17A-parity`, `G17A-controls`), exact prompts, decoding parameters, and 5-contrast Holm–Bonferroni families frozen on `origin/main` (`e631239`) before data collection.
- [`ICML2027_AND_JOURNAL_PREREGISTRATION_FORM_ANSWERS.md`](ICML2027_AND_JOURNAL_PREREGISTRATION_FORM_ANSWERS.md) — Current answer and historical planning questionnaire. No external registry deposit verified.
- [`TRAINING_SANITY_CHECKS.md`](TRAINING_SANITY_CHECKS.md) — Pre-sweep verification checks (`ml-training-recipe` Rule 98).
- [`results.md`](results.md) — Canonical live results ledger (`expt-results` Rules 37 & 92).
- [`results/partC_lean4_and_python_selection_audit.json`](results/partC_lean4_and_python_selection_audit.json) — Deterministic SNAP `skampere3` CPU covariate & short-subpool saturation audit (`87 s`, `0` GPUs).
- [`results/partC2_diversity_and_redundancy_audit.json`](results/partC2_diversity_and_redundancy_audit.json) — Deterministic SNAP `skampere3` CPU intra-selection diversity, redundancy & per-target coverage audit (`241.25 s`, `0` GPUs).
- [`tmlr_10742_major_revision_response_v2.md`](tmlr_10742_major_revision_response_v2.md) — Complete, `[TBD]`-free TMLR `#10742` (`R6xyADAmh5`) Major Revision cover letter and point-by-point response matrix.
- [`HONEST_VENUE_AND_AWARD_ASSESSMENT_12-29-2026.md`](HONEST_VENUE_AND_AWARD_ASSESSMENT_12-29-2026.md) — Wave 2 assessment. See the [updated verdict](../../README.md#submission-assessment) after the Python result.
- [`CKPT_exp17.md`](CKPT_exp17.md) — Live checkpoint, watcher verification, and recovery commands (`worker-recovery` Rule 44).
