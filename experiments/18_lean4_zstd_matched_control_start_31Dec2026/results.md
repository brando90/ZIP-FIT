# ZIP-FIT on Lean 4 with Zstandard’s own length control (12-31-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/18_lean4_zstd_matched_control_start_31Dec2026/results.md>

**TLDR.** As of 12-31-2026, training a five-gram model on Zstandard’s selection reduced loss on held-out Lean statements by 0.239 nats per token even after matching both length and source. **The primary 7B comparison remains open (0/3 completed control fits).** The lexical model sees only four previous tokens and cannot establish semantic faithfulness.

[Companion Google Doc](https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.a3b7sbqglmer) · [Frozen plan](PREREG.md) · [Per-problem losses](results/lexical_losses.json) · [Computed contrasts](results/lexical_report.json) · [Ordered pool indices](results/ordered_indices.npz)

## Can document length and source explain the lexical advantage?

We trained one model on the fixed Zstandard selection and one on each of six random controls. We scored the reference formal statement after its English prompt with the Qwen2.5 tokenizer, giving each of 186 ProofNet# problems equal weight. There were 13,883 reference tokens per fit. The two comparisons share their treatment. Benefits are control loss minus Zstandard loss in natural logarithm units per token. Lower loss is better.

| Random control | Mean loss | Benefit [95% interval] | Benefits by seed 42, 43, 44 | Problems won / tied / lost | Holm p |
|---|---:|---:|---|---:|---:|
| 20 length bins | 5.38045 | +0.25227 [0.20470, 0.30129] | +0.27685, +0.21649, +0.26347 | 148 / 0 / 38 | 0.000040 |
| Exact length and source | 5.36705 | +0.23887 [0.18997, 0.28780] | +0.23587, +0.22935, +0.25140 | 146 / 0 / 40 | 0.000040 |

Zstandard loss was 5.12818. Both tests met the [registered secondary criteria](PREREG.md). We averaged the three control seeds within each problem before drawing 50,000 paired bootstrap samples. The intervals condition on these selections and problems as the sampling units. In each two-sided sign-flip test of zero paired difference, 0/50,000 random draws were as extreme as observed. The plus-one p-value is 1/50,001 before Holm adjustment across two tests. The tests provide no evidence about unseen training seeds, new benchmarks or human agreement.

For the stricter comparison, each draw preserved the count in every observed (capped token length, source) pair, including 14,600 Herald and 4,148 Lean-Workbook documents. All four sets had 2,000,041 tokens. A common history such as the end of a Lean declaration can be predictable without a faithful translation of the English problem. The old 7B estimate of +1.85 percentage points still compares with gzip’s length profile. We cannot transfer either lexical effect size to that estimate.

## Statistical disclosure

The [ICML 2027 question](https://blog.icml.cc/2026/12/28/introducing-protections-against-p-hacking-and-llm-based-p-hacking/) on newly collected data has answer **yes** for the paper. Leave the optional anonymous registry URL blank. The public Git record identifies authors. We knew the earlier neural results, test split and three 20-bin diagnostics before registration. Neither benchmark nor treatment is fresh. The two lexical tests were planned before fitting or scoring. No neural hypothesis test ran on partial data.

## Run record

- 01:28 Central. No new control fits yet (0/3) or count models (0/7). The original 24 Python cells and unfinished long-output judge rerun are out of scope. No new paid calls.
- 01:31 Central. Compared five input hashes to [the frozen plan](https://github.com/brando90/ZIP-FIT/commit/5df13bd66c798c5153e6f16f8f6059ee6837661e). The [selection audit](results/selection_audit.json) reproduced all three 20-bin matches. Their document-weighted distances ranged from 0.00780 to 0.00811, token-weighted distances from 0.00421 to 0.00443. All three additional exact controls have zero distance and match all 18,748 documents by length and source counts, with 8,239–8,292 documents in common with Zstandard.
- 01:35 Central. Seven of seven lexical fits completed on skampere3 using CPU only, program revision a15a83e. Python 3.12, Transformers 5.22.2, tokenizers 0.23.3, NumPy 2.3.5. All three receipt hashes matched after transfer. Replayed both tests from the complete problem vectors locally. No selection of seeds or endpoints.
- 01:44 Central. The [neural runner](run18.sh) at 36f1b62 verified all 11 model files, 82,516 compile cache keys and 11,278 judge cache keys on skampere3. Each control packed into 1,953 blocks of 1,024 tokens, of which the frozen schedule uses 1,952. The guard rejected occupied device 0 (92,142 MiB in use). Foreground controller 3571429 checks for unoccupied devices. No GPU allocation or scheduler job yet.
