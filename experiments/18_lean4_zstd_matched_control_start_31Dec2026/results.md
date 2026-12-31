# ZIP-FIT on Lean 4 with Zstandard’s own length control (12-31-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/18_lean4_zstd_matched_control_start_31Dec2026/results.md>

**TLDR.** As of 12-31-2026, [Experiment 18](PREREG.md) is registered. No new outcomes. The original comparator followed gzip’s length distribution. This experiment tests the same target dictionary against its own profile.

## Run record

- 01:28 Central. No new control fits yet (0/3) or count models (0/7). The original 24 Python cells and unfinished long-output judge rerun are out of scope. No new paid calls.
- 01:31 Central. Compared five input hashes to [the frozen plan](https://github.com/brando90/ZIP-FIT/commit/5df13bd66c798c5153e6f16f8f6059ee6837661e). The [selection audit](results/selection_audit.json) reproduced all three 20-bin matches. Their document-weighted distances ranged from 0.00780 to 0.00811, token-weighted distances from 0.00421 to 0.00443. All three additional exact controls have zero distance and match all 18,748 documents by length and source counts, with 8,239–8,292 documents in common with Zstandard.
