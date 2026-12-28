#!/usr/bin/env python3
"""Deterministic claim-and-number verification across DMLR_2026_ZipFit_v2, mega_tech_report,
openreview_checklist_v2.md, and root README.md against primary experiment JSON records."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def assert_close(label: str, actual: float, expected: float, tol: float = 1e-4) -> None:
    if abs(actual - expected) > tol:
        raise AssertionError(f"{label}: actual={actual} != expected={expected} (tol={tol})")


def main() -> None:
    checks = 0

    # 1. Verify Exp 10 CPU mechanics JSON numbers
    cpu = json.loads(
        (ROOT / "experiments/10_dmlr_submission_v2_start_29Nov2026/results/cpu_mechanics_results.json").read_text(
            encoding="utf-8"
        )
    )
    mech = {row["method"]: row for row in cpu["experiment_a_mechanics"]}
    assert_close("gzip-1 mixed auroc", mech["gzip-1 (default)"]["mixed_auroc"], 0.5694, 1e-4)
    assert_close("lz4.frame-0 mixed auroc", mech["lz4.frame-0 (default)"]["mixed_auroc"], 0.5694, 1e-4)
    assert_close("raw DEFLATE mixed auroc", mech["raw DEFLATE (wbits=-15, L1)"]["mixed_auroc"], 0.5927, 1e-4)
    assert_close("raw LZ4.block mixed auroc", mech["raw LZ4.block (headerless)"]["mixed_auroc"], 0.9982, 1e-4)
    assert_close("zlib zdict L1 mixed auroc", mech["zlib zdict O(N) gain (L1)"]["mixed_auroc"], 1.0000, 1e-4)
    checks += 5

    sc185 = [r for r in cpu["experiment_c_scaling"] if r["n_targets"] == 185][0]
    assert_close("zdict speedup vs gzip1 at n=185", sc185["gzip1_ms"] / sc185["zdict1_ms"], 68.918, 0.05)
    assert_close("zdict speedup vs lz4_0 at n=185", sc185["lz4_0_ms"] / sc185["zdict1_ms"], 4.697, 0.05)
    checks += 2

    # 2. Verify Exp 10 reanalysis_stats.json LOO leverage numbers
    reanal = json.loads(
        (ROOT / "experiments/10_dmlr_submission_v2_start_29Nov2026/results/reanalysis_stats.json").read_text(
            encoding="utf-8"
        )
    )
    assert_close("GPT-2 R2", reanal["fig3_gpt2"]["r2"], 0.9036, 1e-4)
    assert_close("Mistral-7B R2", reanal["fig3_mistral7b"]["r2"], 0.7513, 1e-4)
    assert_close("Mistral-7B LOO ProofNet_Val R2", reanal["fig3_mistral7b_loo_proofnet_val"]["r2"], 0.1868, 1e-4)
    assert_close(
        "Mistral-7B ProofNet_Val Cook's D",
        reanal["fig3_mistral7b"]["loo"]["ProofNet_Val"]["cooks_d"],
        4.7243,
        1e-3,
    )
    checks += 4

    # 3. Verify Exp 11 disjoint HumanEval-B numbers
    exp11 = json.loads(
        (
            ROOT
            / "experiments/11_tmlr_major_revision_phase1_start_29Nov2026/final_executor_fix_11-30-2026/qa/independent_recompute.json"
        ).read_text(encoding="utf-8")
    )
    m11 = exp11["per_method"]
    assert_close("Exp 11 gzip_level0_control pass@1", m11["gzip_level0_control"]["pass@1"]["mean"], 37.66, 0.02)
    assert_close("Exp 11 length_matched_random pass@1", m11["length_matched_random"]["pass@1"]["mean"], 36.24, 0.02)
    assert_close("Exp 11 zipfit_gzip_l6 pass@1", m11["zipfit_gzip_l6"]["pass@1"]["mean"], 35.24, 0.02)
    assert_close("Exp 11 bm25 pass@1", m11["bm25"]["pass@1"]["mean"], 29.86, 0.02)
    checks += 4

    # 4. Verify Exp 14 leakage audit numbers
    exp14 = json.loads(
        (ROOT / "experiments/14_humaneval_target_eval_leakage_audit_start_13Dec2026/results/leakage_audit.json").read_text(
            encoding="utf-8"
        )
    )
    assert exp14["pool_docs"] == 48600
    checks += 1

    # 5. Verify Exp 13 & Exp 15 unified 7B Lean 4 numbers
    exp15 = json.loads(
        (ROOT / "experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/aggregate15.json").read_text(
            encoding="utf-8"
        )
    )
    m15 = exp15["methods"]
    for key, f1_exp, c1_exp in [
        ("zstd_dict_gain", 7.00, 21.17),
        ("zipfit_gzip_l6", 6.44, 19.47),
        ("zstd_dict_lenstrat", 5.81, 18.93),
        ("embedding_knn", 5.63, 16.22),
        ("gzip_level0_control", 5.23, 17.24),
        ("length_matched_random", 5.15, 16.52),
        ("ncd_top_lenstrat", 5.13, 18.25),
        ("ncd_ols_resid", 4.42, 16.62),
        ("random", 3.90, 12.66),
        ("ncd_bottom_lenstrat", 1.29, 5.76),
        ("base", 0.13, 0.50),
    ]:
        assert_close(f"Exp 15 {key} f@1", m15[key]["faithful@1"]["mean"] * 100, f1_exp, 0.02)
        assert_close(f"Exp 15 {key} c@1", m15[key]["compile@1"]["mean"] * 100, c1_exp, 0.02)
        checks += 2

    # 6. Verify Exp 16 local & SNAP closure numbers
    loc16 = json.loads(
        (
            ROOT
            / "experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/local_package_parity_and_memory.json"
        ).read_text(encoding="utf-8")
    )
    for k in ("gzip", "lz4", "lz4_block", "zdict"):
        assert loc16["parity_vs_exp10"][k]["max_abs_diff_vs_exp10_ref"] == 0.0
        checks += 1
    assert_close("Exp 16 memory reduction", loc16["memory_and_scaling_2000x185"]["peak_memory_reduction_ratio_ncd"], 28.19, 0.05)
    checks += 1

    snap16 = json.loads(
        (
            ROOT
            / "experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/exp13_15_statistical_and_zdict_closure.json"
        ).read_text(encoding="utf-8")
    )
    assert snap16["unparsed_judge_diagnostics"]["total_unique_unparsed_entries"] == 434
    assert snap16["unparsed_judge_diagnostics"]["unparsed_with_500char_tail_full_truncation_signature"] == 434
    assert_close(
        "Exp 16 stdlib zlib zdict 114k wall s",
        snap16["pool_ks_and_stdlib_zlib_zdict_114k_benchmark"]["zlib_zdict_32k_single_thread_wall_s"],
        5.89,
        0.02,
    )
    checks += 3

    # 7. Verify manuscript & checklist claim-hygiene invariants
    intro_tex = (ROOT / "paper_latex/DMLR_2026_ZipFit_v2/02_introduction.tex").read_text(encoding="utf-8")
    assert "restore cross-length invariance" not in intro_tex, "Stale cross-length invariance overclaim still in 02_introduction.tex"
    abs_tex = (ROOT / "paper_latex/DMLR_2026_ZipFit_v2/01_abstract.tex").read_text(encoding="utf-8")
    assert "eliminates both length-ratio collapse" not in abs_tex, "Stale abstract overclaim still in 01_abstract.tex"
    checklist_md = (
        ROOT / "experiments/10_dmlr_submission_v2_start_29Nov2026/openreview_checklist_v2.md"
    ).read_text(encoding="utf-8")
    assert "(Apache 2.0; pip install zip-fit)" not in checklist_md, "Unqualified pip install zip-fit still in openreview_checklist_v2.md"
    checks += 3

    # 8. Verify fork-sync README invariant if separator is present
    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    marker = "# Original README (upstream, unchanged below)\n\n"
    if marker in readme_text:
        import subprocess

        upstream_readme = subprocess.check_output(
            ["git", "show", "upstream/main:README.md"], cwd=ROOT, text=True
        )
        below = readme_text.split(marker, 1)[1]
        assert below == upstream_readme, "README content below upstream marker differs from upstream/main:README.md!"
        checks += 1

    print(f"VERIFY_NUMBERS_PASS: {checks}/{checks} deterministic checks passed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"VERIFY_NUMBERS_FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
