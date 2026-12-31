# ZIP-FIT Experiment 17 checkpoint (12-30-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/CKPT_exp17.md>

**Created:** 12-29-2026 19:30 CST
**Last updated:** 12-30-2026 19:30 CST

## Goal
Test compression against length controls and audit the Lean 4 judge under the [original protocol](PREREG.md). Codex owns Wave 3 notification. No paid calls.

## What ran
Wave 2 Parts C1 and C2 finished. The original mercury2 Part B run finished 24/24 cells. Wave 3 replayed the exact aggregation. Gateway sockets were live through whale at 19:25 CST. No scheduler on direct nodes. The skampere3 alternate watcher was paused while sleeping (PID 4087123, no judge output) to avoid same-engine duplication.

## Results
[Results](results.md) include all five contrasts. Zstandard versus length match fell 2.20 points [−3.60, −0.83], Holm p = 0.00360, 82 problems, three seeds. Part A has no final estimate.

## Stuck / blocked
Part A needs the registered 6 × A4000 Transformers route on mercury2. Estimate 10–15 GiB per device, sequential sharding with variable utilization, duration uncertain. Stage pinned weights in memory because local and shared disks are near capacity. No inference server. Stop by the 45-minute cutoff (20:09 CST), retain complete records and release devices.

## Next steps
[p 9/10] `python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/verify_partB.py` replays Part B. Continue Part A only on verified empty devices 1–6 with the pinned weights. Keep the original judge caches and PREREG.md immutable.

## Brando to-do
Confirm the historical Hugging Face token is revoked and secure coauthor approval before upload. Choose one archival journal.

## Log
- `12-29-2026 19:30 CST -- Froze PREREG.md (e631239) prior to execution.`
- `12-29-2026 19:47 CST -- Completed Part C1 Lean 4 & Python covariate/saturation audit (87s CPU) and built 00_tmlr_zipfit_v2_anon.pdf.`
- `12-29-2026 20:03 CST -- Completed Part C2 intra-selection diversity/redundancy & 185/82-target coverage audit (241.25s CPU), fixed MANIFEST.in (30/30 clean-venv sdist+wheel pytest), launched polite 0-GPU tmux watchers on skampere3 & mercury2, and sent To-only [RUN START].`
- 12-30-2026 19:30 CST -- Recovered Part B and verified its digest and exact replay. Staging the registered Part A checkpoint.
