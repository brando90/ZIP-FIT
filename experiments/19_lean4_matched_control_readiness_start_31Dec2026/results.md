# Lean 4 matched-control readiness (12-31-2026)

**Status** — Offline prerequisite verified. Experiment 18's registered neural comparison (H18) remains **WIP**, with 0/3 matched runs.

As of 12-31-2026, this folder checks whether the archived setup can support the registered comparison of Zstandard data selection with its own length profile. It uses frozen public receipts and synthetic fixtures. It collects no scientific outcomes. Source revision `14384014cd0975487f8e07c03c0ccd4d5f662859` pins the receipts.

## Offline evidence

| Seed | Selected documents | Selected tokens | Full 1,024-token blocks | Tail tokens discarded | Scheduled blocks | Document-weighted length distance |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 42 | 18,685 | 2,000,039 | 1,953 | 167 | 1,952 | 0.008105 |
| 43 | 18,692 | 2,000,053 | 1,953 | 181 | 1,952 | 0.007801 |
| 44 | 18,686 | 2,000,060 | 1,953 | 188 | 1,952 | 0.007959 |

- All three archived 20-bin selections reproduced their ordered selection fingerprints and agreed with Experiment 17 on counts, tokens, length distance and overlap with Zstandard. Block counts follow from the archived capped token totals. The original run recorded tokenization with the pinned model. This wave exercised the unchanged packer on synthetic documents, including truncation, end-of-text placement, and dropping an incomplete tail. Live tokenization and the model files remain to be checked by the registered runner. [Ordered selections](../18_lean4_zstd_matched_control_start_31Dec2026/results/ordered_indices.npz) · [Selection audit](../18_lean4_zstd_matched_control_start_31Dec2026/results/selection_audit.json) · [Earlier 20-bin audit](../17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results/partC_lean4_and_python_selection_audit.json).
- All 186 distinct published ProofNet# problem identifiers, in Experiment 16 matrix order, match the Experiment 12 split fingerprint `2e043a7e140721e41acb0dd7edb2fc0e829bd00abdeb740ae60ca9e6194e5746`. The optional preflight verifies the frozen evaluation file and historical archive checksums, then requires that exact ordered list in each archived seed. The archive was unavailable locally, so the per-cell check was exercised synthetically. [Published panel identifiers](../16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/exp13_15_per_arm_problem_matrices.json) · [Split fingerprint](../12_lean4_autoformalization_length_control_start_02Dec2026/results/splits/proofnet_split.json).
- The registered scorer rejects absent compiler or judge records before inference. An unparsed judgment counts as zero, contributes once per unique key to the unparsed fraction, and receives one consistent adverse assignment across arms and seeds. In synthetic checks the strict <2% rule passed at 18/950 and failed at 19/950. The dated Experiment 15 cache had 434/11,278 (3.85%) unparsed across its broader population. H18's denominator will include only eligible compiled candidates from both arms, including greedy candidates, plus its controls. Its actual fraction and adverse bound are pending. [Registered rules](../18_lean4_zstd_matched_control_start_31Dec2026/PREREG.md) · [Historical audit](../16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/exp13_15_statistical_and_zdict_closure.json).

## Current blocker

The local Darwin arm64 worktree was owned by `brandomiranda` with mode `0700`. `nvidia-smi` was absent and the registered `/lfs/skampere3/0/brando9`, `/lfs/skampere2/0/brando9`, and `/dfs/scratch0/brando9/mathlib4` paths were absent. Current remote ownership, private filesystem capacity, queue positions and empty device eligibility are unverified. The dated checkpoint states that all 24 direct devices of at least 80 GB were initially occupied. Controller 3571429 found 0 eligible devices in 13 checks and closed at 07:57:20 UTC with all three seeds unlaunched. The temporarily empty skampere2 device lacked the registered environment and was occupied by the next check. The checkpoint recorded no surviving Experiment 18 job or checkpoint. [Checkpoint](../18_lean4_zstd_matched_control_start_31Dec2026/CKPT_exp18.md) · [Device receipt](../18_lean4_zstd_matched_control_start_31Dec2026/results/gpu_window_utc.txt).

## Commands

From the repository root, the receipt check reads the pinned Git blobs directly and prints aggregate evidence. Python and NumPy suffice for this mode.

```bash
E19=experiments/19_lean4_matched_control_readiness_start_31Dec2026
python3 "$E19/preflight.py"
python3 -m pytest -q "$E19/test_preflight.py"
```

On the registered host, with the checkpoint's environment and a coordinator-confirmed free slot, use an existing empty private `W` with mode `0700`, and run the added panel and storage checks before the original CPU preparation check.

```bash
E18=experiments/18_lean4_zstd_matched_control_start_31Dec2026
E19=experiments/19_lean4_matched_control_readiness_start_31Dec2026
"$PYTHON" "$E19/preflight.py" --exp15-out "$OLD" --fresh-dir "$W" &&
  bash "$E18/run18.sh" check
```

The two checks leave GPU and queue eligibility to the coordinator and the registered runner. Require one writer, authorized storage with enough capacity, the registered snapshots and environment, and a still-eligible device before each registered device stage. The runner requires at least 72,000 MiB total memory, less than 128 MiB in use, zero utilization and no active compute process, with two checks 45 seconds apart. H18 remains pending until all three matched cells and the registered coverage and verdict gates can be checked.

## Verification (12-31-2026)

All 13 Wave 5 checks and all 23 Experiment 18 synthetic checks passed. The package suite passed 29 checks and skipped one optional Zstandard test because the installed extension was x86-64 on this arm64 host. The offline package demo, mirrored instruction-file comparison, and whitespace check passed. Peak generated test fixtures were 1,705,640 bytes. No final tests on real outcomes ran in this wave.
