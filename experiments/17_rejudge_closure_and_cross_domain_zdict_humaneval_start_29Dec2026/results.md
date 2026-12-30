# Experiment 17 Results: Versioned-Cache `Qwen3.6-27B` Unparsed Re-Judge (`max_new_tokens=2048`), Cross-Domain Target-Dictionary & `zip_fit` v1.1.0 Disjoint HumanEval (`82/82`) Stress-Test, and Lean 4 Subpool Covariate Audit

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results.md>
**Companion Google Doc:** <https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.e5bpa7leq0iy>

Date: 12-29-2026
**Status:** RUNNING (started 12-29-2026 19:30 CST; pre-registered in [`PREREG.md`](PREREG.md) prior to execution)
**Last updated:** 12-29-2026 19:30 CST

| Phase | Status | Scope & Target Artifact |
|---|---|---|
| Phase 0: Pre-registration & sanity checks (`PREREG.md`, `TRAINING_SANITY_CHECKS.md`) | `DONE` | Frozen on `brando90/ZIP-FIT:main` before any Part A / Part B GPU outputs exist (`$0.00` spend) |
| Part C: SNAP `skampere3` CPU Lean 4 (`114,656`-doc) exact `zstd_dict_lmr` `KS` & subpool covariate audit + Python (`47,072`-doc) selection prep | `IN PROGRESS` | `select17_and_partC.py` -> `results/partC_lean4_and_python_selection_audit.json` (`0` GPUs on `skampere3`) |
| Part A: SNAP `mercury2` (`GPUs 1..6`) versioned-cache `Qwen3.6-27B` bf16 re-judge (`434` unparsed + `120` stratified parity controls at `max_new_tokens=2048`) | `PENDING` | `rejudge17_partA.py` -> `results/partA_rejudge_closure.json` (read-only original Exp 13/15 caches) |
| Part B: SNAP `mercury2` (`GPUs 1..9`) `24`-cell (`8` arms × `3` seeds) `Qwen2.5-1.5B` LoRA disjoint `82/82` HumanEval-B stress-test | `PENDING` | `run17_partB.py` -> `results/partB_humaneval_dictionary_stress_test.json` |
| Phase D: Manuscript, Mega Tech Report, Ranked `README.md`, Companion Google Doc, deterministic checks & Light QA (`1 model, 1 stage`) | `PENDING` | `00_dmlr_zipfit_v2.pdf`, `00_arxiv_zipfit_v3.pdf`, `00_tmlr_zipfit_v2_anon.pdf`, `mega_tech_report.pdf`, `verify_numbers.py`, `agy` Light QA |

## Numbers Obtained So Far
- Pre-sweep hardware & protocol verification complete: `Qwen/Qwen2.5-1.5B` LoRA (`r=64, alpha=128`, `SEQ=1024`, `bs=4, ga=4` = `16,384` tokens/step × `122` steps = `1,998,848` tokens) verified at `11,570.2 MiB` peak VRAM (`8.074 s`/step) on idle `mercury2` NVIDIA RTX A4000 (`16,376 MiB`); `Qwen/Qwen3.6-27B` (`6a9e13bd...`) chat template with `enable_thinking=False` verified byte-identical across `skampere3` and `mercury2`. Final experimental metrics pending completion of Parts C, A, and B.

**TLDR-end:** [ZIP-FIT: Exp 17 versioned re-judge & cross-domain HumanEval target-dictionary stress-test] Pre-registered Experiment 17 (`PREREG.md` + anonymous OSF/AsPredicted draft) on `origin/main` and starting SNAP CPU selection/covariate audit (`skampere3`) plus idle-GPU `mercury2` (`GPUs 1..9`) `Qwen3.6-27B` `434`-item re-judge and `24`-cell `Qwen2.5-1.5B` disjoint `82/82` HumanEval-B target-dictionary stress-test (`$0.00` spend).
