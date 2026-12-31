# OpenReview Form Answers — `ZIP-FIT` DMLR v2 (`experiments/10_dmlr_submission_v2_start_29Nov2026`)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/10_dmlr_submission_v2_start_29Nov2026/openreview_checklist_v2.md>
**As of 12-31-2026.** The [submission guidelines](https://data.mlr.press/submissions.html) and [source archive builder](../../paper_latex/build_zipfit_sources.py) accompany these draft answers.
**Target Venue:** Journal of Data-centric Machine Learning Research (DMLR) — <https://openreview.net/group?id=DMLR>

**TLDR.** This is the named Journal of Data-centric Machine Learning Research option for *ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment*. Submit to one archival journal after author approval. The alternative TMLR submission has separate anonymous files.

---

## Pre-Flight Files to Upload
- **DMLR Submission PDF:** [`paper_latex/DMLR_2026_ZipFit_v2/00_dmlr_zipfit_v2.pdf`](../../paper_latex/DMLR_2026_ZipFit_v2/00_dmlr_zipfit_v2.pdf) (`33` pages, single-blind with all 7 Stanford authors on page 1)
- **`arXiv` v3 / SDR Preprint PDF:** [`paper_latex/DMLR_2026_ZipFit_v2/00_arxiv_zipfit_v3.pdf`](../../paper_latex/DMLR_2026_ZipFit_v2/00_arxiv_zipfit_v3.pdf) (`33` pages)
- **Alternative TMLR `#10742` (`R6xyADAmh5`) Double-Blind Anonymized Major Revision PDF (`26` pages; pick ONE journal — never dual-submit):** [`paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf`](../../paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf) + `[TBD]`-free response [`experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/tmlr_10742_major_revision_response_v2.md`](../17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/tmlr_10742_major_revision_response_v2.md) *(Double-blind upload safeguard: for `TMLR #10742`, upload strictly `00_tmlr_zipfit_v2_anon.pdf` [and `paper_latex/TMLR_2026_ZipFit_v2_anon_source.tar.gz` if LaTeX source is requested] — NEVER upload `DMLR_2026_ZipFit_v2_source.tar.gz`, which includes single-blind `00_dmlr_zipfit_v2.tex`.)*
- **Source archives.** Run `python3 paper_latex/build_zipfit_sources.py` from the root. Use `paper_latex/DMLR_2026_ZipFit_v2_source.tar.gz` for DMLR, `paper_latex/arXiv_ZipFit_v3_source.tar.gz` for arXiv, and only `paper_latex/TMLR_2026_ZipFit_v2_anon_source.tar.gz` for anonymous TMLR review. Each contains one entry file, a compiled bibliography and both PDF figures.

---

## Title
```text
ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment
```

## Abstract (Verbatim from `paper_latex/DMLR_2026_ZipFit_v2/01_abstract.tex`)
```text
How much of the benefit of compression-based data selection comes from matching a task, and how much comes from selecting short documents? Pairwise normalized compression distance (NCD) can reward similar lengths even when two texts share little structure. We introduce ZIP-FIT, which ranks training documents using a small target set without learning embeddings. We derive a length-ratio bound for NCD, isolate the effect of compressor headers, and compare pairwise scoring with a dictionary built once from the target set. The dictionary requires one pass over the candidates and scored 114,656 Lean 4 documents in 0.995 seconds on one processor core. We compare selectors over three fine-tuning seeds with approximately two million tokens per run. On 186 ProofNet# problems, the Zstandard dictionary improved the fraction of Qwen2.5-7B outputs that compiled and passed a model judge from 5.15% to 7.00% relative to a random control matched to the pairwise selector's length distribution. The difference was +1.85 percentage points (95% paired interval [+0.87,+2.99]) and remained positive under adverse assignments of missing verdicts. On 82 held-out HumanEval problems, Qwen2.5-1.5B trained on dictionary-selected Python code solved fewer problems per sample than the same model trained on a random sample matched to the dictionary's own length distribution (33.86% versus 36.06% Pass@1, difference -2.20 points, [-3.60,-0.83]). Compression can make selection inexpensive, but its downstream benefit depends on the task, model and source pool. Length controls distinguish that benefit from a preference for short examples.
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
1. Confirm all 7 OpenReview profiles exist, confirm author ordering (note `arXiv:2410.18194` v1/v2 listed `Kamal Obbad` after `Suhana Bedi` or check agreed final author order across all 7 authors), and obtain explicit 7-author consent (especially first author Elyas Obbad and advisor Sanmi Koyejo) on the reframed length-confound + target-dictionary findings and legacy `n=164` disclosure.
2. Designate a **named discussion-window owner** (with calendar reminders across DMLR's 4–10 month review cycle) so this submission never repeats TMLR `#10742`'s zero-reply abandonment.
3. Verify revocation of the historical Nov. 2024 HuggingFace token from `experiments/rebuttals/zipfit/ft_and_eval.py` git history at <https://huggingface.co/settings/tokens>.

## Keywords
```text
data selection, data quality, lossless compression, normalized compression distance, target-dictionary compression, task-aware fine-tuning, autoformalization, code generation, large language models
```

## Data-Centric Scope Statement (DMLR Requirement)
```text
ZIP-FIT ranks candidate training documents using a small target set and lossless compression. We quantify how document length and compressor headers affect rankings. We then compare the data selected by pairwise compression, target dictionaries and length controls on two downstream tasks. The trained dictionary improves judged Lean 4 faithfulness against the original length control but reduces Python Pass@1 against its own length control. The two studies use different model sizes, so the comparison does not isolate a domain effect.
```

## Prior-Publication, Extended-Submission & Prior-Review Disclosure (Transparent)
```text
Preprint & Non-Archival Workshop History:
- arXiv preprint (non-archival): https://arxiv.org/abs/2410.18194.
- Extended-submission rule (>30% new content over non-archival workshop poster): We added the length bound, the compression study, and disjoint multi-seed evaluations beyond "ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment for Code" (non-archival poster at the International Conference on Machine Learning [ICML] 2025 DataWorld workshop, https://icml.cc/virtual/2025/48702, which presented the initial legacy Autoformalization/Code convergence curves and legacy n=164 Gemma2-2B LESS/DSIR comparison). The DMLR v2 submission adds: Proposition 1's formal additive-header and length-ratio ceiling proof (§2.3), exact rank-permutation and leave-one-out Cook's D leverage reanalysis on Figure 3 (§3), explicit n=164 target-to-test split-overlap audit on legacy HumanEval (§4.2), a systematic 17-method CPU lossless-mechanics, framing-header, length-ceiling, and O(N) target-dictionary (zlib zdict) study (§6), and 13-gram-decontaminated 3-seed downstream fine-tuning experiments across disjoint 82/82 HumanEval (Qwen2.5-1.5B, 11 arms + 48,600-doc retrospective leakage audit, §7.1) and 114,656-doc Lean 4 ProofNet# (Qwen2.5-7B, 11 arms including length-stratified NCD, 52 KB zstd target dictionaries, and 110M-parameter BAAI/bge-base-en-v1.5 dense retrieval with strict autoImplicit false Lean 4 compilation and key-consistent/outer adversarial unparsed-judge sensitivity bounds, §7.2).

Concluded Archival Submissions (Verify Zero Concurrent Archival Submissions Before Clicking Submit):
- ICLR 2025 full submission (https://openreview.net/forum?id=4JBEpP6eRS): Rejected (8/6/3/1).
- ICLR 2026 code-focused submission (https://openreview.net/forum?id=WgZ9C4q9nH): Concluded (2/4/6/6/4).
- TMLR Submission #10742 (https://openreview.net/forum?id=R6xyADAmh5): Rejected with Major Revision option on 10-10-2026 (modified 10-13-2026; reviews 6hRP, gHwi, Rh92; Action Editor [AE] Yen-Chang Hsu; 4/4 Yes on audience interest). Since #10742, DMLR v2 directly answers all reviewer blockers: (1) corrects the lossless-compression interpretation (§6.1) and derives the Length-Ratio Ceiling and Header Decomposition Proposition (§2.3); (2) removes unsupported causality claims and reports exact permutation Spearman p-values and LOO Cook's D leverage (§3); (3) discloses legacy n=164 HumanEval overlap (§4.2) and executes a 13-gram-decontaminated disjoint 82/82 3-seed Qwen2.5-1.5B HumanEval study + 48,600-doc target-leakage audit (§7.1, showing pairwise gzip NCD fails to beat length-matched random on bimodal Python code); and (4) executes a scale-powered 3-seed Qwen2.5-7B Lean 4 ProofNet# study (§7.2) with strict autoImplicit false Lean 4 compilation, blinded Qwen3.6-27B faithfulness judging (plus key-consistent and outer adversarial missing-label bounds), length-matched/store-only/length-stratified controls, 52 KB zstd target dictionaries (+1.85 pp over length-matched random, Holm p=0.00032, and +1.92 pp length-stratified over uniform random, Holm p=0.00020, in 0.995s single-thread CPU vs. 12.40s 128-worker gzip-6 NCD scoring), and 110M-parameter BGE-base-en-v1.5 dense retrieval.
```

## Compliance & Availability Fields
- **Institutional Review Board (IRB) / Human Subjects:** `N/A — no human subjects research; all datasets and evaluation benchmarks are pre-existing public corpora.`
- **New Dataset / Benchmark Datasheet:** `N/A — introduces no new dataset or benchmark.`
- **Code Availability:** `https://github.com/brando90/ZIP-FIT (hardened zip-fit v1.1.0 release candidate, Apache 2.0, Python >=3.8; install pinned from Git source via pip install "git+https://github.com/brando90/ZIP-FIT.git@main" or pinned release commit — forked from upstream https://github.com/stair-lab/ZIP-FIT [currently 1.0.8], while legacy Nov. 2024 PyPI release 1.0.9 predates the gzip store-mode, lazy-import, empty-string guard, lz4_block, and raw-DEFLATE zdict fixes pending maintainer PyPI 1.1.0 upload by Elyas Obbad).`
- **Funding `⚠`:** Human-only field (`Confirm funding with the authors`).
- **Competing Interests `⚠`:** Human-only field (`Confirm any disclosures with the authors`).
- **Conflicts of Interest `⚠`:** Domain conflict `stanford.edu` (all authors); verify 3-year per-author external affiliations/collaborators and DMLR Action Editor list before submitting.
