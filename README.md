# Brando's fork: ZIP-FIT

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/README.md>

**As of 12-31-2026.** *ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment* asks whether examples that compress well with a target set improve fine-tuning beyond a preference for short documents.

**TLDR.** On Lean 4, the Zstandard dictionary improved judged faithfulness by 1.85 percentage points over the original length control. On Python, it reduced Pass@1 by 2.20 points against its own length control. The settings differ in model size, evaluation and training data. These experiments support testing compression against length controls for each task.

[Experiment 18](experiments/18_lean4_zstd_matched_control_start_31Dec2026/results.md) tests whether Zstandard improves Lean 4 prediction when the random comparator matches the dictionary selector itself. With exact length and source matching, the five-gram model trained on Zstandard's selection used 0.239 fewer nats per reference token. The result concerns local token prediction. Whether fine-tuning improves the meaning of generated Lean statements under the tighter control is still open.

[Experiment 19](experiments/19_lean4_matched_control_readiness_start_31Dec2026/results.md) verifies the selections, token budgets and evaluation identities needed to test whether compression-based selection improves Lean 4 fine-tuning beyond its own length profile.

[Experiment 20](experiments/20_lean4_lexical_length_sensitivity_start_01Jan2027/results.md) tests whether long Lean 4 statements account for the lexical gain from selecting training data with the Zstandard dictionary against its matched controls.

## Submission assessment

**Transactions on Machine Learning Research (TMLR) #10742 major revision, 7/10. International Conference on Machine Learning (ICML) 2027 main track, 4/10. Award NO.** I would pursue the narrower journal revision after author review. It shows why compression needs length controls and where it fails. The positive neural comparison comes from one benchmark with an imperfect judge and a mismatched control. The Python reversal rules out a general recommendation. These are editorial readiness scores, not probabilities.

**#1 blocker experiment.** Complete [the registered Qwen2.5-7B control](experiments/18_lean4_zstd_matched_control_start_31Dec2026/PREREG.md) on all three seeds and 186 ProofNet# problems. The 20-bin control reduces the length-distribution gap from 0.0736 to 0.0078–0.0081. There is no complete 7B contrast yet. Require a positive paired 95% lower bound, p < 0.05, gains in all three seeds, at least +1.5 percentage points and 25% relative gain with the registered 5% floor, plus the judge and missing-verdict safeguards. A confidence interval spanning zero leaves the claim unresolved. Even a large gain remains descriptive if at least 2% of unique judge verdicts are unparsed. The historical judge missed that threshold.

- [Eight-page anonymous article](paper_latex/DMLR_2026_ZipFit_v2/short/00_tmlr_zipfit_short_anon.pdf) in TMLR style, followed by one page of references. [Evidence and reproducibility](experiments/18_lean4_zstd_matched_control_start_31Dec2026/results.md) · [Companion document](https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.a3b7sbqglmer) · [Statistical disclosure](experiments/18_lean4_zstd_matched_control_start_31Dec2026/PREREG.md).
- [TMLR anonymous manuscript](paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf) and [response draft](experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/tmlr_10742_major_revision_response_v2.md). Use one journal only. The [Journal of Data-centric Machine Learning Research (DMLR) version](paper_latex/DMLR_2026_ZipFit_v2/00_dmlr_zipfit_v2.pdf) and [form checklist](experiments/10_dmlr_submission_v2_start_29Nov2026/openreview_checklist_v2.md) are the alternative.
- [arXiv v3 draft](paper_latex/DMLR_2026_ZipFit_v2/00_arxiv_zipfit_v3.pdf), [technical report](paper_latex/mega_tech_report/mega_tech_report.pdf), [experiment record](experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results.md) and [companion document](https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.sogostebeods). No external submission or Python Package Index (PyPI) publication. Confirm author consent, ordering and historical token revocation before release.
- Install the 1.1.0 source candidate with `pip install "git+https://github.com/brando90/ZIP-FIT.git@main"`. The package's raw DEFLATE dictionary and headerless LZ4 options differ from the research Zstandard selector. Push only to `brando90/ZIP-FIT`. The `stair-lab/ZIP-FIT` upstream is read-only. PyPI requires Elyas Obbad and Brando Miranda's approval.

## Ranked experiment evidence

Ranked by relevance to the submission. Intervals are 95% paired problem bootstrap confidence intervals (CI) unless specified. Differences are percentage points unless a row specifies nats per token. Holm p-values account for the specified comparison family. Descriptive checks have no inferential p-value. For Experiment 15 the intervals and corrected p-values below use the 50,000-draw [Experiment 16 replay](experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results.md).

| Rank | Experiment Folder & Commit | Reviewer Objection Tested | Measured Result (n, CI/p) | Section/Appendix Placement |
|---:|---|---|---|---|
| 1 | [`experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/`](experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results.md) [`bc24e89`](https://github.com/brando90/ZIP-FIT/commit/bc24e898446122b6e709d4fbbb97a507f04506e6) [`4ea99fd`](https://github.com/brando90/ZIP-FIT/commit/4ea99fd8d717bbc24967b34abcdeea213b58a0ce) | Do dictionary gains transfer to Python against their own controls? | 24/24 cells, 82 problems, 3 seeds. Zstandard vs length match −2.20 [−3.60, −0.83], Holm p = 0.00360. Stratified vs random −1.57 [−2.78, −0.43], p = 0.01088. Four of five comparisons significantly negative. Lean judge agreement 119/120, κ = 0.983. Missing-verdict rerun 32/434, incomplete. | §7.1 Table 5, §7.2 selection audit, §8 limits |
| 2 | [`experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/`](experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/results.md) [`10e7bdc`](https://github.com/brando90/ZIP-FIT/commit/10e7bdc16a842d7daafbc5add5b908f3ae96db27) | Does compression help on Lean 4 beyond the original length baseline? | 186 problems, 3 seeds. Zstandard +1.85 [+0.87, +2.99], Holm p = 0.00032. Stratified vs random +1.92 [+0.95, +3.14], p = 0.00020. The original joint hypothesis failed. | §7.2 Table 6 |
| 3 | [`experiments/18_lean4_zstd_matched_control_start_31Dec2026/`](experiments/18_lean4_zstd_matched_control_start_31Dec2026/results.md) [`4ceb8f1`](https://github.com/brando90/ZIP-FIT/commit/4ceb8f13e7f2c505ac1b2c2fe2a07cd8df8306f7) | Does the lexical advantage persist with matched lengths and sources? | 7 fits, 186 problems, 3 draws per control. Loss reduction in nats/token for 20 bins +0.252 [0.205, 0.301], exact length and source +0.239 [0.190, 0.288]. Both Holm p = 0.00004, the minimum with 0/50,000 sign flips as extreme. No 7B inference. | §7.2 lexical test, short article §7 |
| 4 | [`experiments/11_tmlr_major_revision_phase1_start_29Nov2026/`](experiments/11_tmlr_major_revision_phase1_start_29Nov2026/results.md) [`6642b6b`](https://github.com/brando90/ZIP-FIT/commit/6642b6b3e259ef469b71e498d0a12e8db46892e8) | Did short Python examples explain the original pairwise gain? | 33/33 corrected cells, 82 test problems. gzip-6 vs length match −1.00 [−2.44, +0.43], Holm p = 0.1730. | §7.1 Table 4 |
| 5 | [`experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/`](experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results.md) [`02b5e43`](https://github.com/brando90/ZIP-FIT/commit/02b5e4339fc3cd40035a225704823d790df4e986) | Could missing verdicts erase both Lean findings? | 434/11,278 unique items unparsed. Consistent adverse assignments leave +1.51 and +1.42 points, Holm p = 0.0034 and 0.0082. This does not validate the judge. | §7.2 and §8 |
| 6 | [`experiments/10_dmlr_submission_v2_start_29Nov2026/`](experiments/10_dmlr_submission_v2_start_29Nov2026) [`02b5e43`](https://github.com/brando90/ZIP-FIT/commit/02b5e4339fc3cd40035a225704823d790df4e986) | Can compressor framing distort normalized compression distance? | 17 methods. Framed discrimination area under the receiver operating characteristic curve fell from 1.0000 (372 matched) to 0.5694 (276 mixed). Headerless LZ4 reached 0.9982 on mixed lengths. | §2.3, §3 and §6 |
| 7 | [`experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/`](experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/results.md) [`7c3153f`](https://github.com/brando90/ZIP-FIT/commit/7c3153fa726fb42fd46616896b89d1133492d41f) | Did the original judge pass its controls? | No. 244/6,853 unparsed (3.56% vs 2% ceiling). Historical verdict INVALID. The 186-problem contrast is descriptive. | §7.2 Table 6 |
| 8 | [`experiments/14_humaneval_target_eval_leakage_audit_start_13Dec2026/`](experiments/14_humaneval_target_eval_leakage_audit_start_13Dec2026/results.md) [`23b6874`](https://github.com/brando90/ZIP-FIT/commit/23b6874ba21ce4ea0e54c38cf3cd7bef240b5f02) | Did target reuse drive the legacy Python ranking? | 48,600 reconstructed documents. Score correlation between disjoint target halves was 0.9994. Overlap with evaluation text was 4.91% vs 2.28–2.57% random. | §7.1 leakage audit |
| 9 | [`experiments/12_lean4_autoformalization_length_control_start_02Dec2026/`](experiments/12_lean4_autoformalization_length_control_start_02Dec2026/results.md) [`aa55c3c`](https://github.com/brando90/ZIP-FIT/commit/aa55c3c033a97fe9d1bec1b81d43eb19f93465d6) | Can undeclared identifiers pass the Lean compiler? | 1/5 broken controls compiled by default, 0/5 with automatic implicit declarations disabled. 177/186 positive controls compiled under the stricter setting. | §7.2 compiler controls |
| 10 | [`experiments/AF/`](experiments/AF) [`7f6e1ff`](https://github.com/brando90/ZIP-FIT/commit/7f6e1ffbcc41c82a08dceb1f9d78ab8bb778ee5a)<br>[`experiments/rebuttals/zipfit/`](experiments/rebuttals/zipfit) [`fad314a`](https://github.com/brando90/ZIP-FIT/commit/fad314a899ac90aa1a6489cb3aa7beacc1eb4107) | Do legacy loss curves establish execution gains? | Five model–task pairs used 13.79–85.11% fewer tokens to reach the comparator loss. Legacy execution used one seed and 82/164 overlapping targets. | §§3–6, historical only |
| 11 | [`experiments/09_tmlr_10742_major_revision_start_29Nov2026/`](experiments/09_tmlr_10742_major_revision_start_29Nov2026) [`a22572a`](https://github.com/brando90/ZIP-FIT/commit/a22572ad4691c655b90240b9c778d72b34f9786e) | Which objections motivated the revision? | Four audience-interest responses were positive. This is review history, not evidence of effectiveness. | Response and disclosure |
| 12 | [`experiments/01_dmlr_submission/`](experiments/01_dmlr_submission) [`1144e3e`](https://github.com/brando90/ZIP-FIT/commit/1144e3e8cee37bcbe76c2b185692f559bae95a99)<br>[`experiments/03_tmlr_submission/`](experiments/03_tmlr_submission) [`d8b6a63`](https://github.com/brando90/ZIP-FIT/commit/d8b6a63a515d9b57ffa1d920714cd59493474315) | Which earlier versions were submitted or prepared? | Two frozen submission packages. No new observations. | Archive only |
| 13 | [`experiments/02_train_math_select/`](experiments/02_train_math_select) [`2d8a944`](https://github.com/brando90/ZIP-FIT/commit/2d8a944fe22f188d2ae54db0badc4928c8e2800a)<br>[`experiments/07_create_math_select/`](experiments/07_create_math_select) [`a8ac9f2`](https://github.com/brando90/ZIP-FIT/commit/a8ac9f273401f569eb30bb8c7f752305b496b089)<br>[`experiments/08_train_eval_lean4/`](experiments/08_train_eval_lean4) [`a8ac9f2`](https://github.com/brando90/ZIP-FIT/commit/a8ac9f273401f569eb30bb8c7f752305b496b089) | Where did the early math pipelines originate? | Three historical training or preparation directories. No standalone estimates. | Code provenance only |
| 14 | [`experiments/00_model_tokenizers/`](experiments/00_model_tokenizers) [`f420147`](https://github.com/brando90/ZIP-FIT/commit/f420147f7b7d0f47dad54e9393ad0922a1c9c665)<br>[`experiments/04_sanity_check_tfa/`](experiments/04_sanity_check_tfa) [`467ad5e`](https://github.com/brando90/ZIP-FIT/commit/467ad5e3a6aaf3632504caf234e2378431397dc4)<br>[`experiments/05_sanity_check_tfce_log_likelihood_gold_ref/`](experiments/05_sanity_check_tfce_log_likelihood_gold_ref) [`467ad5e`](https://github.com/brando90/ZIP-FIT/commit/467ad5e3a6aaf3632504caf234e2378431397dc4)<br>[`experiments/06_lm_harness_evals/`](experiments/06_lm_harness_evals) [`2d8a944`](https://github.com/brando90/ZIP-FIT/commit/2d8a944fe22f188d2ae54db0badc4928c8e2800a)<br>[`experiments/playground/`](experiments/playground) [`a8ac9f2`](https://github.com/brando90/ZIP-FIT/commit/a8ac9f273401f569eb30bb8c7f752305b496b089) | Which checks were exploratory? | Tokenizer and metric smoke tests. No confirmatory comparisons. | Development only |

## Reproduce the release checks

From the repository root, use Python with the development and compression extras, SciPy, TeX Live with latexmk, and Poppler. The number check also uses `upstream/main` for byte comparison. The archive builder creates separate DMLR, arXiv and anonymous TMLR source archives under `paper_latex/` and recompiles their contents in clean directories.

```bash
python3 -m pytest -v
python3 example2.py
python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/verify_partB.py
python3 experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/harvest_partA.py
python3 -m pytest -q experiments/18_lean4_zstd_matched_control_start_31Dec2026
python3 experiments/18_lean4_zstd_matched_control_start_31Dec2026/verify_numbers.py
python3 paper_latex/DMLR_2026_ZipFit_v2/short/build.py
python3 paper_latex/build_zipfit_sources.py
python3 experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/verify_numbers.py
```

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
