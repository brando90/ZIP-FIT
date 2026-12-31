# ZIP-FIT on Lean 4 with Zstandard’s own length control (12-31-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/18_lean4_zstd_matched_control_start_31Dec2026/results.md>

**Status:** PARTIAL (12-31-2026). Lexical tests complete. Neural test blocked before training.

**Last updated:** 12-31-2026 01:58 CST

As of 12-31-2026, training a five-gram model on Zstandard’s selection reduced loss on held-out Lean statements by 0.239 nats per token even after matching both length and source. **The primary 7B comparison remains open (0/3 completed control fits).** The lexical model sees only four previous tokens and cannot establish semantic faithfulness.

[Companion Google Doc](https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.a3b7sbqglmer) · [Frozen plan](PREREG.md) · [Per-problem losses](results/lexical_losses.json) · [Computed contrasts](results/lexical_report.json) · [Ordered pool indices](results/ordered_indices.npz)

| Phase | Status | Verified coverage |
|---|---|---|
| Selection and tokenization | DONE | 5/5 input hashes, 7/7 selections, 3/3 packed controls |
| Lexical prediction (L18) | DONE | 7/7 fits, 1,302/1,302 per-problem losses independently reproduced |
| Neural training (H18) | BLOCKED | 0/3 new control fits, no estimates |
| Generation, Lean verification and judging | NOT RUN | 0/8,928 new sampled outputs, no primary test |

## Can document length and source explain the lexical advantage?

We trained one model on the fixed Zstandard selection and one on each of six random controls. We scored the reference formal statement after its English prompt with the Qwen2.5 tokenizer, giving each of 186 ProofNet# problems equal weight. There were 13,883 reference tokens per fit. The two comparisons share their treatment. Benefits are control loss minus Zstandard loss in natural logarithm units per token. Lower loss is better.

| Random control | Mean loss | Benefit [95% interval] | Benefits by seed 42, 43, 44 | Problems won / tied / lost | Holm p |
|---|---:|---:|---|---:|---:|
| 20 length bins | 5.38045 | +0.25227 [0.20470, 0.30129] | +0.27685, +0.21649, +0.26347 | 148 / 0 / 38 | 0.000040 |
| Exact length and source | 5.36705 | +0.23887 [0.18997, 0.28780] | +0.23587, +0.22935, +0.25140 | 146 / 0 / 40 | 0.000040 |

Zstandard loss was 5.12818. Both tests met the [registered secondary criteria](PREREG.md). We averaged the three control seeds within each problem before drawing 50,000 paired bootstrap samples. The intervals condition on these selections and problems as the sampling units. In each two-sided sign-flip test of zero paired difference, 0/50,000 random draws were as extreme as observed. The plus-one p-value is 1/50,001 before Holm adjustment across two tests. Both adjusted values reached the simulation minimum of 2/50,001. The tests provide no evidence about unseen training seeds, new benchmarks or human agreement.

For the stricter comparison, each draw preserved the count in every observed (capped token length, source) pair, including 14,600 Herald and 4,148 Lean-Workbook documents. All four sets had 2,000,041 tokens. The [earlier pool audit](../15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/audit15.py) found no matches to complete normalized English statements of at least 30 characters or to 13 consecutive whitespace-separated words of test English or Lean in 114,656 documents. It cannot rule out shorter fragments shared with the test set. Those can make the end of a Lean declaration predictable without a faithful translation of the English problem. The old 7B estimate of +1.85 percentage points still compares with gzip’s length profile. We cannot transfer either lexical effect size to that estimate.

## Statistical disclosure

The [ICML 2027 question](https://blog.icml.cc/2026/12/28/introducing-protections-against-p-hacking-and-llm-based-p-hacking/) on newly collected data has answer **yes** for the paper. Leave the optional anonymous registry URL blank. The public Git record identifies authors. We knew the earlier neural results, test split and three 20-bin diagnostics before registration. Neither benchmark nor treatment is fresh. The two lexical tests were planned before fitting or scoring. No neural hypothesis test ran on partial data.

## Run record

- 01:28 Central. No new control fits yet (0/3) or count models (0/7). The original 24 Python cells and unfinished long-output judge rerun are out of scope. No new paid calls.
- 01:31 Central. Compared five input hashes to [the frozen plan](https://github.com/brando90/ZIP-FIT/commit/5df13bd66c798c5153e6f16f8f6059ee6837661e). The [selection audit](results/selection_audit.json) reproduced all three 20-bin matches. Their document-weighted distances ranged from 0.00780 to 0.00811, token-weighted distances from 0.00421 to 0.00443. All three additional exact controls have zero distance and match all 18,748 documents by length and source counts, with 8,239–8,292 documents in common with Zstandard.
- 01:35 Central. Seven of seven lexical fits completed on skampere3 using CPU only, program revision a15a83e. Python 3.12, Transformers 5.22.2, tokenizers 0.23.3, NumPy 2.3.5. All three receipt hashes matched after transfer. Replayed both tests from the complete problem vectors locally. No selection of seeds or endpoints.
- 01:44 Central. The [neural runner](run18.sh) at 36f1b62 verified all 11 model files, 82,516 compile cache keys and 11,278 judge cache keys on skampere3. Each control packed into 1,953 blocks of 1,024 tokens, of which the frozen schedule uses 1,952. The guard rejected occupied device 0 (92,142 MiB in use). Foreground controller 3571429 checks for unoccupied devices. No GPU allocation or scheduler job yet.
- 01:45 Central. [Independent full-count replay](replay_counts.py) reconstructed all 1,302 losses to within 6.22 × 10⁻¹⁵ nats per token. It separately tokenized the selected documents and verified joint counts by length and source. This replay used the same inputs and no additional statistical tests.
- 01:46 Central. Rebuilt the anonymous [eight-page article](../../paper_latex/DMLR_2026_ZipFit_v2/short/00_tmlr_zipfit_short_anon.pdf) (references on page 9), the 26-page anonymous journal revision, both 33-page named versions and the [17-page technical report](../../paper_latex/mega_tech_report/mega_tech_report.pdf). All three full source archives compiled in clean directories after extraction.
- 01:50 Central. [Stanford Claude review](qa/stanford_claude_light_12-31-2026.md) returned PASS_WITH_FIXES with zero critical issues. Clarified possible short shared fragments, the minimum simulated p-value, the original comparator and the consequence of missing judge verdicts.
- 01:52 Central. Matched all 498 historical control keys, rechecked 9,486 archived outputs (8,928 samples and 558 greedy outputs), and verified the [ten historical checksums](exp15.sha256) in the launch and scoring paths. No new judge calls.
- 01:54 Central. Pushed [the revised papers](https://github.com/brando90/ZIP-FIT/commit/dd060dd75c36fdccbbcf6409178f1f5ac6d06482) after fixing the review findings. Package tests passed 30/30, Experiment 18 tests 23/23 and Experiment 16 numerical checks 147/147. Replayed the 24 prior Python cells and verified 152 existing judge records. The anonymous body ends on page 8 and references begin on page 9. Full and short anonymous builds passed layout, reference and identity checks.
- 01:57 Central. [Controller 3571429](results/gpu_window_utc.txt) closed at 01:57:20. None of 13 checks on skampere3 found an empty device. A briefly free H200 on skampere2 lacked the prepared environment and was occupied by the next check. The last launch time reserved 680 seconds for a full run before the worker deadline. No new fits, scored samples or scheduler jobs. No changes to the registered tests.
- 01:58 Central. Confirmed no worker or inference server from this run and no generated files. Removed private node scratch and checked the original pool remained intact. New paid spend was $0.00.

## Reproduce and continue

Run [the offline verifier](verify_numbers.py) against the stored seven ordered selections and loss vectors. The [checkpoint](CKPT_exp18.md) has the host commands, prerequisites and harvest steps. The raw pool, original model outputs, compiler records and judge replies remain on the run host.

**Active job IDs:** none. No neural checkpoint was created. In a future run, start with the checkpoint's environment and `bash "$E/run18.sh" check`. Harvest with `find "$W/out/runs" -name generations.json -exec sha256sum {} +`. Run the primary analysis only after all three seeds, compilation and judging are complete.

**TLDR-end:** [ZIP-FIT: Experiment 18] Both lexical comparisons passed. The registered test of neural faithfulness remains open.
