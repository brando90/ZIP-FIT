# ZIP-FIT matched Lean control checkpoint (12-31-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/18_lean4_zstd_matched_control_start_31Dec2026/CKPT_exp18.md>

**Created:** 12-31-2026 01:28 CST
**Last updated:** 12-31-2026 01:58 CST

SNAP PRE-APPROVAL (Brando, 2026-09-14): you run with full access (permission prompts and sandbox bypassed). Every command, install, Docker/GPU use, file and git operation (branch, commit, push, PR, merge per Rule 46) and every budgeted experiment call needed for this task is already approved. Never stop to ask for permission or confirmation; treat any approval step as granted, proceed, and log what you did. Pause only for a real blocker (missing credential, exhausted budget, a human-only login step).

## Goal
Measure whether Zstandard improves judged faithfulness over its own matched control. Codex owns computation, checkpoint and both notifications.

## What ran
As of 12-31-2026, the lexical runs and independent verification are complete. Whale and all five node sockets live, no cooldown, 01:25 Central. No Slurm account on ilc. Sherlock runner online with queued work. Read historical files from skampere3. Use only existing subscriptions. Quota reset unknown. Budget $0.00. One Stanford Claude review completed. No paid calls.

## Results
Seven lexical fits on 186 problems. Loss fell 0.239 [0.190, 0.288] nats per token against exact joint matching. Neural control 0 of 3. [Ledger](results.md). Estimate 9–15 minutes per B200 training cell based on the earlier seed 42 training time of 528 s, plus generation, compilation and judging. At most three concurrent new cells on disjoint empty devices.

## Stuck / blocked
All 24 direct devices of at least 80 GB were occupied on the first check. [Controller 3571429](results/gpu_window_utc.txt) on skampere3 closed at 01:57:20 Central with 0/13 checks yielding an empty device. On skampere2, device 5 briefly had no active process. It lacked the prepared training environment and became occupied during the check. No cluster allocation, checkpoint, inference process or active job ID remains. The launch window closed 680 seconds before the worker deadline of 02:08:40. Temporary node scratch was removed.

## Next steps
[p 9/10] In a new compute window, check availability with `ssh brando9@skampere3.stanford.edu nvidia-smi` on the live socket. Run [the protocol](PREREG.md) from published sources. Use a fresh private run directory. No further cluster polling in this wave.

### Reproduction and harvest

Use the project root on a machine with the registered files, default skampere3. Reuse the live gateway socket. Check the shared cooldown and node health before scheduling. Inspect both the direct node and the scheduler on ilc. Supply a private, writable directory on a healthy filesystem. Check the device index again before each stage. No GPU is needed for the offline verifier, initial packing, count replay, or compilation.

```bash
set -euo pipefail
E=experiments/18_lean4_zstd_matched_control_start_31Dec2026
python3 "$E/verify_numbers.py"
base=/lfs/skampere3/0/brando9
export OLD="$base/zipfit_exp15/out" LENGTHS="$base/zipfit_exp13/out/diagnostics/ntok.npy"
export PYTHON="$base/zipfit_exp12/venv/bin/python"
export MODEL="$base/zipfit_exp12/hf/hub/models--Qwen--Qwen2.5-7B/snapshots/d149729398750b98c0af14eb82c78cfe92750796"
export W="${W:?new or existing private experiment directory}"
bash "$E/run18.sh" check
# Optional CPU reproduction of the completed secondary tests.
CUDA_VISIBLE_DEVICES="" "$PYTHON" "$E/lexical.py" --model "$MODEL" --exp15-out "$OLD" --lengths "$LENGTHS" --out "$W/out"
CUDA_VISIBLE_DEVICES="" "$PYTHON" "$E/replay_counts.py" --data "$OLD/data" --model "$MODEL"
# The primary test starts here after a successful check.
export GPU="${GPU:?verified empty device}" END_EPOCH="${END_EPOCH:?absolute stop time in seconds}"
for seed in 42 43 44; do bash "$E/run18.sh" train "$seed"; done
bash "$E/run18.sh" compile
bash "$E/run18.sh" judge
```

Harvest completed cells without scoring a partial family with `find "$W/out/runs" -name generations.json -exec sha256sum {} +`. Inspect each run's train_meta.json, log.txt, train.out and gen.out. The training command skips existing generation files and resumes generation from a completed saved model. Inspect and isolate incomplete files before a retry. Recheck the frozen five inputs and the historical cache prefixes. No other watcher should write here. To replay the primary analysis after all three runs and all controls are present, choose a fresh output path.

```bash
"$PYTHON" "$E/neural.py" --exp15-out "$OLD" --out "$W/out" --output "$W/h18-replay.json"
cmp "$W/h18.json" "$W/h18-replay.json"
```

## Brando to-do
None for this run.

## Log
- 12-31-2026 01:28 CST -- Registered control, independent lexical diagnostics and hard stop before any new outcomes.
- 12-31-2026 01:34 CST -- Verified plan 5df13bd and runner 13b90ff on skampere3. Foreground process 3490954 ended successfully. Start mail verified in Sent with sole recipient. Prepared seven fits and checked scoring on synthetic examples.
- 12-31-2026 01:38 CST -- Verified exact replay of both lexical contrasts locally, synced the dated Google Doc, and exported seven ordered selections.
- 12-31-2026 01:44 CST -- All 11 model files, three token streams and archived cells verified. Busy GPU guard returned 75 before training. Foreground checks running.
- 12-31-2026 01:46 CST -- Full-count replay passed. Checked updated journal, preprint, short article and technical report.
- 12-31-2026 01:52 CST -- Addressed the four review findings. Verified the original comparison files by hash and added a regression test for synchronized cache changes.
- 12-31-2026 01:54 CST -- Verified the five active PDFs on origin/main at dd060dd. Both test suites and the historical and lexical verifiers passed.
- 12-31-2026 01:58 CST -- Checked that the controller exited with all three seeds unlaunched, harvested zero files, confirmed no allocation or surviving worker and removed temporary remote scratch.
