# Does Zstandard transfer beyond its own length profile? (12-31-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/18_lean4_zstd_matched_control_start_31Dec2026/PREREG.md>

**TLDR.** As of 12-31-2026, freeze one new neural control and a separate lexical diagnostic. The latter cannot resolve the neural comparison. Base revision f74164631139dc4b956632fbf912ccf0c1a02e99 fixes every inherited script, template and historical result below. No Experiment 18 model fits, new selections, outcome scores or statistical tests have run. Do not amend this file.

## Disclosure for the International Conference on Machine Learning 2027

**Does the paper use analyses or tests on newly collected data? Yes.** We collect model outputs and machine judgments, including synthetic continuations. No new human ratings. **Preregistration** is partial. This Git record precedes the new runs, including the diagnostic. No independent anonymous registry deposit is claimed. The benchmark, previous results, Zstandard selection, and Experiment 17's three approximate matches and summary statistics were known. The favorable Experiment 15 contrast motivated this test on the same problems. This is a targeted follow-up with a historical comparator, not independent replication or retrospective registration of that contrast. Report both families, every sign, omissions and deviations, including resource stops, in results.md. No tuning, optional sample extension, endpoint replacement or interim efficacy tests. See the [chairs' guidance](https://blog.icml.cc/2026/12/28/introducing-protections-against-p-hacking-and-llm-based-p-hacking/).

## Frozen inputs and assignment

Use 114,656 documents, 185 ProofNet# validation targets and all 186 test problems. Require SHA-256 in that order for Experiment 15 data, then Experiment 13 lengths and Experiment 15 Zstandard ordered IDs file.

```
985ec9e915f122f18a593b7a1999a0105a3803f5ccda39751234aaa060dee21f  pool.jsonl
7f9af991c026498aabff5ef04c860f95a7399e9fcc493a1da5b277bd59f18326  target_valid.jsonl
284026407ec6356a17eec2da7145861e8599baf2f0e760a866256f9a482164fd  eval_test.jsonl
466477b4c180854bb73cc07f6d700f4f8bc737a4b4a076e91b737f47031e08e0  ntok.npy
e2c0788fdea8b03477d501897df4cda745da40bd061c7013302706c5c2261294  zstd_dict_gain.json
```

Use seeds 42, 43, 44. Reconstruct the control from Experiment 17 Part C1 by calling Experiment 11 select_and_diagnose.length_matched on Experiment 15 zstd_dict_gain IDs, lengths, budget 2,000,000, seed and n_bins=20. Require agreement with all three archived counts, tokens and empirical length distances. This follows shuffled reference bins until reaching budget, so marginal lengths need not match exactly. Retain overlaps. Do not reselect the historical treatment. Document selection hashes, lengths, overlap, source mix, and token-weighted and document-weighted Kolmogorov–Smirnov distances. These are deterministic checks.

## H18, sole primary hypothesis

Zstandard minus its own 20-bin control improves mean judged faithful@1. Compare the archived three Experiment 15 zstd_dict_gain runs to **only** three new zstd_dict_lmr runs. Reuse the unchanged Experiment 13 train_save.py, common.py, gen_vllm.py, lean_check.py and judge.py, and Experiment 11 train_and_eval.py. Model Qwen/Qwen2.5-7B revision d149729398750b98c0af14eb82c78cfe92750796, bfloat16. Retain the original document order in each selection, each document truncated to 1,024 tokens before end-of-text. Shuffle packed blocks as in the trainer. Low-rank adaptation rank 64, scale parameter 128, dropout 0.05 on q/k/v/o and gate/up/down projections, AdamW, learning rate 0.0002 with 6 warmup steps and cosine decay, clip 1, batch 4 accumulated 4 times, 122 updates of 16,384 tokens. Expected loss declines from the initial step to below 2 nats, a diagnostic only. Use a free device with sufficient memory, prefer original B200. Record platform differences. No quantization, smaller model, seed swap or partial fit counts.

Exact prompt is common.eval_prompt(nl), Python literal `"Natural language statement:\n" + nl.strip() + "\nLean 4 formal statement:\n"`. Training appends the stripped Lean statement ending in `:=` then `" by sorry\n"`. vLLM bfloat16, context 2,048, seed equal to training seed. One greedy output at temperature 0 and 16 samples at temperature 0.8, top-p 0.95, maximum 256 new tokens, stop at `"\nNatural language statement:"` or `"\n\n"`. Apply common.extract_statement unchanged. Lean 4.18.0 with Mathlib, automatic implicit declarations disabled, 120 s timeout. Invalid shapes, compile failures, timeouts and unparsed verdicts score zero. Infrastructure gaps block the estimate.

Judge Qwen/Qwen3.6-27B revision 6a9e13bd6fc8f0983b9b99948120bc37f49c13e9 via vLLM, bfloat16, context 4,096, seed 0, greedy, 512 tokens, no thinking. One user turn, chat generation prompt, no system message. Exact judge.py TEMPLATE below with trimmed natural language, common.strip_header(formal) + " by sorry" and extracted candidate. Reuse original 512-token caches by key, preserve all old bytes. No Experiment 17 reruns.

```
You are checking a Lean 4 autoformalization.

Natural-language statement:
{nl}

Reference Lean 4 formalization (known correct):
{gold}

Candidate Lean 4 formalization:
{cand}

Question: Is the candidate a faithful formalization of the natural-language statement, i.e. logically equivalent to the reference up to renaming, notation, or harmless restatement, with the same objects, hypotheses, quantifiers and conclusion? A candidate that is weaker, stronger, trivial, about different objects, or missing/adding hypotheses is UNFAITHFUL.
Reply in exactly this format:
REASON: <one or two sentences>
VERDICT: FAITHFUL or UNFAITHFUL
```

For each arm average 16 binary successes per seed then three seeds per problem (8,928 samples per arm). Require complete coverage of all keys, not all parseable. Report control rates, unique unparsed fraction (combined candidate and control keys), compile rates and per-seed differences. A missing verdict sensitivity bound assigns each unparsed key a single value minimizing the difference over both arms. Support requires a positive lower 95% interval endpoint, two-sided p below 0.05 (one primary, no multiplicity correction), positive differences in all three seeds, at least 1.5 percentage points and at least 25% relative to max(control rate, 0.05). Require at least 95% gold acceptance, at most 5% mismatches and 5% corrupt acceptances, less than 2% unparsed and a positive adverse bound for an unqualified judge-based claim. Otherwise label the result inconclusive or descriptive and preserve the original judge failure. A positive contrast cannot isolate presentation order or establish human agreement.

## L18, prespecified secondary family of two lexical tests

Fit a fixed five-gram language model on each selection. Test if Zstandard lowers held-out formal-token cross-entropy versus (1) its 20-bin control, (2) random sampling without replacement within each exact pair of capped token count and source, drawing the same count as Zstandard. For (2) use NumPy default_rng(seed), sorted (length, source) cells, pool order within cell, permute the entire cell then take the required prefix for occupied cells. Include originals among candidates. Preserve joint counts exactly. Train the deterministic treatment once and each control three times. These seven count fits have no generation, prompt search, neural adaptation or judge.

Use the same Qwen tokenizer without added special tokens, first 1,024 tokens plus end-of-text per training document. Count all within-document transitions with zero to four previous tokens, no cross-document context. Start with uniform probability over len(tokenizer). For history lengths k from 0 up to 4 available, update p to (count(history, token) + 5 p)/(count(history) + 5). No test adaptation. Score the exact test prompt followed by the separately tokenized gold suffix common.strip_header(formal) + " by sorry\n", suffix only, no end-of-text. Average natural negative log probabilities within each problem, equally over seeds, then equally over problems. Define benefit as **control minus Zstandard** in nats per token. Require positive benefit, positive lower confidence limit, all three seed signs positive and Holm-adjusted p below 0.05 for each claim. Report both regardless of outcomes. These are tests of local token prediction, not semantic translation. In particular, a four-token history cannot generally condition on the English statement.

## Inference and stopping

For each complete family, paired percentile 95% intervals over 50,000 problem bootstrap samples (NumPy default_rng(20261231), integers 0 through 185, 186 per sample, test file order). Two-sided paired randomization p for zero difference under sign exchangeability, 50,000 independent sign vectors via default_rng(20261230). Use 2 × integers(0,2) − 1, absolute means at least the observed absolute mean minus 1e−12, add one to numerator and denominator. Use the same draws across contrasts. Holm step-down within L18 only. Intervals are marginal, conditional on fixed data, seeds and models. No exclusions. No significance decision from incomplete families. Keep problem-level statistics without raw text.

Stop new cluster checks at minute 45, checkpoint completed cells and preserve command and job identity. Retry only infrastructure failures with identical settings. No additional paid calls. Never use the lexical result to pass H18.
