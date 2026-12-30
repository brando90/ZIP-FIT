# Project: brando90/ZIP-FIT (fork of stair-lab/ZIP-FIT)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/AGENTS.md>

**TLDR:** Brando Miranda's working fork (`origin` = `brando90/ZIP-FIT`; `upstream` = `stair-lab/ZIP-FIT` with `pushurl = no_push`) for the `ZIP-FIT` research project and `zip-fit` v1.1.0 Python package (Apache 2.0) on embedding-free data selection via Normalized Compression Distance (NCD) and $O(N)$ target-dictionary compression. Follow Brando's shared `agents-config` rules, sync read-only from `upstream/main` and push strictly to `origin/main` using numbered experiment folders (no feature branches), keep frozen paper/submission packages intact unless asked, verify deterministically before pushing, and run model-reviewer QA only when Brando explicitly requests it (`AGENTS.md` and `CLAUDE.md` are byte-identical).

## Start here

At each new non-trivial task, refresh and read `~/agents-config/INDEX_RULES.md`, and follow its triggered rules:

```bash
if [ -d "$HOME/agents-config/.git" ]; then git -C "$HOME/agents-config" pull --ff-only
else git clone https://github.com/brando90/agents-config.git "$HOME/agents-config"; fi
```

Also read `~/agent-sync/PRIORITIES.md`, `~/agent-sync/coding/STATE.md`, and the last 20 lines of `~/agent-sync/coding/log.md` at task start, and append one log line at task end.

## Core House Rules

1. **Fork sync & no branches on research repos (`fork-sync`, Trigger Rules 39 & 88):** Confirm `origin` points to `brando90/ZIP-FIT` and `upstream` (`stair-lab/ZIP-FIT`) has `pushurl = no_push`. Never push to `upstream` and do NOT publish to PyPI without Elyas Obbad / Brando Miranda sign-off. Work straight on `main` (after `git fetch origin && git fetch upstream`). Put new experiments in `experiments/NN_<descriptive_setup>_start_<DDMonYYYY>/` (next free two-digit number: `18_`). Keep Brando's fork section at the top of `README.md`, followed by `---` and `# Original README (upstream, unchanged below)` with `upstream/main:README.md` byte-identical underneath.
2. **Verification & opt-in QA (Hard Rule 3):** Run deterministic checks (`python3 -m pytest -v`, `python3 example2.py`, `python3 experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/verify_numbers.py`, `cmp -s CLAUDE.md AGENTS.md`, `git diff --check`, secret scan) on every change before pushing. Model-reviewer QA (`light QA`, `mid QA` / `qa`, `mega QA`) runs **only** when Brando explicitly asks for it.
3. **No secrets in Git (Hard Rule 1):** Load tokens (`HF_TOKEN`, `~/keys/master_hf_token.txt`, etc.) at runtime only; never commit API keys or HuggingFace tokens. Inspect staged diffs before committing and stage explicit file paths only.
4. **Preserve frozen paper/submission packages:** Do not alter `paper_latex/DMLR_2026_ZipFit/`, `paper_latex/TMLR_2026_ZipFit/`, `experiments/01_dmlr_submission/`, or `experiments/03_tmlr_submission/` unless explicitly instructed. Active manuscript edits go to `paper_latex/DMLR_2026_ZipFit_v2/` and `paper_latex/mega_tech_report/`.
5. **Responses (Hard Rules 4, 10 & Trigger Rules 41, 79):** Keep replies short, results-first, spell-checked (`Miranda`), expand acronyms on first use, and close substantive replies with `[p N/10]` next steps and `**TLDR-end:** [ZIP-FIT: <task>] ...`.

## Project Overview

**ZIP-FIT** (Embedding-Free Data Selection via Compression-Based Alignment) ranks training sequences from large source corpora against a target validation set using either pairwise Normalized Compression Distance (NCD) or $O(N)$ asymmetric target-dictionary compression gain:

```text
NCD(A, B) = (compress(A + B) - min(compress(A), compress(B))) / max(compress(A), compress(B))
similarity = 1 - NCD(A, B)
zdict_gain(x; D_T) = (C_raw(x) - C_{D_T}(x)) / |x|
```

- **Paper:** <https://arxiv.org/abs/2410.18194>
- **PyPI package:** <https://pypi.org/project/zip-fit/> (note: source checkout is `1.1.0`; legacy Nov. 2024 PyPI `1.0.8`/`1.0.9` wheels await maintainer upload by Elyas Obbad)
- **License:** Apache 2.0
- **Core compute:** 1 CPU node (`multiprocessing.Pool` across CPU cores, or `max_workers=1` serial)

## Repository Structure

```text
ZIP-FIT/
├── zip_fit/                        # Published package (v1.1.0) + research submodules
│   ├── __init__.py                 # Public API: ZIPFIT, compute_zipfit_alignment, build_target_zdict, compute_zdict_gain
│   ├── zipfit.py                   # Core ZIPFIT class, lz4_block & zdict helpers, immutable config & O(N) accumulators
│   ├── lean4_utils.py / utils.py   # Legacy Lean 4 / training helpers
│   ├── data_src/                   # Math/Putnam dataset prep scripts
│   ├── eval/                       # Evaluation scripts & prompt templates
│   ├── main/                       # Training/eval entry points
│   ├── metrics/                    # TFA, TFCE, Lean 4 pass@k, log-likelihood metrics
│   └── nn_train/                   # Trainer/SFTTrainer/callbacks
├── tests/
│   └── test_zipfit.py              # Deterministic pytest suite (30 tests) for core zip_fit
├── experiments/                    # Numbered experiments + submission packages
│   ├── 00_model_tokenizers/ .. 08_train_eval_lean4/
│   ├── 01_dmlr_submission/         # Original DMLR submission package (frozen)
│   ├── 03_tmlr_submission/         # Original TMLR submission package (frozen)
│   ├── 09_tmlr_10742_major_revision_start_29Nov2026/ # TMLR #10742 reviews & major revision plan
│   ├── 10_dmlr_submission_v2_start_29Nov2026/        # DMLR v2 submission package + 17-method CPU mechanics study
│   ├── 11_tmlr_major_revision_phase1_start_29Nov2026/# Disjoint 82/82 HumanEval Qwen2.5-1.5B 11-arm length-control study
│   ├── 12_lean4_autoformalization_length_control_start_02Dec2026/ # Qwen2.5-1.5B Lean 4 ProofNet# + autoImplicit study
│   ├── 13_lean4_7b_powered_length_structure_start_13Dec2026/      # Qwen2.5-7B Lean 4 ProofNet# + within-length NCD + publishability.md
│   ├── 14_humaneval_target_eval_leakage_audit_start_13Dec2026/    # 48,600-doc HumanEval target-vs.-eval leakage audit
│   ├── 15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/ # Qwen2.5-7B Zstd target dict vs OLS-NCD vs 110M BGE-kNN
│   ├── 16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/ # zip_fit v1.1.0 parity/memory + Exp 13/15 adversarial/TOST closure
│   ├── 17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/ # Subpool/saturation + 6hRP W2 diversity/coverage + TMLR v2 anon + queued rejudge/HumanEval
│   ├── AF/                         # Legacy Autoformalization (AF) scripts
│   ├── rebuttals/zipfit/           # Legacy rebuttal fine-tuning & eval script
│   └── playground/                 # Exploratory scripts
├── data/                           # MiniF2F, ProofNet, Putnam-AXIOM prep & splits
├── paper_latex/                    # LaTeX sources & PDFs (DMLR_2026_ZipFit, TMLR_2026_ZipFit, DMLR_2026_ZipFit_v2, mega_tech_report)
├── example.py                      # HuggingFace dataset selection example
├── example2.py                     # Offline gzip/lz4 alignment demo
├── pyproject.toml / setup.py       # Synchronized v1.1.0 PEP 518 & setuptools configuration
├── AGENTS.md / CLAUDE.md           # Byte-identical agent instructions
└── README.md                       # Fork header + Ranked Experiment-Impact Guide + verbatim upstream README
```

## Public API & Compression Defaults

```python
from zip_fit import ZIPFIT, build_target_zdict, compute_zdict_gain, compute_zipfit_alignment
```

- `ZIPFIT(..., compression_algorithm=None, compress_level=None, scoring_mode="ncd")` supports pairwise NCD backends `("gzip", "lz4", "lz4_block", "zstd", "brotli", "lzma")` with paper-aligned `compress_level=None` defaults (`"gzip" -> 1`, `"lz4" -> 0`, `"lz4_block" -> 0`, `"zstd" -> 1`, `"brotli" -> None`, `"lzma" -> None`; default `compression_algorithm` resolves to `"lz4"` under `"ncd"` and `"zdict"` under `"zdict"`), plus separately named $O(N)$ raw-DEFLATE target-dictionary scoring via `scoring_mode="zdict"` or `compute_zdict_gain(...)` (explicitly rejecting incompatible pairwise `compression_algorithm` values in `"zdict"` mode).
- Configuration properties (`compression_algorithm`, `compress_level`, `scoring_mode`, `max_dict_bytes`, `filter_empty`, `max_workers`, `token_budget`, `include_scores`) are immutable after initialization; `load_jsonl` fails fast on missing files or malformed JSONL lines and `run()` writes atomically; empty/whitespace records are filtered by default (`filter_empty=True`) and zero-payload pairs score `0.0` against non-empty strings.
- `zstandard` (`"zstd"`) and `brotli` (`"brotli"`) remain optional lazy backends (`pip install -e ".[compression]"`).

## Development & Deterministic Verification Commands

```bash
pip install -e ".[dev]"
python3 -m pytest -v
python3 example2.py
python3 experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/verify_numbers.py
python3 ~/agents-config/skills/mega-tech-report/scripts/build_mega_report.py --check
cmp -s CLAUDE.md AGENTS.md
git diff --check
```

- Keep `version` (`1.1.0`) synchronized across `pyproject.toml`, `setup.py`, and `zip_fit/__init__.py`.
- Keep heavy GPU/Lean/LLM dependencies in `[project.optional-dependencies].research`, never in core `dependencies`.
- Maintain `AGENTS.md` and `CLAUDE.md` byte-identical at all times.
