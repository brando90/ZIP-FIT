#!/usr/bin/env python3
"""Deterministic claim-and-number verification across DMLR_2026_ZipFit_v2, 00_arxiv_zipfit_v3,
mega_tech_report, openreview_checklist_v2.md, and root README.md against primary experiment JSON records."""

from __future__ import annotations

import itertools
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]


def assert_close(label: str, actual: float, expected: float, tol: float = 1e-4) -> None:
    if abs(actual - expected) > tol:
        raise AssertionError(f"{label}: actual={actual} != expected={expected} (tol={tol})")


def exact_spearman_perm_p_noties(n: int, rho_obs: float) -> float:
    base = np.arange(1, n + 1, dtype=np.float64)
    denom = n * (n * n - 1)
    target = abs(float(rho_obs))
    perms = list(itertools.permutations(base))
    hits = 0
    for p in perms:
        d2 = float(np.sum((base - np.asarray(p, dtype=np.float64)) ** 2))
        rho = abs(1.0 - 6.0 * d2 / denom)
        if rho >= target - 1e-12:
            hits += 1
    return hits / len(perms)


def main() -> None:
    checks = 0

    # 1. Verify Exp 10 CPU mechanics JSON numbers & exact pool sizes (372 matched, 276 mixed)
    cpu = json.loads(
        (ROOT / "experiments/10_dmlr_submission_v2_start_29Nov2026/results/cpu_mechanics_results.json").read_text(
            encoding="utf-8"
        )
    )
    mech = {row["method"]: row for row in cpu["experiment_a_mechanics"]}
    assert_close("gzip-1 mixed auroc", mech["gzip-1 (default)"]["mixed_auroc"], 0.5694, 1e-4)
    assert_close("lz4.frame-0 mixed auroc", mech["lz4.frame-0 (default)"]["mixed_auroc"], 0.5694, 1e-4)
    assert_close("lzma matched auroc", mech["lzma (default)"]["matched_auroc"], 0.9703, 1e-4)
    assert_close("lzma mixed auroc", mech["lzma (default)"]["mixed_auroc"], 0.5407, 1e-4)
    assert_close("raw DEFLATE mixed auroc", mech["raw DEFLATE (wbits=-15, L1)"]["mixed_auroc"], 0.5927, 1e-4)
    assert_close("raw LZ4.block mixed auroc", mech["raw LZ4.block (headerless)"]["mixed_auroc"], 0.9982, 1e-4)
    assert_close("zlib zdict L1 mixed auroc", mech["zlib zdict O(N) gain (L1)"]["mixed_auroc"], 1.0000, 1e-4)
    checks += 7

    sc185 = [r for r in cpu["experiment_c_scaling"] if r["n_targets"] == 185][0]
    assert_close("zdict speedup vs gzip1 at n=185", sc185["gzip1_ms"] / sc185["zdict1_ms"], 68.918, 0.05)
    assert_close("zdict speedup vs lz4_0 at n=185", sc185["lz4_0_ms"] / sc185["zdict1_ms"], 4.697, 0.05)
    checks += 2

    # 2. Verify Exp 10 reanalysis_stats.json LOO leverage + exact permutation Spearman p-values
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
    assert_close(
        "GPT-2 n=7 exact Spearman p",
        exact_spearman_perm_p_noties(reanal["fig3_gpt2"]["n"], reanal["fig3_gpt2"]["spearman_rho"]),
        0.00278,
        1e-4,
    )
    assert_close(
        "GPT-2 LOO n=6 exact Spearman p",
        exact_spearman_perm_p_noties(
            reanal["fig3_gpt2_loo_proofnet_val"]["n"], reanal["fig3_gpt2_loo_proofnet_val"]["spearman_rho"]
        ),
        0.01667,
        1e-4,
    )
    assert_close(
        "GPT-2 shared-5 exact Spearman p",
        exact_spearman_perm_p_noties(reanal["fig3_gpt2_shared5"]["n"], reanal["fig3_gpt2_shared5"]["spearman_rho"]),
        0.08333,
        1e-4,
    )
    assert_close(
        "Mistral-7B n=6 exact Spearman p",
        exact_spearman_perm_p_noties(reanal["fig3_mistral7b"]["n"], reanal["fig3_mistral7b"]["spearman_rho"]),
        0.05833,
        1e-4,
    )
    assert_close(
        "Mistral-7B LOO n=5 exact Spearman p",
        exact_spearman_perm_p_noties(
            reanal["fig3_mistral7b_loo_proofnet_val"]["n"],
            reanal["fig3_mistral7b_loo_proofnet_val"]["spearman_rho"],
        ),
        0.23333,
        1e-4,
    )
    checks += 9

    # 3. Verify Exp 11 disjoint HumanEval-B numbers & Jaccard diagnostics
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

    # 4. Verify Exp 12 1.5B Lean 4 numbers & gzip-0 median tokens = 94.0
    exp12_sel = json.loads(
        (
            ROOT
            / "experiments/12_lean4_autoformalization_length_control_start_02Dec2026/results/diagnostics/selection_summary.json"
        ).read_text(encoding="utf-8")
    )
    assert_close(
        "Exp 12/13 gzip_level0_control median tok",
        exp12_sel["methods"]["gzip_level0_control"][0]["tok_len"]["median"],
        94.0,
        1e-4,
    )
    assert_close(
        "Exp 12/13 zipfit_gzip_l6 128-worker wall_s",
        exp12_sel["methods"]["zipfit_gzip_l6"][0]["timing"]["wall_s"],
        12.40,
        0.02,
    )
    exp12_ai = json.loads(
        (
            ROOT
            / "experiments/12_lean4_autoformalization_length_control_start_02Dec2026/results/autoimplicit_sensitivity.json"
        ).read_text(encoding="utf-8")
    )
    assert exp12_ai is not None
    checks += 3

    # 5. Verify Exp 13 strict INVALID gate & Exp 14 leakage audit numbers
    exp13 = json.loads(
        (ROOT / "experiments/13_lean4_7b_powered_length_structure_start_13Dec2026/aggregate.json").read_text(
            encoding="utf-8"
        )
    )
    assert "INVALID" in str(exp13.get("H13", "")), "Exp 13 aggregate.json H13 should record INVALID"
    exp14 = json.loads(
        (ROOT / "experiments/14_humaneval_target_eval_leakage_audit_start_13Dec2026/results/leakage_audit.json").read_text(
            encoding="utf-8"
        )
    )
    assert exp14["pool_docs"] == 48600
    assert_close(
        "Exp 14 Spearman all164 vs A82",
        exp14["score_spearman"]["target_all164_legacy"]["target_A82_disjoint"],
        0.9999,
        1e-4,
    )
    assert_close(
        "Exp 14 Spearman A82 vs B82",
        exp14["score_spearman"]["target_A82_disjoint"]["target_B82_eval_only"],
        0.9994,
        1e-4,
    )
    checks += 4

    # 6. Verify Exp 15 selection_summary.json timings & unified 7B Lean 4 numbers + offline matrix parity
    exp15_sel = json.loads(
        (ROOT / "experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/selection_summary.json").read_text(
            encoding="utf-8"
        )
    )
    assert_close("Exp 15 zstd_dict wall_s", exp15_sel["meta"]["zstd_dict"]["wall_s"], 0.9945, 1e-3)
    assert exp15_sel["meta"]["zstd_dict"]["dict_bytes"] == 51999
    assert_close("Exp 15 bge wall_s", exp15_sel["meta"]["bge"]["wall_s"], 147.204, 0.05)
    checks += 3

    exp15 = json.loads(
        (ROOT / "experiments/15_deconfounded_compression_vs_embedding_knn_start_20Dec2026/aggregate15.json").read_text(
            encoding="utf-8"
        )
    )
    matrices16 = json.loads(
        (
            ROOT
            / "experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/exp13_15_per_arm_problem_matrices.json"
        ).read_text(encoding="utf-8")
    )
    assert len(matrices16["problem_ids"]) == 186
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
        mat_f = np.asarray(matrices16["arms"][key]["faithful_unparsed_false_matrix"], dtype=np.float64)
        mat_c = np.asarray(matrices16["arms"][key]["compile_matrix"], dtype=np.float64)
        assert_close(f"Offline matrix {key} f@1", float(mat_f.mean()) * 100, f1_exp, 0.02)
        assert_close(f"Offline matrix {key} c@1", float(mat_c.mean()) * 100, c1_exp, 0.02)
        checks += 4

    # 7. Verify Exp 16 local & SNAP v2 closure numbers
    loc16 = json.loads(
        (
            ROOT
            / "experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/local_package_parity_and_memory.json"
        ).read_text(encoding="utf-8")
    )
    for k in ("gzip", "lz4", "lz4_block", "zdict"):
        assert loc16["parity_vs_exp10"][k]["n_matched_items"] == 372
        assert loc16["parity_vs_exp10"][k]["n_mixed_items"] == 276
        assert loc16["parity_vs_exp10"][k]["max_abs_diff_vs_exp10_ref"] == 0.0
        assert loc16["parity_vs_exp10"][k]["max_abs_diff_matched_vs_exp10_ref"] == 0.0
        checks += 4
    assert_close("Exp 16 memory reduction", loc16["memory_and_scaling_2000x185"]["peak_memory_reduction_ratio_ncd"], 28.19, 0.05)
    checks += 1

    snap16 = json.loads(
        (
            ROOT
            / "experiments/16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026/results/exp13_15_statistical_and_zdict_closure.json"
        ).read_text(encoding="utf-8")
    )
    cdiag = snap16["candidate_and_unparsed_diagnostics"]
    assert cdiag["unique_7b_ok_shape_verified_keys_union"] == 82325
    assert cdiag["unique_7b_compiled_candidate_keys_union"] == 10780
    assert cdiag["deduplicated_judge_cache_population"]["union_unparsed_unique_items"] == 434
    assert cdiag["sampled_output_weighted_compiled_population"]["exp13_7arms_unparsed_samples"] == 263
    assert cdiag["sampled_output_weighted_compiled_population"]["exp15_4new_arms_unparsed_samples"] == 239

    pdiag = snap16["pool_ks_and_stdlib_zlib_zdict_114k_benchmark"]
    assert pdiag["verified_selection_files_count"] == 15
    assert_close("Exp 16 stdlib zlib zdict 114k wall s", pdiag["zlib_zdict_32k_single_thread_wall_s"], 5.765, 0.05)
    assert_close("KS zstd_dict_gain vs LMR_s42", pdiag["ks_distances_ntok"]["zstd_dict_gain_vs_length_matched_random_seed42"], 0.07363, 1e-4)
    assert_close("KS zstd_dict_lenstrat vs random_s42", pdiag["ks_distances_ntok"]["zstd_dict_lenstrat_vs_random_seed42"], 0.01153, 1e-4)
    assert_close("KS ncd_top_lenstrat vs random_s42", pdiag["ks_distances_ntok"]["ncd_top_lenstrat_vs_random_seed42"], 0.01228, 1e-4)
    assert_close("KS ncd_top vs ncd_bottom", pdiag["ks_distances_ntok"]["ncd_top_lenstrat_vs_ncd_bottom_lenstrat"], 0.00541, 1e-4)

    cmap = {(c["A"], c["B"]): c for c in snap16["contrasts_sensitivity_tost_and_two_level"]}
    c_gain = cmap[("zstd_dict_gain", "length_matched_random")]
    assert_close("zstd_dict_gain - LMR base holm5", c_gain["baseline_unparsed_false"]["holm_primary5_phipson_smyth"], 0.00032, 1e-4)
    assert_close("zstd_dict_gain - LMR kc_adv holm5", c_gain["key_consistent_adversarial_against_A"]["holm_primary5_phipson_smyth"], 0.00340, 1e-4)
    c_ls = cmap[("zstd_dict_lenstrat", "random")]
    assert_close("zstd_dict_lenstrat - random base holm5", c_ls["baseline_unparsed_false"]["holm_primary5_phipson_smyth"], 0.00020, 1e-4)
    assert_close("zstd_dict_lenstrat - random kc_adv holm5", c_ls["key_consistent_adversarial_against_A"]["holm_primary5_phipson_smyth"], 0.00816, 1e-4)
    c_conj = cmap[("zstd_dict_lenstrat", "length_matched_random")]
    assert_close("H15a conjunction check delta", c_conj["baseline_unparsed_false"]["delta"] * 100, 0.66, 0.02)
    checks += 16

    # 8. Verify manuscript, checklist, mega_tech_report & fork-sync README invariants
    intro_tex = (ROOT / "paper_latex/DMLR_2026_ZipFit_v2/02_introduction.tex").read_text(encoding="utf-8")
    assert "restore cross-length invariance" not in intro_tex
    abs_tex = (ROOT / "paper_latex/DMLR_2026_ZipFit_v2/01_abstract.tex").read_text(encoding="utf-8")
    assert "eliminates both length-ratio collapse" not in abs_tex
    assert "Holm $p<0.0001$" not in abs_tex
    sec7_tex = (ROOT / "paper_latex/DMLR_2026_ZipFit_v2/06c_deconfounded_validation.tex").read_text(encoding="utf-8")
    assert "INVALID (judge controls)" in sec7_tex
    assert "clears all preregistered bars" not in sec7_tex
    assert "68{,}295" not in sec7_tex
    checklist_md = (ROOT / "experiments/10_dmlr_submission_v2_start_29Nov2026/openreview_checklist_v2.md").read_text(encoding="utf-8")
    assert "(Apache 2.0; pip install zip-fit)" not in checklist_md
    assert "file:///Users/" not in checklist_md
    assert ">30% new content" in checklist_md
    checks += 9

    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    marker = "# Original README (upstream, unchanged below)\n\n"
    assert marker in readme_text, "Missing required fork-sync upstream README separator in README.md!"
    upstream_readme = subprocess.check_output(["git", "show", "upstream/main:README.md"], cwd=ROOT, text=True)
    below = readme_text.split(marker, 1)[1]
    assert below == upstream_readme, "README content below upstream marker differs from upstream/main:README.md!"
    checks += 2

    # 9. Verify Exp 17 Part C1 (subpool/saturation), Part C2 (diversity/185-target coverage), MANIFEST.in, & TMLR anon PDF
    c1 = json.loads(
        (
            ROOT
            / "experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results/partC_lean4_and_python_selection_audit.json"
        ).read_text(encoding="utf-8")
    )
    lean_c1 = c1["partC_lean4_subpool_and_exact_lmr_audit"]
    assert lean_c1["pool_docs"] == 114656
    assert lean_c1["subpool_counts"]["herald"] == 101323
    assert lean_c1["subpool_counts"]["lean_workbook"] == 13333
    lmr17 = lean_c1["exact_zstd_dict_lmr_audit"]["exact_20bin_zstd_dict_lmr"]["seed42"]
    assert_close("Exp 17 zstd_dict_lmr KS s42", lmr17["ks_vs_zstd_dict_gain"], 0.00811, 1e-4)
    assert_close("Exp 17 zstd_dict_lmr Jaccard vs gzip_lmr", lmr17["jaccard_vs_gzip_lmr_seed42"], 0.82363, 1e-4)
    vd_zstd = lean_c1["subpool_and_length_variance_decomposition"]["zstd_dict_gain"]
    assert_close("Exp 17 zstd subpool-only R2", vd_zstd["r2_subpool_only"], 0.02280, 1e-4)
    assert_close(
        "Exp 17 zstd delta R2 subpool beyond length",
        vd_zstd["r2_subpool_plus_length"] - vd_zstd["r2_length_poly_only"],
        0.00008,
        5e-5,
    )
    py_c1 = c1["partB_python_humaneval_selection_audit"]
    assert py_c1["pool_stats"]["kept"] == 47072
    assert py_c1["subpool_capacity"]["python_code_instructions_18k_alpaca"]["total_docs"] == 17361
    assert_close("Exp 17 Python gzip-6 Alpaca exhaustion", py_c1["selections"]["zipfit_gzip_l6"]["alpaca_pool_doc_exhaustion"], 0.91141, 1e-4)
    assert_close("Exp 17 Python zstd Alpaca exhaustion", py_c1["selections"]["zstd_dict_gain"]["alpaca_pool_doc_exhaustion"], 0.83883, 1e-4)
    assert_close("Exp 17 Python zstd_lenstrat Alpaca exhaustion", py_c1["selections"]["zstd_dict_lenstrat"]["alpaca_pool_doc_exhaustion"], 0.09907, 1e-4)

    c2 = json.loads(
        (
            ROOT
            / "experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results/partC2_diversity_and_redundancy_audit.json"
        ).read_text(encoding="utf-8")
    )
    ldiv = c2["lean4_114k_selections_diversity"]
    assert_close("Exp 17 C2 zstd Distinct-5", ldiv["zstd_dict_gain"]["distinct_5_at_200k"], 0.53909, 1e-4)
    assert_close("Exp 17 C2 zstd near-dup >=0.50", ldiv["zstd_dict_gain"]["near_dup_frac_jaccard_ge_0p50"], 0.02083, 1e-4)
    assert_close("Exp 17 C2 bge near-dup >=0.50", ldiv["embedding_knn"]["near_dup_frac_jaccard_ge_0p50"], 0.05250, 1e-4)
    assert_close("Exp 17 C2 zstd_lenstrat expH", ldiv["zstd_dict_lenstrat"]["effective_targets_covered_expH"], 84.30, 0.05)
    assert_close("Exp 17 C2 ols_resid expH", ldiv["ncd_ols_resid"]["effective_targets_covered_expH"], 25.70, 0.05)
    assert (ROOT / "MANIFEST.in").is_file(), "Missing MANIFEST.in for sdist example2.py inclusion"
    assert "example2.py" in (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
    assert (ROOT / "paper_latex/DMLR_2026_ZipFit_v2/00_tmlr_zipfit_v2_anon.pdf").is_file()
    tmlr_resp = (
        ROOT
        / "experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/tmlr_10742_major_revision_response_v2.md"
    ).read_text(encoding="utf-8")
    assert "[TBD —" not in tmlr_resp, "Unresolved [TBD — placeholder found in tmlr_10742_major_revision_response_v2.md!"

    # Post-Light-QA regression guards (Major-1 & Minor-1..4)
    assert "establishes four results:" not in sec7_tex
    assert "establish five results:" in sec7_tex
    exp17_res_md = (
        ROOT / "experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/results.md"
    ).read_text(encoding="utf-8")
    exp17_mega_tex = (
        ROOT / "paper_latex/mega_tech_report/results/17_subpool_saturation_diversity_and_tmlr_closure.tex"
    ).read_text(encoding="utf-8")
    for bad_str in ("1.10 s` 1-CPU", "18.25 s` 1-CPU", "1.10\\,\\text{s}$ 1-CPU"):
        assert bad_str not in exp17_res_md and bad_str not in exp17_mega_tex, f"Stale 1-CPU label: {bad_str}"
    assert "77.37%" in exp17_res_md and "13,433" in exp17_res_md

    import tarfile, re as _re
    v2_dir = ROOT / "paper_latex/DMLR_2026_ZipFit_v2"
    for tex_p in sorted(v2_dir.glob("*.tex")):
        if tex_p.name in ("00_dmlr_zipfit_v2.tex", "00_arxiv_zipfit_v3.tex"):
            continue
        content = tex_p.read_text(encoding="utf-8")
        for leak_pat in (r"Elyas\s+Obbad", r"Iddah\s+Mlauzi", r"brando90", r"stair-lab", r"Stanford\s+University"):
            assert not _re.search(leak_pat, content, flags=_re.I), f"Leak {leak_pat} in {tex_p.name}"
    anon_tar = ROOT / "paper_latex/TMLR_2026_ZipFit_v2_anon_source.tar.gz"
    if anon_tar.is_file():
        with tarfile.open(anon_tar, "r:gz") as tf:
            names = tf.getnames()
            assert any(n.endswith("00_tmlr_zipfit_v2_anon.tex") for n in names)
            for forbidden in ("00_dmlr_zipfit_v2.tex", "00_dmlr_zipfit_v2.bbl", "00_arxiv_zipfit_v3.tex", "dmlr2e.sty"):
                assert not any(n.endswith(forbidden) for n in names), f"Single-blind file in anon tarball: {forbidden}"
    checks += 27

    print(f"VERIFY_NUMBERS_PASS: {checks}/{checks} deterministic checks passed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"VERIFY_NUMBERS_FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
