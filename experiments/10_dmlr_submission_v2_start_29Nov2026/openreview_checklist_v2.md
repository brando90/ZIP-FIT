# OpenReview Form Answers — `ZIP-FIT` DMLR v2 (`experiments/10_dmlr_submission_v2_start_29Nov2026`)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/10_dmlr_submission_v2_start_29Nov2026/openreview_checklist_v2.md>
**As of:** 12-28-2026 (`DMLR_2026_ZipFit_v2`, updated with `Exps 11–16` deconfounded downstream validation, claim-scope fixes, and `zip-fit` v1.1.0 provenance note)
**Target Venue:** Journal of Data-centric Machine Learning Research (DMLR) — <https://openreview.net/group?id=DMLR>

**TLDR:** Complete OpenReview DMLR form answers for **ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment** (`00_dmlr_zipfit_v2.pdf`, `31` pp., `0` errors / `0` undefined references / `0` overfull boxes), including exact `01_abstract.tex` copy, all 7 Stanford authors, Data-centric scope statement, full prior-publication + concluded Transactions on Machine Learning Research (TMLR) `#10742` / International Conference on Learning Representations (ICLR) rejection disclosures, qualified GitHub v1.1.0 code availability (flagging stale Nov. 2024 Python Package Index [`PyPI`] `1.0.8`/`1.0.9` wheels pending maintainer upload), and the 7 human-only gates (`⚠`: login if needed, historical HuggingFace token revocation, 7-author consent, named discussion-window owner, Funding, Competing interests / 3-year conflicts, and final Submit click).

---

## Pre-Flight Files to Upload
- **PDF:** [00_dmlr_zipfit_v2.pdf](file:///Users/brandomiranda/ZIP-FIT/paper_latex/DMLR_2026_ZipFit_v2/00_dmlr_zipfit_v2.pdf) (`31` pages, single-blind with all 7 Stanford authors on page 1)
- **Clean Source Archive (if requested):** `paper_latex/DMLR_2026_ZipFit_v2_source.tar.gz`

---

## Title
```text
ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment
```

## Abstract (Verbatim from `paper_latex/DMLR_2026_ZipFit_v2/01_abstract.tex`)
```text
Task-aware data selection is crucial for adapting language models (LMs) to specialized domains, yet existing approaches either ignore the target distribution, require graphics processing unit (GPU) embedding or gradient computation, or rely on hashed n-gram counts. Prior compression-selection work treats pairwise Normalized Compression Distance (NCD) with standard lossless compressors (Lempel–Ziv 4 [LZ4] or gzip) as a direct proxy for structural task alignment. We present ZIP-FIT alongside a mechanistic and preregistered multi-seed deconfounding study showing when compression selection acts purely as a length filter and when target-dictionary compression recovers genuine beyond-length signal. In web-polluted pools (Colossal Clean Crawled Corpus [C4], WikiText), ZIP-FIT accelerates cross-entropy (CE) convergence over Data Selection via Importance Resampling (DSIR) and task-agnostic Document De-Duplication and Diversification (D4) across five model-task pairs (13.79%–85.11% fewer tokens to DSIR's minimum CE; 32s–85s on central processing unit [CPU] vs. 97s DSIR and 5h–19h D4 and Low-rank gradiEnt Similarity Search [LESS]), while our audit of legacy Gemma2-2B HumanEval Pass@k (18.86% Full Fine-Tuning [FT] vs. 18.06% LESS; 12.19% 4-bit Quantized Low-Rank Adaptation [QLoRA] vs. 9.14% DSIR; DSIR leading Pass@10 at 44.27% vs. 41.78%) discloses single-seed noise and n=164 (50%) target-to-test overlap. Proving an exact NCD header floor and length-ratio ceiling, we show why framed gzip-1/LZ4-0 mixed-length area under the receiver operating characteristic curve (AUROC) drops from 1.0000 to 0.5694, whereas headerless LZ4.block (0.9982 AUROC, still O(N x n) pairwise) removes header inflation and asymmetric O(N) raw-DEFLATE target-dictionary (zdict) per-byte gain (1.0000 AUROC, 68.9x faster than gzip-1 in our N=400, n=185 microbenchmark) preserves cross-length domain separation despite per-byte gain decay. In preregistered 13-gram-decontaminated 3-seed LoRA fine-tuning (2M tokens), gzip-6 NCD on disjoint 82/82 HumanEval (Qwen2.5-1.5B) beats Best Matching 25 (BM25; +5.39 percentage points [pp]) solely via length (-1.00 pp vs. length-matched random; -2.42 pp vs. store-only gzip-0, Holm p=0.0036), whereas on 114,656-document Lean 4 ProofNet# (Qwen2.5-7B, n=186, strict autoImplicit false compilation + blinded Qwen3.6-27B faithfulness judge, 3.56%–3.87% 512-token judge truncation), a 52 KB trained Zstandard (zstd) target dictionary (0.98s CPU, 41.4x faster than gzip-6 NCD) achieves 7.00% faithful@1 (+1.85 pp over length-matched random, Holm p<0.0001), 100-bin length-stratified zstd dictionary beats random by +1.92 pp (Holm p<0.0001; surviving worst-case adversarial truncation bounds at Holm p <= 0.0096), and 110M-parameter BAAI/bge-base-en-v1.5 nearest-neighbor retrieval (155.7s GPU, 5.63%) beats random (+1.74 pp) without outperforming CPU compression (-3.25 pp lower compile@1, Holm p=0.0004).
```

## Authors (Single-Blind, OpenReview Profile Required Per Author `⚠`)
1. Elyas Obbad (Stanford University, Computer Science)
2. Brando Miranda (`brando9@stanford.edu`, Stanford University, Computer Science)
3. Iddah Mlauzi (Stanford University, Computer Science)
4. Rylan Schaeffer (Stanford University, Computer Science)
5. Kamal Obbad (Stanford University, Biophysics Program, School of Medicine)
6. Suhana Bedi (Stanford University, Biomedical Data Science, School of Medicine)
7. Sanmi Koyejo (Stanford University, Computer Science)

`⚠` **Human-only gates before submission:**
1. Confirm all 7 OpenReview profiles exist and explicit 7-author consent (especially first author Elyas Obbad and advisor Sanmi Koyejo) is obtained on the reframed length-confound + target-dictionary findings and legacy `n=164` disclosure.
2. Designate a **named discussion-window owner** (with calendar reminders across DMLR's 4–10 month review cycle) so this submission never repeats TMLR `#10742`'s zero-reply abandonment.
3. Verify revocation of the historical Nov. 2024 HuggingFace token from `experiments/rebuttals/zipfit/ft_and_eval.py` git history at <https://huggingface.co/settings/tokens>.

## Keywords
```text
data selection, data quality, lossless compression, normalized compression distance, target-dictionary compression, task-aware fine-tuning, autoformalization, code generation, large language models
```

## Data-Centric Scope Statement (DMLR Requirement)
```text
ZIP-FIT is a data-selection framework that selects fine-tuning examples by measuring compression-based alignment between candidate data and a small target validation set using CPU-only lossless compression. Beyond empirical fine-tuning comparisons across Autoformalization and Python code generation, this v2 manuscript contributes a quantitative data-centric mechanistic and deconfounding study—isolating framing headers, sequence-length ratio bounds, lexical term frequency-inverse document frequency (TF-IDF) and Best Matching 25 (BM25) controls, leave-one-out (LOO) leverage diagnostics, 13-gram benchmark decontamination and target-overlap leakage audits, length-matched random and store-only gzip-0 controls, O(N) target-dictionary compression (zlib zdict and trained zstd dictionaries), and 110M-parameter dense neural retrieval (BAAI/bge-base-en-v1.5) comparisons.
```

## Prior-Publication, Extended-Submission & Prior-Review Disclosure (Transparent)
```text
Preprint & Non-Archival Workshop History:
- arXiv preprint (non-archival): https://arxiv.org/abs/2410.18194.
- Extended-submission rule (>=30% new content over workshop poster): Yes, this manuscript extends "ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment for Code" (poster at the International Conference on Machine Learning [ICML] 2025 DataWorld workshop, https://icml.cc/virtual/2025/48702), which covered only the legacy code-generation subset. The DMLR v2 submission adds: Autoformalization experiments (§4–§5), observational correlation + leave-one-out leverage diagnostics (§3), misalignment filtering (§5), legacy HumanEval Full FT/LESS/QLoRA comparisons with n=164 split-overlap disclosure (§4.2), a systematic 17-method CPU lossless-mechanics, framing-header, length-ceiling, and O(N) target-dictionary (zdict) study (§6), and preregistered 13-gram-decontaminated 3-seed downstream fine-tuning experiments across disjoint 82/82 HumanEval (Qwen2.5-1.5B, 11 arms + 48,600-doc leakage audit) and 114,656-doc Lean 4 ProofNet# (Qwen2.5-7B, 11 arms including length-stratified NCD, 52 KB zstd target dictionaries, and 110M-parameter BAAI/bge-base-en-v1.5 dense retrieval with strict autoImplicit false Lean 4 compilation and adversarial missing-label bounds, §7).

Concluded Archival Submissions (Verify Zero Concurrent Archival Submissions Before Clicking Submit):
- ICLR 2025 full submission (https://openreview.net/forum?id=4JBEpP6eRS): Rejected (8/6/3/1).
- ICLR 2026 code-focused submission (https://openreview.net/forum?id=WgZ9C4q9nH): Concluded (2/4/6/6/4).
- TMLR Submission #10742 (https://openreview.net/forum?id=R6xyADAmh5): Rejected with Major Revision option on 10-10-2026 (modified 10-13-2026; reviews 6hRP, gHwi, Rh92; Action Editor [AE] Yen-Chang Hsu; 4/4 Yes on audience interest). Since #10742, DMLR v2 directly answers all reviewer blockers: (1) corrects the lossless-compression interpretation (§6.1) and derives the Length-Ratio Ceiling and Header Floor Proposition (§2.3); (2) removes unsupported causality claims and reports LOO Cook's D leverage (§3); (3) discloses legacy n=164 HumanEval overlap (§4.2) and executes a 13-gram-decontaminated disjoint 82/82 3-seed Qwen2.5-1.5B HumanEval study + 48,600-doc target-leakage audit (§7.1, showing pairwise gzip NCD acts as a length filter on bimodal Python code); and (4) executes a scale-powered 3-seed Qwen2.5-7B Lean 4 ProofNet# study (§7.2) with strict autoImplicit false Lean 4 compilation, blinded Qwen3.6-27B faithfulness judging (plus 100% adversarial truncation bounds), length-matched/store-only/length-stratified controls, 52 KB zstd target dictionaries (+1.85 to +1.92 pp over length controls, Holm p<0.0001, 41.4x faster than gzip-6 NCD), and 110M-parameter BGE-base-en-v1.5 dense retrieval.
```

## Compliance & Availability Fields
- **Institutional Review Board (IRB) / Human Subjects:** `N/A — no human subjects research; all datasets and evaluation benchmarks are pre-existing public corpora.`
- **New Dataset / Benchmark Datasheet:** `N/A — introduces no new dataset or benchmark.`
- **Code Availability:** `https://github.com/stair-lab/ZIP-FIT and https://github.com/brando90/ZIP-FIT (Apache 2.0; install zip-fit v1.1.0 directly from Git source via pip install "git+https://github.com/brando90/ZIP-FIT.git" — note that legacy Nov. 2024 PyPI wheels 1.0.8/1.0.9 predate the gzip store-mode, lazy-import, empty-string guard, lz4_block, and zdict fixes pending maintainer PyPI 1.1.0 upload by Elyas Obbad).`
- **Funding `⚠`:** Human-only field (`TBD by Brando — e.g., Stanford Trustworthy AI Research grants / fellowships`).
- **Competing Interests `⚠`:** Human-only field (`TBD by Brando — confirm none or list affiliations`).
- **Conflicts of Interest `⚠`:** Domain conflict `stanford.edu` (all authors); verify 3-year per-author external affiliations/collaborators and DMLR Action Editor list before submitting.
