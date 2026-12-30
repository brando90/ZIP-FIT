# PREREG — Experiment 17: Versioned-Cache `Qwen3.6-27B` Unparsed-Item Re-Judge (`max_new_tokens=2048`), Cross-Domain Target-Dictionary & `zip_fit` v1.1.0 HumanEval (`82/82`) Stress-Test, and Lean 4 Subpool Covariate Audit

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/PREREG.md>
**Date frozen:** 12-29-2026 (committed and pushed to `brando90/ZIP-FIT:main` prior to executing any Part A re-judging or Part B HumanEval fine-tuning/evaluation cells; `outputs_exist_at_freeze = false`)
**Owner:** Antigravity (`709690f6-7959-46c5-8515-0db47de8d95f`) for Brando Miranda
**Paper:** *ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment* (`arXiv:2410.18194`; Journal of Data-centric Machine Learning Research [`DMLR`] v2 / `arXiv` v3 / Transactions on Machine Learning Research [`TMLR`] Submission `#10742` / `R6xyADAmh5`)

---

## 1. Scientific Motivation & Reviewer-2 Risks Addressed

Two empirical gaps remain after Experiments 10–16 (`10e7bdc`):

1. **Part A — Resolving the `434` unparsed `Qwen3.6-27B` Lean 4 ProofNet# judge outputs (`Experiments 13 & 15`):**
   - In Experiment 13 (`experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/`) and Experiment 15 (`experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/`), `judge.py` decoded `Qwen/Qwen3.6-27B` with `enable_thinking=False`, `temperature=0.0`, and `max_tokens=512`, storing only `txt[-500:]` without logging output token counts or generation finish reasons. Across deduplicated `judge_cache` entries, `244 / 6,853` (`3.56% > 2.0%` gate, triggering Experiment 13's historical `INVALID (judge controls)` preregistered verdict) and `434 / 11,278` (`3.85%` across the unified 11-arm cache; `502 / 14,552 = 3.45%` of compiled $T=0.8$ sampled outputs) lacked a `VERDICT: FAITHFUL|UNFAITHFUL` match.
   - Experiment 16 bounded these missing verdicts mathematically via shared-key-consistent and per-arm outer adversarial imputation, but Reviewer-2 QA (`qa_personal_codex.md` items `C1, M3, M4`, `DMLR` v2 Section 8 Limitation #4, and `HONEST_VENUE_AND_AWARD_ASSESSMENT_12-28-2026.md`) identified a clean versioned-cache re-judge at a higher token limit (`max_new_tokens=2048`) with logged output token counts, truncation flags, and cross-engine determinism controls as the definitive empirical closure (while keeping the historical Experiment 13 `INVALID` verdict and original caches 100% untouched).

2. **Part B — Cross-Domain Target-Dictionary & `zip_fit` v1.1.0 Downstream Stress-Test on Frozen Disjoint `82/82` HumanEval (`Qwen/Qwen2.5-1.5B` LoRA × 3 seeds):**
   - In Section 7.1 (`Experiment 11`, disjoint `82/82` HumanEval on the 13-gram-decontaminated `47,072`-document Python pool), only pairwise `zipfit_gzip_l6` (`35.24%`), `zipfit_lz4_l0` (`33.35%`), and `zipfit_sym_gzip_l6` (`31.97%`) were evaluated—never testing Section 7.2's winning target-dictionary selectors (`zstd_dict_gain` and `zstd_dict_lenstrat`), exact `zstd`-histogram-matched random (`zstd_dict_lmr`), or the two new algorithms shipped in `zip_fit` v1.1.0 (`scoring_mode="zdict"` [`zlib_zdict_32k`, stdlib `32 KiB` raw-DEFLATE dictionary] and `compression_algorithm="lz4_block"` [`lz4_block_ncd`, headerless `LZ4.block` pairwise Normalized Compression Distance (`NCD`)]).
   - Testing these selectors under Experiment 11's frozen protocol on identical hardware (`mercury2` NVIDIA RTX A4000 Graphics Processing Units [`GPUs`]) settles a falsifiable domain-boundary question: **Do $O(N)$ target dictionaries (`zstd_dict_gain`, `zstd_dict_lenstrat`, `zlib_zdict_32k`) or headerless `lz4_block` recover beyond-length downstream Pass@1 on bimodal Python code, or does short-exercise subpool saturation (`python_code_instructions_18k_alpaca` vs. `codeparrot-clean-valid`) make bimodal general-purpose Python a genuine domain boundary where even target-dictionary compression matches length controls?** Either outcome removes any appearance of domain cherry-picking between Section 7.1 and Section 7.2.

3. **Part C — Deterministic CPU Subpool-and-Length Covariate Audit on the `114,656`-Document Lean 4 Pool:**
   - Quantifies exact Kolmogorov–Smirnov (`KS`) distance for a dedicated 20-bin `zstd_dict_lmr` control (closing Experiment 15 Caveat #3, where `length_matched_random` matched `zipfit_gzip_l6` at `KS = 0.0736`), decile-by-decile token-length balance, and between-subpool (`Lean-Workbook` vs. `Herald_statements`) vs. within-subpool variance decomposition across `zstd_dict_gain`, `zstd_dict_lenstrat`, `zlib_zdict_32k`, `lz4_block`, and `zipfit_gzip_l6` (addressing `qa_personal_codex.md` `M12`).

---

## 2. Part A Protocol — Versioned-Cache `Qwen3.6-27B` Re-Judge (`max_new_tokens=2048`)

### 2.1 Frozen Read-Only Inputs & Immutability Rule
- Original caches `/lfs/skampere3/0/brando9/zipfit_exp13/out/judge/judge_cache.jsonl` (`6,853` unique items, `244` unparsed) and `/lfs/skampere3/0/brando9/zipfit_exp15/out/judge/judge_cache.jsonl` (`11,278` unique items, `434` unparsed: `425` `candidate`, `7` `control_corrupt`, `2` `control_gold`) are **strictly read-only**.
- All new judge outputs are written exclusively to versioned artifacts under `experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results/` (and scratch `/dfs/scratch0/brando9/zipfit_exp17/partA_rejudge/`). Historical Experiment 13 (`INVALID (judge controls)`) and Experiment 16 adversarial tables remain intact in the record.

### 2.2 Exact Model, Prompt, and Decoding Settings
- **Judge model:** `Qwen/Qwen3.6-27B`, exact HuggingFace snapshot `6a9e13bd6fc8f0983b9b99948120bc37f49c13e9` (`Qwen3_5ForConditionalGeneration`, `dtype=torch.bfloat16`, identical weights to Experiments 13 and 15).
- **Serving & hardware:** `transformers==5.24.1` (`accelerate==1.16.0`, `torch==2.6.0+cu124`, `device_map="auto"`) sharded across `6` idle NVIDIA RTX A4000 GPUs on `mercury2.stanford.edu` (`CUDA_VISIBLE_DEVICES=1,2,3,4,5,6`).
- **Exact prompt template (byte-identical to `experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/judge.py`):**
  ```text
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
- **Chat template & decoding:** `tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True, enable_thinking=False)` (verified byte-identical prefix `'<|im_start|>user\n...<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'`), deterministic greedy decoding (`do_sample=False`), **`max_new_tokens=2048`** (`4x` Experiment 13/15's `512` cap).
- **Parser:** Exact regex `re.search(r"VERDICT:\s*\**\s*(FAITHFUL|UNFAITHFUL)", txt)` (using the last match if multiple appear after `VERDICT:`, and logging both first-match and last-match parity; `judge.py` uses `re.search`, which serves as the primary frozen parser). Every record logs `key`, `id`, `kind`, `input_tokens`, `output_tokens`, `exceeded_512_tokens` (`output_tokens > 512`), `finish_reason` (`"eos"` vs. `"length"`), `parsed`, and `faithful`.

### 2.3 Cross-Engine Determinism & Control Gates (`G17A`)
1. **`G17A-parity` (`120`-item stratified cross-engine parity check):** Draw a deterministic stratified sample (`random.Random(20261229)`) of `120` already-parsed items from the unified `11,278`-item cache (`30` `candidate` judged `FAITHFUL`, `30` `candidate` judged `UNFAITHFUL`, `20` `control_gold`, `20` `control_mismatch`, `20` `control_corrupt`) and score them with the `mercury2` `transformers` bf16 greedy pipeline.
   - **Pass criterion:** Binary verdict agreement **`>= 95.0%` (`>= 114 / 120`)** and **Cohen's $\kappa \ge 0.90$** against archived `skampere3` `vLLM 0.34.0` verdicts. Also report Pearson $r$, Spearman $\rho$, Kendall $\tau_b$, Intraclass Correlation Coefficient `ICC(A,1)` and `ICC(C,1)`, Mean Absolute Error (`MAE`), and mean bias (`transformers - vLLM`).
2. **`G17A-controls` (Unified post-rejudge control gate across all `11,278` items):**
   - **Pass criteria:** `gold_faithful_rate >= 0.95`, `mismatch_faithful_rate <= 0.02`, `corrupt_faithful_rate <= 0.05`, and **residual unparsed rate `<= 0.020` (`<= 2.0%`)** on both Experiment 13's `6,853` items and the `11,278`-item union.

### 2.4 Part A Preregistered Hypotheses & Statistical Analysis
- **`H17A-1` (Output-length truncation mechanism):** `>= 80.0%` (`>= 348 / 434`) of previously unparsed items parse cleanly at `max_new_tokens=2048` with `output_tokens > 512`, lowering residual unparsed rates below `2.0%`.
- **`H17A-2` (Amendment-A1 5-contrast primary family under resolved verdicts):** Merging the `434` versioned re-judge verdicts with the `10,844` archived parsed verdicts (`v2` resolved cache; any residual unparsed items `< 2.0%` retain `False` with adversarial bounds also reported), run `50,000`-resample paired problem bootstrap over the `n = 186` ProofNet#-test problems (seed-averaged across `seeds 42, 43, 44`, Phipson–Smyth finite-sample two-sided $p = \min(1, 2(k+1)/(B+1))$, RNG seed `20261229`) with **Holm–Bonferroni adjustment across Amendment A1's exact 5-contrast primary family**:
  1. `embedding_knn - zipfit_gzip_l6`
  2. `embedding_knn - random`
  3. `zstd_dict_lenstrat - random`
  4. `zstd_dict_gain - length_matched_random`
  5. `zstd_dict_gain - zstd_dict_lenstrat`
  - **Confirmation criterion for `H17A-2`:** Both `zstd_dict_gain - length_matched_random` and `zstd_dict_lenstrat - random` satisfy `Holm_5 p < 0.05`, `>= +1.5 pp` absolute gain, `>= +25%` relative gain, and `3/3` positive seeds.
- **`H17A-3` (Resolved sensitivity of Experiment 13 contrasts):** Report resolved `zipfit_gzip_l6 - length_matched_random` and `zipfit_gzip_l6 - gzip_level0_control` deltas, `95%` confidence intervals (`CIs`), and Phipson–Smyth $p$-values while keeping Experiment 13's historical `INVALID` gate status explicitly labeled.

---

## 3. Part B Protocol — Cross-Domain Target-Dictionary & `zip_fit` v1.1.0 Stress-Test on Disjoint `82/82` HumanEval

### 3.1 Frozen Split, Pool, and Token Budget (Byte-Identical to Experiment 11)
- **Split (`experiments/11_tmlr_major_revision_phase1_start_29Nov2026/splits/humaneval_split.json`):** `82` HumanEval-A selection targets (`A_ids_sha256 = 338abeb2...`, `A_content_sha256 = 93794061...`) and `82` strictly disjoint HumanEval-B test problems (`B_ids_sha256 = a03fae10...`, `B_content_sha256 = 8522c346...`). All four SHA-256 digests are asserted at runtime before selection and before evaluation.
- **Pool:** First `30,000` files of `codeparrot/codeparrot-clean-valid` + all `18,612` rows of `iamtarun/python_code_instructions_18k_alpaca` (`# <instruction>\n[# Input: ...]\n<output>\n`), truncated to `4,096` characters, `< 64` non-whitespace chars dropped, exact-deduplicated by whitespace-normalized SHA-256, and 13-gram decontaminated against all `164` HumanEval `prompt + canonical_solution` texts (`47,072` kept documents, `24,655,941` truncated Qwen2.5 tokens).
- **Budget:** `2,000,000` Qwen2.5 tokens (`MAX_TOK_PER_DOC = 1024`, greedy `fill_budget` down each ranking).

### 3.2 Arms (`8` Arms × `3` Seeds `[42, 43, 44]` = `24` Cells on Identical `mercury2` RTX A4000 Hardware)
1. **`zstd_dict_gain`:** Zstandard target dictionary trained exclusively on the `82` HumanEval-A target texts (`zstd.train_dictionary(112640, target_samples)`), compressed at `level=3`, ranked by `(C_raw(x) - C_dict(x)) / max(C_raw(x), 1)`.
2. **`zstd_dict_lmr`:** Stochastic 20-bin token-length-matched random control (`seeds 42, 43, 44`) matched to `zstd_dict_gain`'s selected document token-length distribution (`s11.length_matched(sel_zstd_dict_gain, ntok, 2_000_000, seed, n_bins=20)`).
3. **`zstd_dict_lenstrat`:** `100`-bin pool-length-stratified `zstd_dict_gain` (`select15.strat(zstd_gain, ntok, 2_000_000, top=True)`), matching uniform `random`'s token-length distribution across both `Alpaca` and `CodeParrot` length strata.
4. **`zlib_zdict_32k`:** `zip_fit` v1.1.0 `compute_zdict_gain(texts, targets, compress_level=1, max_dict_bytes=32768, filter_empty=False)` ($O(N)$ standard-library `32 KiB` raw-DEFLATE dictionary per-UTF8-byte gain `(C_raw(x) - C_D(x)) / |x|_UTF8`).
5. **`lz4_block_ncd`:** `zip_fit` v1.1.0 headerless `LZ4.block` (`level=0`) pairwise NCD alignment `1 - mean_{t in A} NCD_lz4_block(x, t)`.
6. **`zipfit_gzip_l6`:** Same-hardware `mercury2` replication of Experiment 11's primary pairwise `gzip-6` NCD (`1 - mean_{t in A} NCD_gzip6(x, t)`).
7. **`random`:** Same-hardware `mercury2` replication of Experiment 11's uniform random permutation (`seeds 42, 43, 44`).
8. **`base`:** Same-hardware `mercury2` untuned `Qwen/Qwen2.5-1.5B` baseline (`seeds 42, 43, 44`).

### 3.3 Model, Fine-Tuning, and Decoding Settings
- **Base checkpoint:** `Qwen/Qwen2.5-1.5B` (snapshot `8faed761d45a263340a0528343f099c05c9a4323`), `dtype=torch.bfloat16`.
- **LoRA & optimizer:** Exact `Experiment 11` `train_and_eval.py` architecture (`r=64, lora_alpha=128, lora_dropout=0.05` on `q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`; `AdamW lr=2e-4, weight_decay=0.0`; `5%` warmup + cosine schedule; `max_grad_norm=1.0`; packed `SEQ=1024` blocks with EOS).
- **Hardware batch factorization (documented before runs):** Microbatch `bs=4` × gradient accumulation `ga=4` (`bs * ga = 16` sequences = `16,384` tokens/step × `122` steps = **`1,998,848` trained tokens per run**), mathematically identical in effective batch size, sequence draw order, step count, and token budget to Experiment 11's `bs=8, ga=2`, verified to run at `11,570 MiB` peak VRAM on `16,376 MiB` NVIDIA RTX A4000 GPUs (`mercury2`).
- **Evaluation (`HumanEval-B`, `n = 82` held-out tasks):** Exact `Experiment 11` `evaluate()`: canonical-solution positive control check first, then greedy (`T=0.0, max_new_tokens=384`) + `n=20` sampled completions (`T=0.8, top_p=0.95, max_new_tokens=384`), standard `STOP` strings, `10.0 s` subprocess timeout (`PYTHONHASHSEED=0`), unbiased `Pass@1` (`n=20`, primary metric), `Pass@10` (`n=20`), `greedy_pass@1`, and canonical-solution token-level Cross-Entropy (`CE`).

### 3.4 Part B Primary Holm-Controlled Family & Decision Rules
Using `50,000`-resample paired bootstrap over the `n = 82` held-out HumanEval-B problems (seed-averaged per problem across seeds `42, 43, 44`, Phipson–Smyth two-sided $p = \min(1, 2(k+1)/(B+1))$, RNG seed `20261229`), we apply **Holm–Bonferroni multiple-comparison correction across 5 primary `Pass@1` contrasts**:
1. **`H17B-1` (`zstd_dict_gain - zstd_dict_lmr`):** Trained `zstd` target dictionary vs. its own exact 20-bin token-length-matched random control.
2. **`H17B-2` (`zstd_dict_lenstrat - random`):** `100`-bin pool-length-stratified `zstd` target dictionary vs. uniform `random` (unsaturated multi-length pool comparison).
3. **`H17B-3` (`zstd_dict_gain - zipfit_gzip_l6`):** Trained $O(N)$ `zstd` target dictionary vs. $O(N \times n)$ pairwise `gzip-6` NCD.
4. **`H17B-4` (`zlib_zdict_32k - zipfit_gzip_l6`):** `zip_fit` v1.1.0 shipped stdlib `32 KiB` raw-DEFLATE `scoring_mode="zdict"` vs. pairwise `gzip-6` NCD.
5. **`H17B-5` (`lz4_block_ncd - zipfit_gzip_l6`):** `zip_fit` v1.1.0 shipped headerless `lz4_block` NCD vs. pairwise `gzip-6` NCD.

- **Decision rule per contrast:**
  - **SUPPORTED:** `Holm_5 p < 0.05` (`95% CI` strictly above `0`) AND `3/3` seeds positive.
  - **NULL / NOT SUPPORTED:** `Holm_5 p >= 0.05` (reported alongside `90% CI` Two One-Sided Tests [`TOST`] equivalence bounds at `±2.0 pp`).
  - **REFUTED (negative):** `Holm_5 p < 0.05` in the negative direction.
- **Cross-cluster hardware parity check (non-gating diagnostic):** Compare `mercury2` `zipfit_gzip_l6`, `random`, and `base` (`3` seeds each) against Experiment 11's archived Sherlock means (`35.24%`, `31.20%`, `31.40%`). All primary inference uses the same-hardware `mercury2` paired differences.
- **Secondary / exploratory metrics (clearly labeled exploratory):** `Pass@10`, `greedy_pass@1`, canonical-solution `CE`, `zlib_zdict_32k - zstd_dict_lmr`, `lz4_block_ncd - zstd_dict_lmr`, two-level `(seed x problem)` cluster bootstrap, and subpool (`Alpaca` vs. `CodeParrot`) selection saturation accounting.

---

## 4. Part C Protocol — Deterministic CPU Subpool & Length-Covariate Audit (`114,656`-Doc Lean 4 Pool)

- Executed on `skampere3` CPU (`0` GPUs, read-only `/lfs/skampere3/0/brando9/zipfit_exp13/out` & `zipfit_exp15/out`):
  1. Construct exact 20-bin `zstd_dict_lmr` (`seeds 42, 43, 44`) matched to `zstd_dict_gain` on Qwen2.5 Byte-Pair Encoding (`BPE`) `ntok.npy` and measure `KS(zstd_dict_gain, zstd_dict_lmr)` vs. `KS(zstd_dict_gain, length_matched_random) = 0.0736`, decile-by-decile token proportions, and Jaccard overlap.
  2. Score `lz4_block` (single-thread / multi-worker CPU subset + full-pool `zlib_zdict_32k` and `zstd_dict_gain`) and decompose variance ($R^2$ and within-subpool Spearman $\rho$ with length and with `bge-base-en-v1.5`) separately inside `Lean-Workbook` and `Herald_statements` to quantify subpool-shift vs. within-subpool alignment.
