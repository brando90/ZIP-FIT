# ZIP-FIT Experiment 17 checkpoint (12-30-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/CKPT_exp17.md>

**Created:** 12-29-2026 19:30 CST
**Last updated:** 12-30-2026 20:08 CST

## Goal
Test compression against length controls and audit the Lean 4 judge under the [original protocol](PREREG.md). Codex owns Wave 3 notification. No paid calls.

## What ran
Wave 2 Parts C1 and C2 finished. The original mercury2 Part B run finished 24/24 cells. Wave 3 replayed the exact aggregation. Gateway sockets were live through whale at 19:25 CST. No scheduler on direct nodes. The skampere3 alternate watcher was stopped and retired while sleeping (PID 4087123, no judge output) to avoid same-engine duplication.

## Results
[Results](results.md) include all five contrasts. Zstandard versus length match fell 2.20 points [−3.60, −0.83], Holm p = 0.00360, 82 problems, three seeds. The Part A agreement check passed (119/120, κ = 0.98291). No final missing-verdict estimate.

## Stuck / blocked
No active jobs. The foreground mercury2 run (Python 2483395 under timeout 2483394, no scheduler ID) ran from 19:40 to 20:08 Central. Devices 1–6 were visible with automatic sharding. The initial batch size of 40 exhausted memory without writing a row. The retry used 16. The runner wrote 152/554 complete records by the 20:08 Central stop on 12-30-2026. All 32 completed reruns of the 434 previously unparsed items yielded a verdict. Fifteen exceeded 512 output tokens. None reached the 2,048-token cap. There are 402 items left. The batches are ordered by prompt length. These counts do not estimate the recovery rate or decide any of the three Part A hypotheses.

The timeout and Python worker exited. At 20:08 Central, all six devices (1–6) showed 1 MiB used and no ZIP-FIT process. The temporary model copy was removed from shared memory. No inference server or watcher remains for this experiment.

## Next steps
[p 9/10] `python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/verify_partB.py` replays Part B. Resume the remaining 402 Part A items only on verified empty devices 1–6 with the pinned weights. Keep the original judge caches and PREREG.md immutable.

## Harvest

Run from the current repository root. Do not commit private prompts or generated text. Compare the prior receipt and the new metadata prefix before replacing a checkpoint.

```bash
scratch=$(mktemp -d)
job=brando9@mercury2.stanford.edu:/dfs/scratch0/brando9/zipfit_exp17/partA_rejudge
scp "$job/items_to_judge_554.jsonl" "$job/transformers_2048.jsonl" "$scratch/"
python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/harvest_partA.py --export "$scratch/items_to_judge_554.jsonl" "$scratch/transformers_2048.jsonl" --dest "$scratch/verified"
```

## Resume the registered run

Start only after the gateway, cooldown and node checks. Use a current checkout on mercury2. Supply an absolute stop time in epoch seconds for the new allocation. Keep sufficient time for hashing the 15 weight shards and ten configuration files, two empty-device checks and teardown. Check free memory and shared-memory capacity before staging about 52 GB. The original snapshot on skampere3 is at `/lfs/skampere3/0/brando9/hf_cache/hub/models--Qwen--Qwen3.6-27B/snapshots/6a9e13bd6fc8f0983b9b99948120bc37f49c13e9`. Use its ten non-weight files and the pinned model shards. The exact manifest is [here](qwen36_27b_snapshot.sha256). Remove only temporary staging copies after the foreground job has released its devices.

```bash
set -euo pipefail
export OUT=/dfs/scratch0/brando9/zipfit_exp17/partA_rejudge
export PYTHON=/lfs/mercury2/0/brando9/lean4ai_exp04/venv/bin/python
experiment="$PWD/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026"
export RUNNER="$experiment/rejudge17_partA.py"
export MODEL="${MODEL:?absolute path to verified staged snapshot}"
export END_EPOCH="${END_EPOCH:?absolute deadline for this allocation}"
bash "$experiment/run_partA_transformers.sh" 2>&1 | tee -a "$OUT/transformers_2048.log"
```

This locks the versioned cache, checks input hashes and resumes by key. Do not restart the skampere3 vLLM watcher. The original runner reads the complete local snapshot directly and serves no endpoint. On completion, compare all 554 keys against the frozen items, then run the original aggregator on the versioned file explicitly. Do not use its alternate default cache path. Keep all incomplete-run diagnostics separate from final estimates.

## Brando to-do
Confirm the historical Hugging Face token is revoked and secure coauthor approval before upload. Choose one archival journal.

## Log
- `12-29-2026 19:30 CST -- Froze PREREG.md (e631239) prior to execution.`
- `12-29-2026 19:47 CST -- Completed Part C1 Lean 4 & Python covariate/saturation audit (87s CPU) and built 00_tmlr_zipfit_v2_anon.pdf.`
- `12-29-2026 20:03 CST -- Completed Part C2 intra-selection diversity/redundancy & 185/82-target coverage audit (241.25s CPU), fixed MANIFEST.in (30/30 clean-venv sdist+wheel pytest), launched polite 0-GPU tmux watchers on skampere3 & mercury2, and sent To-only [RUN START].`
- 12-30-2026 19:43 CST -- Recovered Part B and verified its digest and exact replay. Staging the registered Part A checkpoint.
- 12-30-2026 19:43 CST -- Verified all 15 shards and all four split hashes. Two empty-device checks passed 45 seconds apart. Re-judge running with 32/554 rows observed. All three extracted source archives compile. The wheel and source each passed 30/30 tests.
- 12-30-2026 19:51 CST -- Observed 96/120 parity records. Retired the sleeping alternate watcher and verified its session closed. Rebuilt the technical report without overfull lines.
- 12-30-2026 19:52 CST -- All 120 parity items parsed. One candidate changed and 60/60 controls agreed. Remaining work uses the separate set of 434.
- 12-30-2026 20:01 CST -- Saved 136 unique records including 16 originally missing verdicts. Verified the exact 120-row prefix, all 25 model files and the immutable plan.
- 12-30-2026 20:08 CST -- Stopped by the cutoff, verified device release, matched the remote raw SHA-256 and exported 152 records. Pushed paper and release checks at 2cd23c5.
