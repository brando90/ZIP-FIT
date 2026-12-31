# ZIP-FIT matched Lean control checkpoint (12-31-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/18_lean4_zstd_matched_control_start_31Dec2026/CKPT_exp18.md>

**Created:** 12-31-2026 01:28 CST
**Last updated:** 12-31-2026 01:44 CST

## Goal
Measure whether Zstandard improves judged faithfulness over its own matched control. Codex owns computation, checkpoint and both notifications.

## What ran
As of 12-31-2026, read-only preflight. Whale and all five node sockets live, no cooldown, 01:25 Central. No Slurm account on ilc. Sherlock runner online with queued work. Read historical files from skampere3. Use only existing subscriptions. Quota reset unknown. Budget $0.00. Reserve 45 minutes after cluster cutoff for verification, one Stanford Claude review (Grok fallback), reporting and delivery.

## Results
Seven lexical fits on 186 problems. Loss fell 0.239 [0.190, 0.288] nats per token against exact joint matching. Neural control 0 of 3. [Ledger](results.md). Estimate 9–15 minutes per B200 training cell based on the earlier seed 42 training time of 528 s, plus generation, compilation and judging. At most three concurrent new cells on disjoint empty devices.

## Stuck / blocked
All 24 direct 80+ GB devices occupied on first check. Foreground controller 3571429 is checking skampere3 until 01:57:20 Central. Last permitted worker stop 02:08:40. No allocated devices at launch. Use job-local scratch outside the nearly full shared filesystem.

## Next steps
[p 9/10] Check availability with `ssh brando9@skampere3.stanford.edu nvidia-smi` on the live socket. Run [the protocol](PREREG.md) from published sources. No polling after 02:09 CST.

## Brando to-do
None for this run.

## Log
- 12-31-2026 01:28 CST -- Registered control, independent lexical diagnostics and hard stop before any new outcomes.
- 12-31-2026 01:34 CST -- Verified plan 5df13bd and runner 13b90ff on skampere3. Foreground process 3490954 ended successfully. Start mail verified in Sent with sole recipient. Prepared seven fits and checked scoring on synthetic examples.
- 12-31-2026 01:38 CST -- Verified exact replay of both lexical contrasts locally, synced the dated Google Doc, and exported seven ordered selections.
- 12-31-2026 01:44 CST -- All 11 model files, three token streams and archived cells verified. Busy GPU guard returned 75 before training. Foreground checks running.
