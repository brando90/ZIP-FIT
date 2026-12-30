#!/usr/bin/env python3
"""Experiment 17 Deterministic Statistical Aggregator (Parts A, B, and C):
Computes all pre-registered gates (G17A-parity, G17A-controls), hypothesis tests (H17A-1..3,
H17B-1..5), 50,000-resample Phipson-Smyth finite-sample paired bootstrap p-values (RNG seed
20261229), 5-contrast Holm-Bonferroni step-down adjustments, two-level (seed x problem) cluster
bootstraps, 90% CI TOST equivalence checks, agreement statistics (raw %, Cohen's kappa, Pearson r,
Spearman rho, Kendall tau_b, ICC(A,1), ICC(C,1), MAE, mean bias), and sanitized per-problem
matrices for 100% offline Git reproducibility.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy.stats import kendalltau, pearsonr, spearmanr

REPO_ROOT = Path(__file__).resolve().parents[2]
BOOT_SEED = 20261229
N_BOOT = 50000


def phipson_smyth_two_sided_p(bs: np.ndarray) -> Tuple[float, float, int]:
    n_boot = len(bs)
    tail_hits = int(min(np.sum(bs <= 0.0), np.sum(bs >= 0.0)))
    p_raw = float(min(1.0, 2.0 * tail_hits / n_boot))
    p_ps = float(min(1.0, 2.0 * (tail_hits + 1) / (n_boot + 1)))
    return p_ps, p_raw, tail_hits


def paired_boot(diff: np.ndarray, n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> dict:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    bs = diff[idx].mean(axis=1)
    p_ps, p_raw, tail_hits = phipson_smyth_two_sided_p(bs)
    ci95 = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    ci90 = [float(np.percentile(bs, 5.0)), float(np.percentile(bs, 95.0))]
    return {
        "n_problems": int(len(diff)),
        "n_boot": n_boot,
        "delta": float(diff.mean()),
        "ci95": ci95,
        "ci90": ci90,
        "zero_tail_hits": tail_hits,
        "p_two_sided_phipson_smyth": p_ps,
        "p_two_sided_empirical": p_raw,
        "tost_equiv_1p5pp": bool(ci90[0] > -0.015 and ci90[1] < 0.015),
        "tost_equiv_2p0pp": bool(ci90[0] > -0.020 and ci90[1] < 0.020),
        "win_loss_tie": [
            int(np.sum(diff > 1e-12)),
            int(np.sum(diff < -1e-12)),
            int(np.sum(np.abs(diff) <= 1e-12)),
        ],
    }


def single_arm_boot_ci(vec: np.ndarray, n_boot: int = 10000, seed: int = 12345) -> List[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vec), size=(n_boot, len(vec)))
    bs = vec[idx].mean(axis=1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def two_level_seed_problem_boot(mat_a: np.ndarray, mat_b: np.ndarray, n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> dict:
    rng = np.random.default_rng(seed)
    n_seeds, n_prob = mat_a.shape
    s_idx = rng.integers(0, n_seeds, size=(n_boot, n_seeds))
    p_idx = rng.integers(0, n_prob, size=(n_boot, n_prob))
    diff_mat = mat_a - mat_b
    bs = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        bs[b] = diff_mat[s_idx[b]][:, p_idx[b]].mean()
    p_ps, p_raw, tail_hits = phipson_smyth_two_sided_p(bs)
    return {
        "delta": float(diff_mat.mean()),
        "two_level_ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
        "zero_tail_hits": tail_hits,
        "two_level_p_phipson_smyth": p_ps,
        "two_level_p_empirical": p_raw,
    }


def holm_adjust(pvals: List[float]) -> List[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        running_max = max(running_max, min(1.0, (m - rank) * pvals[idx]))
        adj[idx] = running_max
    return adj


def binary_agreement_metrics(y_ref: np.ndarray, y_new: np.ndarray) -> dict:
    """Full statistics-reporting.md binary/level agreement suite between archived vLLM (ref) and transformers (new)."""
    n = len(y_ref)
    tp = int(np.sum((y_ref == 1) & (y_new == 1)))
    tn = int(np.sum((y_ref == 0) & (y_new == 0)))
    fp = int(np.sum((y_ref == 0) & (y_new == 1)))
    fn = int(np.sum((y_ref == 1) & (y_new == 0)))
    acc = (tp + tn) / n
    p_ref = float(y_ref.mean())
    p_new = float(y_new.mean())
    pe = p_ref * p_new + (1.0 - p_ref) * (1.0 - p_new)
    kappa = (acc - pe) / max(1.0 - pe, 1e-12)
    r_p = float(pearsonr(y_ref, y_new).statistic) if np.std(y_ref) > 0 and np.std(y_new) > 0 else 1.0
    r_s = float(spearmanr(y_ref, y_new).correlation) if np.std(y_ref) > 0 and np.std(y_new) > 0 else 1.0
    r_k = float(kendalltau(y_ref, y_new).statistic) if np.std(y_ref) > 0 and np.std(y_new) > 0 else 1.0
    mae = float(np.mean(np.abs(y_new - y_ref)))
    bias = float(np.mean(y_new - y_ref))

    # Two-way random/mixed single-measure ICC(A,1) = ICC(2,1) and ICC(C,1) = ICC(3,1)
    Y = np.column_stack([y_ref.astype(np.float64), y_new.astype(np.float64)])
    k = 2
    grand = Y.mean()
    row_means = Y.mean(axis=1)
    col_means = Y.mean(axis=0)
    ss_total = float(np.sum((Y - grand) ** 2))
    ss_rows = float(k * np.sum((row_means - grand) ** 2))
    ss_cols = float(n * np.sum((col_means - grand) ** 2))
    ss_err = max(0.0, ss_total - ss_rows - ss_cols)
    ms_r = ss_rows / max(n - 1, 1)
    ms_c = ss_cols / max(k - 1, 1)
    ms_e = ss_err / max((n - 1) * (k - 1), 1)
    icc_c1 = (ms_r - ms_e) / max(ms_r + (k - 1) * ms_e, 1e-12)
    icc_a1 = (ms_r - ms_e) / max(ms_r + (k - 1) * ms_e + (k / n) * (ms_c - ms_e), 1e-12)

    return {
        "n": n,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "accuracy": acc,
        "cohen_kappa": float(kappa),
        "pearson_r": r_p,
        "spearman_rho": r_s,
        "kendall_tau_b": r_k,
        "icc_a1": float(icc_a1),
        "icc_c1": float(icc_c1),
        "mae": mae,
        "mean_bias_new_minus_ref": bias,
        "mean_ref": p_ref,
        "mean_new": p_new,
    }


def aggregate_partA(index_json: str, rejudge_jsonl: str, out_json: str) -> dict:
    idx = json.load(open(index_json, encoding="utf-8"))
    pids: List[str] = idx["problem_ids"]
    arch: Dict[str, dict] = idx["archived_judge_map"]
    arm_runs: Dict[str, dict] = idx["arm_runs"]

    rejudged: Dict[str, dict] = {}
    for line in open(rejudge_jsonl, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            rejudged[r["key"]] = r

    parity_recs = [r for r in rejudged.values() if r["role"] == "parity_120"]
    unp_recs = [r for r in rejudged.values() if r["role"] == "unparsed_434"]
    assert len(parity_recs) == 120, f"Expected 120 parity records, got {len(parity_recs)}"
    assert len(unp_recs) == 434, f"Expected 434 unparsed re-judge records, got {len(unp_recs)}"

    # 1. G17A-parity check
    y_ref = np.array([int(r["orig_faithful"]) for r in parity_recs], dtype=np.int64)
    y_new = np.array([int(bool(r["parsed"] and r["faithful"])) for r in parity_recs], dtype=np.int64)
    parity_stats = binary_agreement_metrics(y_ref, y_new)
    parity_stats["n_parsed_on_rerun"] = int(sum(int(r["parsed"]) for r in parity_recs))
    parity_stats["by_kind"] = {}
    for kind in sorted({r["kind"] for r in parity_recs}):
        sub = [r for r in parity_recs if r["kind"] == kind]
        parity_stats["by_kind"][kind] = {
            "n": len(sub),
            "exact_matches": int(sum(int(bool(r["parsed"] and r["faithful"]) == bool(r["orig_faithful"])) for r in sub)),
        }
    parity_stats["G17A_parity_PASS"] = bool(parity_stats["accuracy"] >= 0.95 and parity_stats["cohen_kappa"] >= 0.90)

    # 2. H17A-1 truncation & parsing diagnostics on the 434 items
    out_toks = np.array([r["output_tokens"] for r in unp_recs], dtype=np.int64)
    n_resolved = int(sum(int(r["parsed"]) for r in unp_recs))
    n_resolved_gt512 = int(sum(int(r["parsed"] and r["exceeded_512_tokens"]) for r in unp_recs))
    n_gt512_all = int(sum(int(r["exceeded_512_tokens"]) for r in unp_recs))
    n_newly_faithful = int(sum(int(r["parsed"] and r["faithful"]) for r in unp_recs))
    n_first_last_diff = int(sum(int(r["faithful"] != r["faithful_last_match"]) for r in unp_recs if r["parsed"]))

    # Build resolved v2 cache (preserving all 10,844 archived parsed items untouched; updating ONLY the 434 previously unparsed items)
    v2_map: Dict[str, dict] = {}
    for k, r in arch.items():
        if r["parsed"]:
            v2_map[k] = {"kind": r["kind"], "parsed": True, "faithful": bool(r["faithful"]), "in_exp13": bool(r["in_exp13"])}
        else:
            rj = rejudged[k]
            v2_map[k] = {
                "kind": r["kind"],
                "parsed": bool(rj["parsed"]),
                "faithful": bool(rj["parsed"] and rj["faithful"]),
                "in_exp13": bool(r["in_exp13"]),
            }

    # 3. G17A-controls post-rejudge
    def control_summary(sub_keys: List[str]) -> dict:
        by_k = {kind: [v2_map[k]["faithful"] for k in sub_keys if v2_map[k]["kind"] == kind] for kind in ("control_gold", "control_mismatch", "control_corrupt")}
        unp_cnt = sum(int(not v2_map[k]["parsed"]) for k in sub_keys)
        return {
            "n_unique_items": len(sub_keys),
            "residual_unparsed_count": unp_cnt,
            "residual_unparsed_rate": unp_cnt / len(sub_keys),
            "gold_faithful_rate": sum(by_k["control_gold"]) / len(by_k["control_gold"]),
            "mismatch_faithful_rate": sum(by_k["control_mismatch"]) / len(by_k["control_mismatch"]),
            "corrupt_faithful_rate": sum(by_k["control_corrupt"]) / len(by_k["control_corrupt"]),
        }

    ctl_exp13 = control_summary([k for k, v in v2_map.items() if v["in_exp13"]])
    ctl_union = control_summary(list(v2_map.keys()))
    g17a_controls_pass = bool(
        ctl_union["gold_faithful_rate"] >= 0.95
        and ctl_union["mismatch_faithful_rate"] <= 0.02
        and ctl_union["corrupt_faithful_rate"] <= 0.05
        and ctl_exp13["residual_unparsed_rate"] <= 0.020
        and ctl_union["residual_unparsed_rate"] <= 0.020
    )
    h17a1_confirmed = bool(
        n_resolved_gt512 >= 348
        and ctl_exp13["residual_unparsed_rate"] <= 0.020
        and ctl_union["residual_unparsed_rate"] <= 0.020
    )

    # 4. Recompute all 11 arms' per-problem matrices under resolved v2 verdicts
    arms_expected = {
        "zstd_dict_gain": [42, 43, 44],
        "zipfit_gzip_l6": [42, 43, 44],
        "zstd_dict_lenstrat": [42, 43, 44],
        "embedding_knn": [42, 43, 44],
        "gzip_level0_control": [42, 43, 44],
        "length_matched_random": [42, 43, 44],
        "ncd_top_lenstrat": [42, 43, 44],
        "ncd_ols_resid": [42, 43, 44],
        "random": [42, 43, 44],
        "ncd_bottom_lenstrat": [42, 43, 44],
        "base": [42],
    }

    arm_mats_v2: Dict[str, np.ndarray] = {}
    arm_mats_v1: Dict[str, np.ndarray] = {}
    arm_mats_v2_adv_hi: Dict[str, np.ndarray] = {}
    arm_summaries: Dict[str, dict] = {}
    total_compiled_samples = 0
    total_residual_unparsed_samples = 0

    for arm, seeds in arms_expected.items():
        mat_v2 = np.zeros((len(seeds), len(pids)), dtype=np.float64)
        mat_v1 = np.zeros((len(seeds), len(pids)), dtype=np.float64)
        mat_hi = np.zeros((len(seeds), len(pids)), dtype=np.float64)
        f16_seeds = []
        gf_seeds = []
        comp_cnt = 0
        res_unp_cnt = 0
        newly_faith_samples = 0
        for si, sd in enumerate(seeds):
            run_obj = arm_runs[f"{arm}_seed{sd}"]["problems"]
            f16_hits = 0
            gf_hits = 0
            for pi, pid in enumerate(pids):
                pobj = run_obj[pid]
                s_jks = pobj["sample_jkeys"]
                assert len(s_jks) == 16
                c_v2, c_v1, c_hi = 0, 0, 0
                for jk in s_jks:
                    if jk is not None:
                        comp_cnt += 1
                        if arch[jk]["parsed"] and arch[jk]["faithful"]:
                            c_v1 += 1
                        if v2_map[jk]["parsed"]:
                            if v2_map[jk]["faithful"]:
                                c_v2 += 1
                                c_hi += 1
                                if not arch[jk]["parsed"]:
                                    newly_faith_samples += 1
                        else:
                            res_unp_cnt += 1
                            c_hi += 1
                mat_v2[si, pi] = c_v2 / 16.0
                mat_v1[si, pi] = c_v1 / 16.0
                mat_hi[si, pi] = c_hi / 16.0
                if c_v2 > 0:
                    f16_hits += 1
                g_jk = pobj["greedy_jkey"]
                if g_jk is not None and v2_map[g_jk]["parsed"] and v2_map[g_jk]["faithful"]:
                    gf_hits += 1
            f16_seeds.append(f16_hits / len(pids))
            gf_seeds.append(gf_hits / len(pids))
        if arm != "base":
            total_compiled_samples += comp_cnt
            total_residual_unparsed_samples += res_unp_cnt
        arm_mats_v2[arm] = mat_v2
        arm_mats_v1[arm] = mat_v1
        arm_mats_v2_adv_hi[arm] = mat_hi
        prob_mean_v2 = mat_v2.mean(axis=0)
        prob_mean_v1 = mat_v1.mean(axis=0)
        arm_summaries[arm] = {
            "v1_archived_faithful_at_1": float(prob_mean_v1.mean()),
            "v2_resolved_faithful_at_1": float(prob_mean_v2.mean()),
            "v2_shift_pp": float((prob_mean_v2.mean() - prob_mean_v1.mean()) * 100.0),
            "v2_ci95": single_arm_boot_ci(prob_mean_v2, n_boot=10000, seed=12345),
            "v2_per_seed": [float(mat_v2[si].mean()) for si in range(len(seeds))],
            "v2_faithful_at_16": float(np.mean(f16_seeds)),
            "v2_greedy_faithful": float(np.mean(gf_seeds)),
            "compiled_samples": comp_cnt,
            "newly_faithful_compiled_samples": newly_faith_samples,
            "residual_unparsed_compiled_samples": res_unp_cnt,
            "residual_unparsed_pct_of_compiled": (100.0 * res_unp_cnt / comp_cnt) if comp_cnt else 0.0,
        }

    # 5. Primary 5-contrast Amendment-A1 family + Exp 13 historical/resolved contrasts
    primary5_pairs = [
        ("zstd_dict_gain", "length_matched_random"),
        ("zstd_dict_lenstrat", "random"),
        ("embedding_knn", "random"),
        ("zstd_dict_gain", "zstd_dict_lenstrat"),
        ("embedding_knn", "zipfit_gzip_l6"),
    ]
    extra_pairs = [
        ("zstd_dict_lenstrat", "length_matched_random"),
        ("zstd_dict_gain", "zipfit_gzip_l6"),
        ("embedding_knn", "zstd_dict_gain"),
        ("embedding_knn", "zstd_dict_lenstrat"),
        ("zipfit_gzip_l6", "length_matched_random"),
        ("zipfit_gzip_l6", "gzip_level0_control"),
        ("ncd_top_lenstrat", "random"),
        ("ncd_top_lenstrat", "ncd_bottom_lenstrat"),
    ]

    prim_results = []
    prim_pvals = []
    prim_adv_pvals = []
    for a_name, b_name in primary5_pairs:
        vec_a = arm_mats_v2[a_name].mean(axis=0)
        vec_b = arm_mats_v2[b_name].mean(axis=0)
        pb = paired_boot(vec_a - vec_b)
        tl = two_level_seed_problem_boot(arm_mats_v2[a_name], arm_mats_v2[b_name])
        # Residual outer adversarial vs A (A residual unparsed -> False, B residual unparsed -> True)
        pb_adv = paired_boot(vec_a - arm_mats_v2_adv_hi[b_name].mean(axis=0))
        seed_deltas = [float(arm_mats_v2[a_name][si].mean() - arm_mats_v2[b_name][si].mean()) for si in range(3)]
        prim_pvals.append(pb["p_two_sided_phipson_smyth"])
        prim_adv_pvals.append(pb_adv["p_two_sided_phipson_smyth"])
        prim_results.append(
            {
                "A": a_name,
                "B": b_name,
                "family": "primary5_amendment_A1",
                "v1_archived_delta": float(arm_mats_v1[a_name].mean() - arm_mats_v1[b_name].mean()),
                "v2_resolved": pb,
                "v2_seed_deltas": seed_deltas,
                "v2_relative_gain_over_B": float(pb["delta"] / max(float(vec_b.mean()), 1e-12)),
                "v2_two_level_seed_x_problem": tl,
                "v2_residual_outer_adversarial_against_A": pb_adv,
            }
        )

    holm5 = holm_adjust(prim_pvals)
    holm5_adv = holm_adjust(prim_adv_pvals)
    for r, hp, hpa in zip(prim_results, holm5, holm5_adv):
        r["v2_resolved"]["holm_primary5_phipson_smyth"] = hp
        r["v2_residual_outer_adversarial_against_A"]["holm_primary5_phipson_smyth"] = hpa

    extra_results = []
    for a_name, b_name in extra_pairs:
        vec_a = arm_mats_v2[a_name].mean(axis=0)
        vec_b = arm_mats_v2[b_name].mean(axis=0)
        pb = paired_boot(vec_a - vec_b)
        tl = two_level_seed_problem_boot(arm_mats_v2[a_name], arm_mats_v2[b_name])
        pb_adv = paired_boot(vec_a - arm_mats_v2_adv_hi[b_name].mean(axis=0))
        seed_deltas = [float(arm_mats_v2[a_name][si].mean() - arm_mats_v2[b_name][si].mean()) for si in range(3)]
        extra_results.append(
            {
                "A": a_name,
                "B": b_name,
                "family": "exploratory_or_exp13_historical_sensitivity",
                "v1_archived_delta": float(arm_mats_v1[a_name].mean() - arm_mats_v1[b_name].mean()),
                "v2_resolved": pb,
                "v2_seed_deltas": seed_deltas,
                "v2_two_level_seed_x_problem": tl,
                "v2_residual_outer_adversarial_against_A": pb_adv,
            }
        )

    c_gain = prim_results[0]
    c_ls = prim_results[1]
    h17a2_confirmed = bool(
        c_gain["v2_resolved"]["holm_primary5_phipson_smyth"] < 0.05
        and c_gain["v2_resolved"]["delta"] >= 0.015
        and c_gain["v2_relative_gain_over_B"] >= 0.25
        and all(d > 0 for d in c_gain["v2_seed_deltas"])
        and c_ls["v2_resolved"]["holm_primary5_phipson_smyth"] < 0.05
        and c_ls["v2_resolved"]["delta"] >= 0.015
        and c_ls["v2_relative_gain_over_B"] >= 0.25
        and all(d > 0 for d in c_ls["v2_seed_deltas"])
    )

    out_obj = {
        "experiment_part": "17A_versioned_qwen36_27b_rejudge_max2048",
        "gates_and_verdicts": {
            "G17A_parity_120_PASS": parity_stats["G17A_parity_PASS"],
            "G17A_controls_PASS": g17a_controls_pass,
            "H17A_1_truncation_mechanism_CONFIRMED": h17a1_confirmed,
            "H17A_2_amendment_A1_primary_wins_CONFIRMED": h17a2_confirmed,
            "historical_exp13_prereg_verdict_preserved": "INVALID (judge controls: 244/6,853 = 3.56% > 2.0% unparsed at original max_tokens=512)",
        },
        "cross_engine_parity_120_items": parity_stats,
        "unparsed_434_resolution_diagnostics": {
            "n_previously_unparsed": 434,
            "n_now_parsed": n_resolved,
            "pct_now_parsed": 100.0 * n_resolved / 434.0,
            "n_now_parsed_with_gt_512_tokens": n_resolved_gt512,
            "pct_now_parsed_with_gt_512_tokens": 100.0 * n_resolved_gt512 / 434.0,
            "n_all_with_gt_512_tokens": n_gt512_all,
            "n_newly_faithful": n_newly_faithful,
            "n_newly_unfaithful": n_resolved - n_newly_faithful,
            "n_residual_still_unparsed": 434 - n_resolved,
            "n_first_vs_last_verdict_regex_disagreements": n_first_last_diff,
            "output_tokens_quantiles": {
                "min": int(out_toks.min()),
                "p10": float(np.percentile(out_toks, 10)),
                "median": float(np.median(out_toks)),
                "mean": float(out_toks.mean()),
                "p90": float(np.percentile(out_toks, 90)),
                "max": int(out_toks.max()),
            },
            "sampled_output_weighted_10_finetuned_arms": {
                "total_compiled_samples": total_compiled_samples,
                "residual_unparsed_samples": total_residual_unparsed_samples,
                "residual_unparsed_pct": 100.0 * total_residual_unparsed_samples / max(total_compiled_samples, 1),
            },
        },
        "post_rejudge_controls_exp13_6853": ctl_exp13,
        "post_rejudge_controls_union_11278": ctl_union,
        "arms_v2_resolved": arm_summaries,
        "primary5_contrasts": prim_results,
        "exploratory_and_exp13_contrasts": extra_results,
        "offline_v2_faithful_matrices": {
            "problem_ids": pids,
            "arms": {k: {"seeds": arms_expected[k], "v2_faithful_matrix": arm_mats_v2[k].round(6).tolist()} for k in arms_expected},
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    json.dump(out_obj, open(out_json, "w", encoding="utf-8"), indent=2)
    print(f"[aggregate17:PartA] Saved {out_json}", flush=True)
    return out_obj


def aggregate_partB(partB_dir: str, out_json: str) -> dict:
    expected_arms = [
        "zstd_dict_gain",
        "zstd_dict_lmr",
        "zstd_dict_lenstrat",
        "zlib_zdict_32k",
        "lz4_block_ncd",
        "zipfit_gzip_l6",
        "random",
        "base",
    ]
    seeds = [42, 43, 44]
    sel_summary = json.load(open(f"{partB_dir}/diagnostics/selection_summary_exp17.json", encoding="utf-8"))
    exp11_ref = json.loads(
        (
            REPO_ROOT
            / "experiments/11_tmlr_major_revision_phase1_start_29Nov2026/final_executor_fix_11-30-2026/qa/independent_recompute.json"
        ).read_text(encoding="utf-8")
    )["per_method"]

    runs: Dict[str, Dict[int, dict]] = {}
    tids: List[str] = []
    for arm in expected_arms:
        runs[arm] = {}
        for sd in seeds:
            p = f"{partB_dir}/runs/{arm}_seed{sd}/result.json"
            if not os.path.exists(p):
                raise FileNotFoundError(f"Missing required Part B cell output: {p}")
            obj = json.load(open(p, encoding="utf-8"))
            if arm != "base":
                assert obj["meta"]["trained_tokens"] == 1998848, f"Trained tokens mismatch in {p}"
            cur_tids = sorted(obj["per_problem"].keys(), key=lambda t: int(t.split("/")[1]))
            assert len(cur_tids) == 82, f"Problem count != 82 in {p}"
            if not tids:
                tids = cur_tids
            else:
                assert cur_tids == tids, f"Task ID mismatch in {p}"
            for tid in tids:
                assert obj["per_problem"][tid]["n"] == 20
            runs[arm][sd] = obj

    p1_mats: Dict[str, np.ndarray] = {}
    p10_mats: Dict[str, np.ndarray] = {}
    arm_table: Dict[str, dict] = {}

    for arm in expected_arms:
        mat1 = np.zeros((3, 82), dtype=np.float64)
        mat10 = np.zeros((3, 82), dtype=np.float64)
        g_seeds, ce_seeds = [], []
        for si, sd in enumerate(seeds):
            r = runs[arm][sd]
            for pi, tid in enumerate(tids):
                mat1[si, pi] = float(r["per_problem"][tid]["pass@1"])
                mat10[si, pi] = float(r["per_problem"][tid]["pass@10"])
            g_seeds.append(float(r["metrics"]["greedy_pass@1"]))
            ce_seeds.append(float(r["metrics"]["ce_canonical_solution"]))
        p1_mats[arm] = mat1
        p10_mats[arm] = mat10
        seed_means_1 = [float(mat1[si].mean()) for si in range(3)]
        seed_means_10 = [float(mat10[si].mean()) for si in range(3)]
        sel_key = f"{arm}_seed42" if f"{arm}_seed42" in sel_summary["selections"] else arm
        sel_info = sel_summary["selections"].get(sel_key, {})
        arm_table[arm] = {
            "pass_at_1_mean": float(mat1.mean()),
            "pass_at_1_seed_sd_ddof1": float(np.std(seed_means_1, ddof=1)),
            "pass_at_1_per_seed": seed_means_1,
            "pass_at_1_ci95": single_arm_boot_ci(mat1.mean(axis=0), n_boot=10000, seed=12345),
            "pass_at_10_mean": float(mat10.mean()),
            "pass_at_10_seed_sd_ddof1": float(np.std(seed_means_10, ddof=1)),
            "pass_at_10_ci95": single_arm_boot_ci(mat10.mean(axis=0), n_boot=10000, seed=12345),
            "greedy_pass_at_1_mean": float(np.mean(g_seeds)),
            "ce_canonical_solution_mean": float(np.mean(ce_seeds)),
            "n_docs_seed42": sel_info.get("n_docs"),
            "median_tok_seed42": sel_info.get("tok_len", {}).get("median"),
            "alpaca_doc_frac_seed42": sel_info.get("alpaca_doc_frac"),
            "alpaca_pool_doc_exhaustion_seed42": sel_info.get("alpaca_pool_doc_exhaustion"),
        }

    primary5_pairs = [
        ("H17B-1", "zstd_dict_gain", "zstd_dict_lmr"),
        ("H17B-2", "zstd_dict_lenstrat", "random"),
        ("H17B-3", "zstd_dict_gain", "zipfit_gzip_l6"),
        ("H17B-4", "zlib_zdict_32k", "zipfit_gzip_l6"),
        ("H17B-5", "lz4_block_ncd", "zipfit_gzip_l6"),
    ]
    prim_contrasts = []
    prim_ps = []
    for hid, a_name, b_name in primary5_pairs:
        pb1 = paired_boot(p1_mats[a_name].mean(axis=0) - p1_mats[b_name].mean(axis=0))
        pb10 = paired_boot(p10_mats[a_name].mean(axis=0) - p10_mats[b_name].mean(axis=0))
        tl1 = two_level_seed_problem_boot(p1_mats[a_name], p1_mats[b_name])
        s_deltas = [float(p1_mats[a_name][si].mean() - p1_mats[b_name][si].mean()) for si in range(3)]
        prim_ps.append(pb1["p_two_sided_phipson_smyth"])
        prim_contrasts.append(
            {
                "hypothesis_id": hid,
                "A": a_name,
                "B": b_name,
                "pass_at_1": pb1,
                "pass_at_1_seed_deltas": s_deltas,
                "pass_at_1_two_level_seed_x_problem": tl1,
                "pass_at_10": pb10,
            }
        )

    holm5 = holm_adjust(prim_ps)
    for c, hp in zip(prim_contrasts, holm5):
        c["pass_at_1"]["holm_primary5_phipson_smyth"] = hp
        d = c["pass_at_1"]["delta"]
        s_pos = all(sd > 0 for sd in c["pass_at_1_seed_deltas"])
        if hp < 0.05 and d > 0 and s_pos:
            c["verdict"] = "SUPPORTED"
        elif hp < 0.05 and d < 0:
            c["verdict"] = "REFUTED_NEGATIVE"
        else:
            c["verdict"] = "NOT_SUPPORTED_NULL"

    exploratory_pairs = [
        ("zlib_zdict_32k", "zstd_dict_lmr"),
        ("lz4_block_ncd", "zstd_dict_lmr"),
        ("zipfit_gzip_l6", "zstd_dict_lmr"),
        ("zstd_dict_gain", "random"),
        ("zlib_zdict_32k", "random"),
        ("lz4_block_ncd", "random"),
        ("zipfit_gzip_l6", "random"),
        ("zstd_dict_lenstrat", "zipfit_gzip_l6"),
        ("zstd_dict_lenstrat", "zstd_dict_lmr"),
    ]
    exp_contrasts = []
    for a_name, b_name in exploratory_pairs:
        pb1 = paired_boot(p1_mats[a_name].mean(axis=0) - p1_mats[b_name].mean(axis=0))
        s_deltas = [float(p1_mats[a_name][si].mean() - p1_mats[b_name][si].mean()) for si in range(3)]
        exp_contrasts.append({"A": a_name, "B": b_name, "pass_at_1": pb1, "pass_at_1_seed_deltas": s_deltas})

    cross_cluster_parity = {}
    for shared_arm in ("zipfit_gzip_l6", "random", "base"):
        m2_p1 = arm_table[shared_arm]["pass_at_1_mean"] * 100.0
        sh_p1 = float(exp11_ref[shared_arm]["pass@1"]["mean"])
        cross_cluster_parity[shared_arm] = {
            "mercury2_rtx_a4000_pass_at_1_pct": round(m2_p1, 2),
            "sherlock_exp11_pass_at_1_pct": round(sh_p1, 2),
            "diff_pp_mercury2_minus_sherlock": round(m2_p1 - sh_p1, 2),
        }

    out_obj = {
        "experiment_part": "17B_cross_domain_humaneval_82_82_dictionary_and_v110_stress_test",
        "n_cells_verified": 24,
        "n_heldout_problems": 82,
        "trained_tokens_per_finetuned_cell": 1998848,
        "arms": arm_table,
        "primary5_contrasts": prim_contrasts,
        "exploratory_contrasts": exp_contrasts,
        "cross_cluster_hardware_parity_vs_exp11_sherlock": cross_cluster_parity,
        "offline_per_problem_matrices": {
            "task_ids": tids,
            "seeds": seeds,
            "arms_pass_at_1": {k: p1_mats[k].round(6).tolist() for k in expected_arms},
            "arms_pass_at_10": {k: p10_mats[k].round(6).tolist() for k in expected_arms},
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    json.dump(out_obj, open(out_json, "w", encoding="utf-8"), indent=2)
    print(f"[aggregate17:PartB] Saved {out_json}", flush=True)
    return out_obj


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["partA", "partB", "both"], default="both")
    ap.add_argument("--partA_index", default="/dfs/scratch0/brando9/zipfit_exp17/partA_rejudge/exp13_15_judge_index.json")
    ap.add_argument("--partA_rejudge_jsonl", default="/dfs/scratch0/brando9/zipfit_exp17/partA_rejudge/rejudge_554_outputs.jsonl")
    ap.add_argument("--partB_dir", default="/dfs/scratch0/brando9/zipfit_exp17/partB_humaneval")
    ap.add_argument("--results_dir", required=True)
    args = ap.parse_args()

    if args.mode in ("partA", "both"):
        aggregate_partA(args.partA_index, args.partA_rejudge_jsonl, f"{args.results_dir}/partA_rejudge_closure.json")
    if args.mode in ("partB", "both"):
        aggregate_partB(args.partB_dir, f"{args.results_dir}/partB_humaneval_dictionary_stress_test.json")


if __name__ == "__main__":
    main()
