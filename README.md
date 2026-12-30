# Brando's fork: ZIP-FIT

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/README.md>

**TLDR:** Brando Miranda's primary working fork (`brando90/ZIP-FIT`, synced read-only from `stair-lab/ZIP-FIT`) for **ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment** (`arXiv:2410.18194`), hosting the hardened `zip-fit` v1.1.0 Python package (`pip install "git+https://github.com/brando90/ZIP-FIT.git@main"`, Python `>=3.8`, `30/30` clean-venv `sdist`+`wheel` tests), all **three** synchronized zero-warning manuscript builds—the Journal of Data-centric Machine Learning Research (`DMLR`) v2 submission PDF ([`00_dmlr_zipfit_v2.pdf`](paper_latex/DMLR_2026_ZipFit_v2/00_dmlr_zipfit_v2.pdf)), the clean `arXiv` v3 / Stanford Digital Repository (`SDR`) preprint PDF ([`00_arxiv_zipfit_v3.pdf`](paper_latex/DMLR_2026_ZipFit_v2/00_arxiv_zipfit_v3.pdf)), and the zero-leak double-blind Transactions on Machine Learning Research (`TMLR`) `#10742` Major Revision PDF ([`00_tmlr_zipfit_v2_anon.pdf`](paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf) + `[TBD]`-free [`tmlr_10742_major_revision_response_v2.md`](experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/tmlr_10742_major_revision_response_v2.md))—alongside the chronological technical report ([`mega_tech_report.pdf`](paper_latex/mega_tech_report/mega_tech_report.pdf)), the [Companion Google Doc](https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit), and all numbered experiments (`00`–`17`).

**As of:** 12-29-2026 (`main`, Wave 2 post-QA verified: `Experiment 17` completed SNAP `skampere3` CPU subpool/saturation [`Part C1`] and intra-selection diversity/185-target coverage [`Part C2`, closing TMLR `#10742` Reviewer `6hRP` W2] audits, fixed `MANIFEST.in` sdist packaging [`30/30` clean-venv tests], compiled zero-leak `00_tmlr_zipfit_v2_anon.pdf` + `[TBD]`-free TMLR response, and queued polite `0`-GPU SNAP `tmux` watchers for the `554`-item `Qwen3.6-27B` `max_tokens=2048` re-judge [`skampere3`] and `24`-cell `Qwen2.5-1.5B` disjoint `82/82` HumanEval-B dictionary stress-test [`mercury2`] while `44/44` open SNAP GPUs run active jobs).

**Repo sync & non-interference rule ([`AGENTS.md`](AGENTS.md) / [`CLAUDE.md`](CLAUDE.md)):** Always pull/merge from `upstream/main` (`stair-lab/ZIP-FIT`, `pushurl = no_push`, read-only) before and after work, and verify `git diff --stat` shows no unreviewed upstream changes touching active `experiments/` or shared inputs (`zip_fit/`, `data/`, `tests/`, `pyproject.toml`, `setup.py`) before running any prompt or experiment. Never push to `stair-lab/ZIP-FIT` and never publish to the Python Package Index (`PyPI`, currently `1.0.9` from Nov. 2024) without Elyas Obbad and Brando Miranda sign-off. Commit and push directly to `origin/main` (`brando90/ZIP-FIT`) using `experiments/NN_<descriptive_setup>_start_<DDMonYYYY>/` (no feature branches or pull requests; next free two-digit number: `18_`).

---

## Honest Project State, Venue Readiness & Award Assessment (As of 12-29-2026)

Full Wave 2 evidence memo: [`experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/HONEST_VENUE_AND_AWARD_ASSESSMENT_12-29-2026.md`](experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/HONEST_VENUE_AND_AWARD_ASSESSMENT_12-29-2026.md) (superseding [`12-28-2026`](experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/HONEST_VENUE_AND_AWARD_ASSESSMENT_12-28-2026.md)) · [Companion Google Doc](https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit). *(Qualitative venue outlooks below reflect subjective editorial judgment rather than calibrated probabilities.)*

- **Is this an award paper or an International Conference on Machine Learning (`ICML`) 2027 main-track paper? Honestly: NO.** Prior conference submissions were rejected twice (`ICLR 2025` `4JBEpP6eRS` and `ICLR 2026` `WgZ9C4q9nH`), an initial poster appeared at the ICML 2025 DataWorld workshop, our preregistered 13-gram-decontaminated disjoint `82/82` HumanEval study (`Qwen2.5-1.5B` Low-Rank Adaptation [`LoRA`] × 3 seeds) showed pairwise `gzip-6` Normalized Compression Distance (`NCD`) fails to beat length-matched random (`-1.00` percentage points [`pp`] `[-2.44, +0.43]`) and loses to store-only `gzip-0` (`-2.42 pp`, Holm `p = 0.0036`), strict preregistered conjunctive gates in Experiments 13/15 had transparent deviations (`3.56%` unparsed judge items in Exp 13 -> `INVALID`; `+0.66 pp` `zstd_dict_lenstrat` vs. shorter `LMR` in Exp 15), and our two positive Amendment-A1 Zstandard (`zstd`) target-dictionary wins (`+1.85 pp`, `Holm_5 p = 0.00032`; `+1.92 pp`, `Holm_5 p = 0.00020`) span one `7B` backbone (`Qwen2.5-7B`) and one `186`-problem Lean 4 benchmark (`ProofNet#`).
- **True high-value venues (`GO` immediately after human coauthor & token sign-off):**
  1. **`arXiv` v3 (`arXiv:2410.18194`, [`00_arxiv_zipfit_v3.pdf`](paper_latex/DMLR_2026_ZipFit_v2/00_arxiv_zipfit_v3.pdf)) + Stanford Digital Repository (`SDR` / SearchWorks): 100% ready once 7-author consent/ordering is confirmed and the historical Nov. 2024 HuggingFace token is revoked.** Clean preprint build suppresses OpenReview/Editor placeholders and updates the public record transparently alongside `zip-fit` v1.1.0.
  2. **Pick ONE archival journal (never dual-submit) — `TMLR` `#10742` Major Revision (Recommended #1) OR `DMLR` v2:**
     - **`TMLR` Major Revision (`#10742` / `R6xyADAmh5`, [`00_tmlr_zipfit_v2_anon.pdf`](paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf) + `[TBD]`-free [`tmlr_10742_major_revision_response_v2.md`](experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/tmlr_10742_major_revision_response_v2.md)):** Already earned **`4/4 Yes` on audience interest** from 3 reviewers + Action Editor Yen-Chang Hsu, TMLR judges claim-evidence calibration directly (`2–3` month review cycle), and Wave 2 completed the zero-leak double-blind `tmlr.sty` PDF plus Reviewer `6hRP` W2's intra-selection diversity & 185-target coverage audit.
     - **`DMLR` v2 ([`00_dmlr_zipfit_v2.pdf`](paper_latex/DMLR_2026_ZipFit_v2/00_dmlr_zipfit_v2.pdf), `0` errors/overfull; form answers in [`openreview_checklist_v2.md`](experiments/10_dmlr_submission_v2_start_29Nov2026/openreview_checklist_v2.md)):** Substantially extends (`>60%` new material, exceeding DMLR's `>30%` extended-submission rule) the non-archival ICML 2025 DataWorld poster with Proposition 1, leave-one-out leverage diagnostics, 17-method CPU mechanics, Experiments 11–17, and hardened `zip-fit` v1.1.0 (`4–10` month review cycle).
- **Portfolio boundary with `brando90/zip-mix`:** `ZIP-FIT` ranks individual fine-tuning examples via mean target similarity or $O(N)$ target-dictionary compression gain; `Zip-Mix` optimizes pretraining domain mixture weights via maximum similarity and hierarchical compression buckets. Cross-cite cleanly and never double-count runs.

---

## Sorted, Ranked Experiment-Impact Guide (Vacation Triage — Highest to Lowest Paper Impact)

All numbered and legacy experiments in this repository (`00`–`17`) are ranked below from highest (`Rank 1`) to lowest (`Rank 13`) scientific impact on the `TMLR #10742` / `DMLR` v2 / `arXiv` v3 paper.

| Rank | Experiment Directory & Scope | Key Verified Result | Paper Placement | Crisp 1–2 Sentence Triage Rationale |
|---:|---|---|---|---|
| **1** | [`experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/`](experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/results.md) (`Qwen2.5-7B` LoRA × 3 seeds, `114,656`-doc Lean 4 pool, `0` 13-gram overlap, `n = 186` ProofNet#-test) | Two Amendment-A1 primary Zstandard (`zstd`) target-dictionary contrasts pass (`50k`-resample Phipson–Smyth): `52 KB` `zstd_dict_gain` (`0.995 s` on `1` central processing unit [`CPU`] thread vs. `12.40 s` `128`-worker `gzip-6` scoring [`40.64 s` full pipeline]) ranks **#1/11** (`7.00%` `faithful@1`, `21.17%` `compile@1`), beating `length_matched_random` (`+1.85 pp [+0.87, +2.99]`, `Holm_5 p = 0.00032`), and `100`-bin length-stratified `zstd_dict_lenstrat` (`KS = 0.0115`) beats `random` (`+1.92 pp [+0.95, +3.14]`, `Holm_5 p = 0.00020`; original `H15a` conjunction vs. shorter `LMR` is unmet at `+0.66 pp, p = 0.3615`), while `110M`-param `BAAI/bge-base-en-v1.5` (`147.2 s` graphics processing unit [`GPU`], `5.63%`) trails compression on `compile@1` (`-2.71` to `-4.95 pp` vs. `zstd` dicts; `-3.25 pp` vs. `gzip-6`, `Holm_5 p = 0.00064`). | **Main Paper §7.2 (Table 5 — Headline Positive Result)** | **Anchor positive contribution of the paper:** establishes two robust individual target-dictionary compression wins on decontaminated 7B Lean 4 autoformalization in sub-second single-thread CPU scoring while matching or outperforming a `110M`-parameter GPU dense retriever. |
| **2** | [`experiments/11_tmlr_major_revision_phase1_start_29Nov2026/`](experiments/11_tmlr_major_revision_phase1_start_29Nov2026/results.md) (`Qwen2.5-1.5B` LoRA × 3 seeds, 13-gram-decontaminated `47,072`-doc Python pool, disjoint `82/82` HumanEval-B, `30` runs + `3` base cells) | `zipfit_gzip_l6` (`35.24%` Pass@1) beats Best Matching 25 (`bm25`, `+5.39 pp`), Data Selection via Importance Resampling (`dsir`, `+4.94 pp`), character term frequency–inverse document frequency (`char_ngram_tfidf`, `+4.49 pp`), and `random` (`+4.04 pp`), **but fails to beat `length_matched_random` (`36.24%`, `-1.00 pp [-2.44, +0.43]`) and loses to pure-length `gzip_level0_control` (`37.66%`, `-2.42 pp`, Holm `p = 0.0036`)**. | **Main Paper §7.1 (Table 4 — Negative Length-Control Result)** | **Decisive scientific honesty anchor:** settles TMLR `#10742`'s core question on Python code by showing pairwise `gzip-6` NCD (`Spearman = -0.91` with length, Jaccard `0.84` with `LMR` and `0.91` with `gzip-0`) fails length controls on bimodal code pools, proving why length controls are mandatory. |
| **3** | [`experiments/10_dmlr_submission_v2_start_29Nov2026/`](experiments/10_dmlr_submission_v2_start_29Nov2026/README.md) (Proposition 1 proof, 17-method single-thread CPU mechanics & $O(N)$ `zlib zdict` study, Figure 3 exact permutation & leave-one-out [`LOO`] leverage audit) | Framed `gzip-1`/`lz4.frame-0` area under the receiver operating characteristic curve (`AUROC`) drops from `1.0000` (`n = 372` matched) to `0.5694` (`n = 276` mixed) on ProofNet vs. prose (`20 B`/`11–23 B` empty-stream/framing overhead + length ceiling); headerless `LZ4.block` reaches `0.9982` (`O(N × n)`) and asymmetric $O(N)$ `zlib zdict` reaches `1.0000` (`68.9x` faster than `gzip-1` at `n = 185`); Mistral-7B observational `R² = 0.7513` (exact Spearman `p = 0.0583`) drops to `LOO R² = 0.1868` (`p = 0.4673`, Cook's `D = 4.724`). | **Main Paper §2.3, §3 & §6 (Proposition 1, Tables 1 & 3, Figures 8–9)** | **Core theoretical and mechanistic backbone:** explains *why* ordered framed pairwise NCD fails across length tiers and motivates both headerless `lz4_block` and $O(N)$ target-dictionary compression without requiring any GPU spend. |
| **4** | [`experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/`](experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/results.md) (`Qwen2.5-7B` LoRA × 3 seeds, `n = 186` ProofNet#-test, strict `set_option autoImplicit false`, within-length top vs. bottom NCD) | Strict preregistered gate is **`INVALID (judge controls)`** (`244/6,853 = 3.56% > 2.0%` unparsed judge items; `+1.29 pp < +1.5 pp` margin); descriptively decomposes `zipfit_gzip_l6`'s `+2.54 pp` `faithful@1` gain over `random` (`6.44%` vs. `3.90%`) into ~50% short-document preference (`LMR = 5.15%`, `gzip-0 = 5.23%`) and `+1.29 pp [+0.35, +2.37]` beyond length (`compile@1` `+2.95 pp`, `p = 0.00004`); within 100 length bins (`KS = 0.0054`), `ncd_top_lenstrat` beats `ncd_bottom_lenstrat` by `+3.84 pp` (`+12.49 pp` `compile@1`, alongside `16.4%` vs. `2.6%` `Lean-Workbook` source shift). | **Main Paper §7.2 (Table 5 Baseline & Stratification Arms)** | **Essential 7B baseline and within-length stratification anchor:** provides the hash-pinned baseline arms for Experiment 15 and shows that within identical length bins, target-aligned compression ranking strongly separates helpful from harmful Lean 4 training data. |
| **5** | [`experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/`](experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results.md) (ICML 2027 Rigor 12 pre-registered Lean 4 subpool/KS & diversity/185-target coverage audit, Python `Alpaca` saturation law, `MANIFEST.in` sdist closure, zero-leak `00_tmlr_zipfit_v2_anon.pdf`, + queued GPU re-judge & HumanEval stress-test) | Dedicated `20`-bin `zstd_dict_lmr` cuts Kolmogorov–Smirnov (`KS`) vs. `zstd_dict_gain` **`9.2x`** (`0.0736 -> 0.0078–0.0081`, `Jaccard = 0.8236` with `LMR`); binary `Lean-Workbook` vs. `Herald` identity explains only **`R² = 2.28%`** of `zstd_dict_gain` variance ($\Delta R^2 = +0.00008$ beyond length); on Python (`47,072` docs), decontaminated `Alpaca` holds only `17,361` docs (`2.47M` tokens), so unstratified `2M`-token selectors exhaust **`70.8%–91.1%`** of `Alpaca` vs. **`9.91%`** for `zstd_dict_lenstrat`; closing TMLR `#10742` Reviewer `6hRP` W2, `zstd_dict_gain` retains **`95.7%`** of `zstd_dict_lmr` `Distinct-5` (`0.5391`), has **`2.5x` lower near-duplicates than `BGE-kNN`** (`2.08%` vs. `5.25%` at Jaccard $\ge 0.50$), and `zstd_dict_lenstrat` achieves **`#1` target-coverage entropy (`84.30/185` effective targets vs. `25.70` mode-collapsed `ncd_ols_resid`)**. | **Main Paper §7.1, §7.2 Item 5, §8 Limit #5 & TMLR `#10742` Double-Blind Resubmission Package** | **Closes the remaining Reviewer-2 confound, diversity, packaging, and anonymization blockers:** refutes Lean 4 subpool confounding and top-$K$ diversity collapse on existing `2M`-token selections, explains Python short-subpool saturation structurally, fixes `sdist` `30/30` clean-venv tests, and delivers the zero-leak `TMLR #10742` PDF + `[TBD]`-free response. |
| **6** | [`experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/`](experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results.md) (`zip_fit` v1.1.0 parity/memory/empty-guard audit, `114,656`-doc BPE-matched stdlib `zlib zdict` benchmark, Exp 13/15 key-consistent & outer adversarial bounds + offline matrices) | Exact `0.0` score parity across `372` matched and `276` mixed ProofNet items (`gzip`/`lz4`/`lz4_block`/raw-DEFLATE `zdict`), `28.19x` lower Python heap (`lz4_block`, `24.68x` `zdict` on `2,000 × 185`), empty-string `0.80 -> 0.00` guard, `5.77 s` single-thread stdlib `32 KiB` `zdict` across `114,656` BPE-tokenized Lean docs (`Spearman = +0.8984` with `gzip-6`), and `50k`-resample Phipson–Smyth proof that Exp 15's two primary `zstd` dictionary wins survive **key-consistent** (`+1.51 pp, Holm_5 p = 0.0034`; `+1.42 pp, Holm_5 p = 0.0082`) and **outer** (`Holm_5 p <= 0.0101`) adversarial bounds plus exported per-problem `11`-arm matrices. | **Main Paper §6.2, §7.2 Item 4 & Software Artifact Release (`zip-fit` v1.1.0)** | **Closes statistical missing-verdict sensitivity and software parity gates:** bounds unparsed-judge sensitivity mathematically, exports offline-verifiable per-problem `11`-arm outcome matrices, and verifies `zip_fit` v1.1.0 parity with Section 6's algorithms. |
| **7** | [`experiments/14_humaneval_target_eval_leakage_audit_start_13Dec2026/`](experiments/14_humaneval_target_eval_leakage_audit_start_13Dec2026/results.md) (`48,600`-doc reconstructed Python pool retrospective target-vs.-eval 13-gram & 10-gram leakage audit on 64 CPU cores) | Swapping HumanEval targets yields score **Spearman `0.9999`** (`all-164` vs. either `82`-task half; `0.9994` `A82` vs. `B82`; Jaccard `0.992–0.997`); `ZIP-FIT`'s `2.0x` higher 13-gram eval overlap vs. random (`4.91%` vs. `2.28%–2.57%`) matches `gzip-0` (`4.79%`) and matches random within the Alpaca subpool (`5.02%` vs. `4.9%–5.7%`, with minor `1.41%` vs. `0.47%–0.70%` `codeparrot` enrichment). | **Main Paper §7.1 (Leakage Audit Paragraph)** | **Directly informs TMLR `#10742` Action Editor leakage concern:** shows ranking invariance across target halves and demonstrates that length-driven Alpaca concentration explains the bulk of 13-gram overlap enrichment on the audited pool. |
| **8** | [`experiments/12_lean4_autoformalization_length_control_start_02Dec2026/`](experiments/12_lean4_autoformalization_length_control_start_02Dec2026/results.md) (`Qwen2.5-1.5B` LoRA × 3 seeds on ProofNet#-test `n = 186` + `set_option autoImplicit false` control discovery) | Floor-limited on `faithful@1` (`2.78%` strict `noAI`, `+0.72 pp [-0.09, +1.74]` vs. LMR), but caught Lean 4's `autoImplicit` unbound-identifier false-positive loophole (`1/5 -> 0/5` negative controls) and showed `+2.96 pp [+1.52, +4.43]` strict `compile@1` over LMR. | **Main Paper §7.2 (1-Sentence Scale & Compiler-Control Bridge)** | **Methodological stepping stone:** justifies moving from `1.5B` to `7B` for Lean 4 faithfulness power and enforces `set_option autoImplicit false` so hallucinated identifiers never count as valid Lean 4 compilations. |
| **9** | [`experiments/AF/`](experiments/AF/ft.py) & [`experiments/rebuttals/zipfit/`](experiments/rebuttals/zipfit/ft_and_eval.py) (Legacy mixed web+domain cross-entropy [`CE`] convergence curves, misalignment threshold `>0.2` study, and `Gemma2-2B` HumanEval/compressor-level runs) | `ZIP-FIT` reaches `DSIR`'s minimum test CE with `13.79%–85.11%` fewer tokens across 5 model-task pairs (`32–85 s` CPU vs. `97 s` DSIR and `5–19 h` `D4`/`LESS`); `>0.2` thresholding cuts `Mistral-7B` tokens `~2.8x`; `LZ4-0` (`12.19%`) / `gzip-1` (`11.58%`) beat `gzip-9` (`6.09%`) on QLoRA. | **Main Paper §4, §5 & §6.1 (Retained with Explicit `n = 164` & CE-Only Caveats)** | **Historical empirical foundation on web-polluted pools:** establishes fast CPU pre-filtering of C4/WikiText noise, provided legacy `n = 164` HumanEval overlap and single-seed noise remain transparently disclosed beside Table 2. |
| **10** | [`experiments/09_tmlr_10742_major_revision_start_29Nov2026/`](experiments/09_tmlr_10742_major_revision_start_29Nov2026/README.md) (Verbatim TMLR `#10742` review archive, `k/164` & `k/4920` denominator forensics, and 16-item revision matrix) | Documented `4/4 Yes` audience interest on `#10742`, proved `n = 164` legacy evaluation mathematically and in code, and cataloged broken legacy `lean4_comp_pass_at_k.py` paths. | **Supplement / Reproducibility Provenance & Cover-Letter Traceability** | **Audit trail for journal editors and reviewers:** maps every TMLR `#10742` critique to its exact empirical resolution in Experiments `10`–`17`; superseded for OpenReview posting by `[TBD]`-free `tmlr_10742_major_revision_response_v2.md`. |
| **11** | [`experiments/01_dmlr_submission/`](experiments/01_dmlr_submission/README.md) & [`experiments/03_tmlr_submission/`](experiments/03_tmlr_submission/README.md) (Frozen July 2026 v1 DMLR & TMLR submission packages and ICLR 2025/2026 OpenReview archives) | Preserves the exact submitted TMLR `#10742` (`23` pp.) and fallback DMLR v1 (`30` pp.) snapshots plus historical ICLR review JSONs. | **Frozen Archival Provenance Only (Do Not Modify or Submit)** | **Strictly historical baseline snapshots:** superseded scientifically by `paper_latex/DMLR_2026_ZipFit_v2/` (`00_dmlr_zipfit_v2.pdf` & `00_tmlr_zipfit_v2_anon.pdf`) and `Experiments 10–17`; preserved untouched per House Rule 4. |
| **12** | [`experiments/07_create_math_select/`](experiments/07_create_math_select/) & [`experiments/08_train_eval_lean4/`](experiments/08_train_eval_lean4/) & [`experiments/02_train_math_select/`](experiments/02_train_math_select/) (Early math/Lean 4 dataset preparation and training shell pipelines) | Early corpus-assembly and fine-tuning launch scripts preceding the hash-pinned `ProofNet#` pipelines in Experiments `12`, `13`, and `15`. | **Omit from Paper (Historical Pipeline Infrastructure)** | **Superseded data-prep plumbing:** useful only for historical code provenance; Experiments `12`–`17` provide self-contained, 13-gram-decontaminated, SHA-256-verified pipelines. |
| **13** | [`experiments/00_model_tokenizers/`](experiments/00_model_tokenizers/), [`experiments/04_sanity_check_tfa/`](experiments/04_sanity_check_tfa/), [`experiments/05_sanity_check_tfce_log_likelihood_gold_ref/`](experiments/05_sanity_check_tfce_log_likelihood_gold_ref/), [`experiments/06_lm_harness_evals/`](experiments/06_lm_harness_evals/), & [`experiments/playground/`](experiments/playground/) (Early tokenizer, Teacher-Forced Accuracy [`TFA`], Teacher-Forced Cross-Entropy [`TFCE`], and `lm-evaluation-harness` sanity checks) | Exploratory metric and harness smoke checks from initial repository bring-up. | **Omit from Paper (Internal Smoke Checks Only)** | **Zero standalone paper value:** internal debugging and sanity scripts retained only so historical repository paths remain intact. |

---

# Original README (upstream, unchanged below)

# Data Selection for Language Models via Compression

[![PyPI](https://img.shields.io/pypi/v/zip-fit.svg)](https://pypi.org/project/zip-fit/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![arXiv](https://img.shields.io/badge/arXiv-2410.18194-00ff00.svg)](https://arxiv.org/abs/2410.18194)

This repository hosts the [ZIP-FIT](https://arxiv.org/abs/2410.18194) data selection framework, designed to effectively and efficiently select relevant training data for language models from any data source based on a specified target dataset.

ZIP-FIT is optimized for:
- Rapid, large-scale data selection from extensive raw text datasets.
- Identifying data that closely aligns with the distribution of a given target dataset (e.g., domain-specific data, HumanEval, etc.).

Compute needed:
- 1 CPU node

![ZIP-FIT figure](image.png)

## Quickstart

Install from [PyPI (`zip-fit`)](https://pypi.org/project/zip-fit/):
```bash
pip install zip-fit
```

Or install from source in editable mode (with optional compression backends or dev tools):
```bash
pip install -e ".[dev]"
# Optional extra compression backends (zstd, brotli):
pip install -e ".[compression]"
```

To select data, initialize a `ZIPFIT` object and call `run()`:
```python
from zip_fit import ZIPFIT

source_dataset = "/path/to/source.jsonl"
target_dataset = "/path/to/target.jsonl"
top_k = 10000

zipfit = ZIPFIT(source_dataset, target_dataset, k=top_k, output_file="top_k_sequences.jsonl")
zipfit.run()
```
Executing this process will generate a jsonl file named `top_k_sequences.jsonl`, containing 10,000 documents. For optimal performance, it is recommended to use uncompressed jsonl files stored on local file storage for all data paths, and to utilize as many CPU cores as possible. You can provide custom functions for reading the data paths and extracting the text field from each example using the `{source,target}_load_fn` and `{source,target}_parse_fn` parameters in the constructor.

## Examples

### Computing Gzip Alignment (Quick Demo)

You can compute compression-based alignment directly on Python lists of strings without downloading any datasets using `compute_zipfit_alignment` (see [`example2.py`](example2.py)):

```python
from zip_fit import compute_zipfit_alignment

target_code = [
    "def binary_search(arr, target):\n"
    "    lo, hi = 0, len(arr) - 1\n"
    "    while lo <= hi:\n"
    "        mid = (lo + hi) // 2\n"
    "        if arr[mid] == target:\n"
    "            return mid\n"
    "        if arr[mid] < target:\n"
    "            lo = mid + 1\n"
    "        else:\n"
    "            hi = mid - 1\n"
    "    return -1\n"
]
aligned_code = [
    "def linear_search(arr, target):\n"
    "    for idx, val in enumerate(arr):\n"
    "        if val == target:\n"
    "            return idx\n"
    "    return -1\n"
]
unrelated_prose = [
    "Preheat the oven to 375 degrees Fahrenheit, whisk flour and sugar, and bake."
]

print("aligned (gzip):", compute_zipfit_alignment(aligned_code, target_code, compression_algorithm="gzip"))
print("unrelated (gzip):", compute_zipfit_alignment(unrelated_prose, target_code, compression_algorithm="gzip"))
```

Run the included demo script directly:
```bash
python example2.py
```

### Selecting Data from HuggingFace Datasets

HuggingFace datasets can also be used in either `source_dataset` or `target_dataset` (see [`example.py`](example.py)). However, please note that streaming a large raw dataset directly may result in slow performance; this approach is better suited for target datasets:

```python
from zip_fit import ZIPFIT
from datasets import load_dataset

source_dataset = "/path/to/source.jsonl"
target_dataset = "openai/openai_humaneval"

def target_load_dataset_fn(dataset):
    return load_dataset(dataset, split="test")

def target_parse_example_fn(ex):
    return f"Problem description: {ex['prompt']} \nCanonical solution: {ex['canonical_solution']}"

zip_fit_instance = ZIPFIT(
    source_dataset=source_dataset,
    target_dataset=target_dataset,
    target_load_fn=target_load_dataset_fn,
    target_parse_fn=target_parse_example_fn,
    k=100000,
    output_file="top_k_sequences.jsonl",
    compression_algorithm="gzip",  # Or 'lz4' (default for ZIPFIT)
)

zip_fit_instance.run()
```
You can specify different compression algorithms (`gzip`, `lz4`, `zstd`, `brotli`, `lzma`). By default, `compress_level=None` selects light compression matching the paper (`1` for `gzip`/`zstd`, `0` for `lz4`, library default for `brotli`/`lzma`).

## Citation Information

Paper: <https://arxiv.org/abs/2410.18194>
```bibtex
@article{obbad2024zipfit,
  author = {Elyas Obbad and Iddah Mlauzi and Brando Miranda and Rylan Schaeffer and Kamal Obbad and Suhana Bedi and Sanmi Koyejo},
  title = {ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment},
  year = {2024},
  journal = {arXiv preprint arXiv:2410.18194},
}
```

## Research Dev Install: ZIP-FIT + PyPantograph + Mathlib4 + Lean 4

For autoformalization and Lean 4 metric experiments in `experiments/` and `zip_fit/metrics/`, below are notes for setting up a **conda** environment named `zip_fit` with Lean 4, PyPantograph, Mathlib4, and vLLM.

### 1. Create & Activate the `zip_fit` Conda Environment

```bash
conda create -n zip_fit python=3.11
conda activate zip_fit
pip install --upgrade pip

git clone git@github.com:stair-lab/ZIP-FIT.git
cd ZIP-FIT
pip install -e ".[research]"
```

### 2. Install vLLM + EleutherAI Harness

```bash
pip install lm_eval[vllm]
# If you encounter version issues, pin vllm as needed:
# pip install vllm==0.6.4.post1
pip install antlr4-python3-runtime==4.11

pip list | grep -E "lm_eval|vllm|antlr4"
```

### 3. Install Lean (Via `elan`) & Mathlib4 Matching PyPantograph

PyPantograph's submodule is pinned to Lean 4.15.0; your local Mathlib4 **must** match that Lean version.

```bash
curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y
export PATH="$HOME/.elan/bin:$PATH"

elan toolchain install leanprover/lean4:v4.15.0
elan default leanprover/lean4:v4.15.0
lean --version
lake --version

cd ~
git clone --branch releases/v4.15.0 https://github.com/leanprover-community/mathlib4.git mathlib4_15_0
cd ~/mathlib4_15_0
lake exe cache get
lake build
```

### 4. Clone & Install PyPantograph

```bash
cd ~
git clone --recurse-submodules git@github.com:lenianiva/PyPantograph.git
cd ~/PyPantograph
git submodule update --init --recursive --remote
cat src/lean-toolchain  # Expect: leanprover/lean4:v4.15.0

pip install poetry
poetry config virtualenvs.create false
poetry build
poetry install
pip install pexpect
python3 -m pantograph.server
```

Verify PyPantograph with local Mathlib4:
```bash
python -c "from pantograph import Server; server = Server(imports=['Init']); print(server)"
python -c "import os; from pantograph import Server; server = Server(imports=['Mathlib', 'Init'], project_path=os.path.expanduser('~/mathlib4_15_0'), timeout=300); print(server)"
```
