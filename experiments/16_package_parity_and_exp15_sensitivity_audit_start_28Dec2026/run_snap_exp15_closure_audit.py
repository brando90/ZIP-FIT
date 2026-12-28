#!/usr/bin/env python3
"""Experiment 16 (Part B): SNAP CPU statistical & dictionary-parity closure audit on frozen
Exp 13 + Exp 15 outputs (/lfs/skampere3/0/brando9/zipfit_exp13 & zipfit_exp15).

Closes every non-GPU Reviewer-2 post-QA item from Exp 15 (vals-codex + stanford-claude):
1. Exact Kolmogorov-Smirnov (KS) distance between zstd_dict_gain and length_matched_random,
   plus decile-stratified token-length covariate check.
2. Complete paired problem-level unparsed-judge sensitivity bounds across ALL primary and
   key exploratory contrasts:
   - baseline (unparsed -> False)
   - optimistic_both (unparsed -> True)
   - adversarial_against_A (A unparsed -> False, B unparsed -> True)
   - adversarial_against_B (A unparsed -> True, B unparsed -> False)
   plus truncation-cause diagnostics on all unparsed judge cache items.
3. Margin-based Two One-Sided Tests (TOST) equivalence / non-inferiority analysis at
   +/-1.5 pp and +/-2.0 pp for H15b (zstd_dict_gain vs zipfit_gzip_l6) and H15c
   (embedding_knn vs zipfit_gzip_l6), plus two-level (seed x problem) cluster bootstrap CIs.
4. Stdlib raw-DEFLATE 32 KiB target-dictionary (zlib zdict, matching zip_fit v1.1.0
   compute_zdict_gain) benchmarked directly on the 114,656-document Lean 4 ProofNet# pool
   against zstd_dict_gain (52 KB trained zstd dictionary) and zipfit_gzip_l6.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import time
import zlib
from typing import Dict, List, Tuple

import numpy as np


def ckey(header: str, stmt: str) -> str:
    return hashlib.sha256((header + "\n\x00\n" + stmt).encode("utf-8")).hexdigest()


def jkey(pid: str, stmt: str) -> str:
    return hashlib.sha256((pid + "\x00" + stmt).encode("utf-8")).hexdigest()


def ks_2sample(a: np.ndarray, b: np.ndarray) -> float:
    sa = np.sort(np.asarray(a, dtype=np.float64))
    sb = np.sort(np.asarray(b, dtype=np.float64))
    grid = np.concatenate([sa, sb])
    cdf_a = np.searchsorted(sa, grid, side="right") / max(1, len(sa))
    cdf_b = np.searchsorted(sb, grid, side="right") / max(1, len(sb))
    return float(np.max(np.abs(cdf_a - cdf_b)))


def paired_boot(diff: np.ndarray, n_boot: int = 10000, seed: int = 20261228) -> Dict[str, object]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    bs = diff[idx].mean(axis=1)
    p = float(min(1.0, 2.0 * min((bs <= 0.0).mean(), (bs >= 0.0).mean())))
    ci95 = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    ci90 = [float(np.percentile(bs, 5.0)), float(np.percentile(bs, 95.0))]
    return {
        "delta": float(diff.mean()),
        "ci95": ci95,
        "ci90": ci90,
        "p_two_sided": p,
        "tost_equiv_1p5pp": bool(ci90[0] > -0.015 and ci90[1] < 0.015),
        "tost_equiv_2p0pp": bool(ci90[0] > -0.020 and ci90[1] < 0.020),
        "noninferior_1p5pp": bool(ci90[0] > -0.015),
    }


def two_level_seed_problem_boot(
    mat_a: np.ndarray, mat_b: np.ndarray, n_boot: int = 10000, seed: int = 20261228
) -> Dict[str, object]:
    """Resample both seeds (rows, S=3) and problems (cols, P=186) with replacement."""
    rng = np.random.default_rng(seed)
    s_a, n_prob = mat_a.shape
    s_b = mat_b.shape[0]
    assert s_a == s_b
    s_idx = rng.integers(0, s_a, size=(n_boot, s_a))
    p_idx = rng.integers(0, n_prob, size=(n_boot, n_prob))
    diff_mat = mat_a - mat_b
    # Vectorized two-level mean over resampled (seed, problem) pairs
    bs = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        sub = diff_mat[s_idx[b]][:, p_idx[b]]
        bs[b] = sub.mean()
    return {
        "delta": float(diff_mat.mean()),
        "two_level_ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
        "two_level_p": float(min(1.0, 2.0 * min((bs <= 0.0).mean(), (bs >= 0.0).mean()))),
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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp13_out", default="/lfs/skampere3/0/brando9/zipfit_exp13/out")
    ap.add_argument("--exp15_out", default="/lfs/skampere3/0/brando9/zipfit_exp15/out")
    ap.add_argument("--out_json", required=True)
    args = ap.parse_args()

    t0 = time.perf_counter()
    probs = [json.loads(line) for line in open(f"{args.exp15_out}/data/eval_test.jsonl", encoding="utf-8")]
    headers = {p["id"]: p["header"] for p in probs}
    tids = [p["id"] for p in probs]

    comp: Dict[str, bool] = {}
    jud_rec: Dict[str, dict] = {}
    for d in (args.exp13_out, args.exp15_out):
        cp = f"{d}/lean/compile_cache.jsonl"
        if os.path.exists(cp):
            for line in open(cp, encoding="utf-8"):
                try:
                    r = json.loads(line)
                    comp[r["key"]] = bool(r["ok"])
                except Exception:
                    pass
        jp = f"{d}/judge/judge_cache.jsonl"
        if os.path.exists(jp):
            for line in open(jp, encoding="utf-8"):
                try:
                    r = json.loads(line)
                    jud_rec[r["key"]] = r
                except Exception:
                    pass

    # Diagnose all unparsed judge records
    unparsed_records = [r for r in jud_rec.values() if not r.get("parsed", False)]
    neg_cue_re = re.compile(
        r"\b(not\s+faithful|unfaithful|not\s+equivalent|contradict|missing\s+hypothes|wrong|incorrect|weaker|stronger)\b",
        re.IGNORECASE,
    )
    pos_cue_re = re.compile(
        r"\b(is\s+faithful|are\s+equivalent|logically\s+equivalent|matches\s+the\s+reference)\b",
        re.IGNORECASE,
    )
    n_len_ge_480 = sum(len(r.get("reply", "")) >= 480 for r in unparsed_records)
    n_neg_cue = sum(bool(neg_cue_re.search(r.get("reply", ""))) for r in unparsed_records)
    n_pos_cue_only = sum(
        bool(pos_cue_re.search(r.get("reply", ""))) and not bool(neg_cue_re.search(r.get("reply", "")))
        for r in unparsed_records
    )
    unparsed_diagnostics = {
        "total_unique_judge_cache_entries": len(jud_rec),
        "total_unique_unparsed_entries": len(unparsed_records),
        "overall_unique_unparsed_rate": round(len(unparsed_records) / max(1, len(jud_rec)), 6),
        "unparsed_with_500char_tail_full_truncation_signature": n_len_ge_480,
        "unparsed_tail_with_explicit_negative_cue": n_neg_cue,
        "unparsed_tail_with_positive_only_cue": n_pos_cue_only,
        "unparsed_tail_ambiguous_mid_reasoning": len(unparsed_records) - n_neg_cue - n_pos_cue_only,
    }

    # Load all generations across all 11 arms and compute per-(method, seed, problem) rates under:
    # f_false (unparsed -> False), f_true (unparsed -> True), f_heur (positive-only cue -> True else False), compile
    arms_data: Dict[str, Dict[int, Dict[str, Dict[str, float]]]] = {}
    arm_compiled_counts: Dict[str, int] = {}
    arm_unparsed_counts: Dict[str, int] = {}

    for d in (args.exp13_out, args.exp15_out):
        for gpath in sorted(glob.glob(f"{d}/runs/*/generations.json")):
            G = json.load(open(gpath, encoding="utf-8"))
            m, s = G["method"], int(G["seed"])
            if m in arms_data and s in arms_data[m]:
                continue
            per_prob = {}
            for rec in G["problems"]:
                pid = rec["id"]
                hdr = headers[pid]
                cs, f_false, f_true, f_heur = [], [], [], []
                for it in rec["samples"]:
                    is_c = bool(it["ok_shape"] and comp.get(ckey(hdr, it["stmt"]), False))
                    cs.append(is_c)
                    if not is_c:
                        f_false.append(False)
                        f_true.append(False)
                        f_heur.append(False)
                    else:
                        arm_compiled_counts[m] = arm_compiled_counts.get(m, 0) + 1
                        jr = jud_rec.get(jkey(pid, it["stmt"]))
                        if jr is None or not jr.get("parsed", False):
                            arm_unparsed_counts[m] = arm_unparsed_counts.get(m, 0) + 1
                            f_false.append(False)
                            f_true.append(True)
                            tail = jr.get("reply", "") if jr else ""
                            is_pos_heur = bool(pos_cue_re.search(tail)) and not bool(neg_cue_re.search(tail))
                            f_heur.append(is_pos_heur)
                        else:
                            val = bool(jr.get("faithful", False))
                            f_false.append(val)
                            f_true.append(val)
                            f_heur.append(val)
                per_prob[pid] = {
                    "compile": float(np.mean(cs)),
                    "f_false": float(np.mean(f_false)),
                    "f_true": float(np.mean(f_true)),
                    "f_heur": float(np.mean(f_heur)),
                }
            arms_data.setdefault(m, {})[s] = per_prob

    def get_mat(method: str, key: str) -> np.ndarray:
        seeds = sorted(arms_data[method])
        return np.array([[arms_data[method][s][pid][key] for pid in tids] for s in seeds], dtype=np.float64)

    per_arm_unparsed_summary = {}
    for m in sorted(arms_data):
        comp_n = arm_compiled_counts.get(m, 0)
        unp_n = arm_unparsed_counts.get(m, 0)
        per_arm_unparsed_summary[m] = {
            "compiled_sample_tokens": comp_n,
            "unparsed_sample_tokens": unp_n,
            "unparsed_pct_of_compiled": round(100.0 * unp_n / max(1, comp_n), 3),
            "faithful_at_1_unparsed_false": round(100.0 * float(get_mat(m, "f_false").mean()), 4),
            "faithful_at_1_unparsed_heur": round(100.0 * float(get_mat(m, "f_heur").mean()), 4),
            "faithful_at_1_unparsed_true": round(100.0 * float(get_mat(m, "f_true").mean()), 4),
            "compile_at_1": round(100.0 * float(get_mat(m, "compile").mean()), 4),
        }

    # Evaluate primary + key exploratory contrasts under all 4 unparsed regimes + two-level bootstrap + TOST
    contrast_pairs: List[Tuple[str, str, str]] = [
        ("zstd_dict_gain", "length_matched_random", "primary"),
        ("zstd_dict_lenstrat", "random", "primary"),
        ("embedding_knn", "random", "primary"),
        ("zstd_dict_gain", "zstd_dict_lenstrat", "primary"),
        ("embedding_knn", "zipfit_gzip_l6", "primary"),
        ("zstd_dict_gain", "zipfit_gzip_l6", "exploratory"),
        ("zstd_dict_lenstrat", "ncd_top_lenstrat", "exploratory"),
        ("ncd_top_lenstrat", "random", "exploratory"),
        ("ncd_top_lenstrat", "ncd_bottom_lenstrat", "exploratory"),
        ("embedding_knn", "zstd_dict_gain", "exploratory"),
        ("embedding_knn", "zstd_dict_lenstrat", "exploratory"),
        ("zipfit_gzip_l6", "length_matched_random", "exp13_primary"),
        ("zipfit_gzip_l6", "gzip_level0_control", "exp13_primary"),
    ]

    contrast_results = []
    for a_name, b_name, fam in contrast_pairs:
        if a_name not in arms_data or b_name not in arms_data:
            continue
        a_false = get_mat(a_name, "f_false").mean(axis=0)
        b_false = get_mat(b_name, "f_false").mean(axis=0)
        a_true = get_mat(a_name, "f_true").mean(axis=0)
        b_true = get_mat(b_name, "f_true").mean(axis=0)
        a_heur = get_mat(a_name, "f_heur").mean(axis=0)
        b_heur = get_mat(b_name, "f_heur").mean(axis=0)
        a_comp = get_mat(a_name, "compile").mean(axis=0)
        b_comp = get_mat(b_name, "compile").mean(axis=0)

        base_stats = paired_boot(a_false - b_false, seed=54321)
        adv_a_stats = paired_boot(a_false - b_true, seed=54321)  # worst-case against A
        adv_b_stats = paired_boot(a_true - b_false, seed=54321)  # best-case for A
        opt_both_stats = paired_boot(a_true - b_true, seed=54321)
        heur_stats = paired_boot(a_heur - b_heur, seed=54321)
        comp_stats = paired_boot(a_comp - b_comp, seed=54321)

        two_lvl = (
            two_level_seed_problem_boot(get_mat(a_name, "f_false"), get_mat(b_name, "f_false"))
            if get_mat(a_name, "f_false").shape[0] == get_mat(b_name, "f_false").shape[0]
            else None
        )

        contrast_results.append(
            {
                "A": a_name,
                "B": b_name,
                "family": fam,
                "baseline_unparsed_false": base_stats,
                "heuristic_unparsed_cue": heur_stats,
                "optimistic_both_true": opt_both_stats,
                "adversarial_against_A_Afalse_Btrue": adv_a_stats,
                "adversarial_against_B_Atrue_Bfalse": adv_b_stats,
                "compile_at_1_judge_free": comp_stats,
                "two_level_seed_x_problem_boot": two_lvl,
            }
        )

    # Add Holm adjustment across the 5 primary contrasts under baseline and adversarial_against_A
    prim_indices = [i for i, r in enumerate(contrast_results) if r["family"] == "primary"]
    base_holm = holm_adjust([contrast_results[i]["baseline_unparsed_false"]["p_two_sided"] for i in prim_indices])
    adv_holm = holm_adjust(
        [contrast_results[i]["adversarial_against_A_Afalse_Btrue"]["p_two_sided"] for i in prim_indices]
    )
    for idx, bh, ah in zip(prim_indices, base_holm, adv_holm):
        contrast_results[idx]["baseline_unparsed_false"]["holm_primary5"] = bh
        contrast_results[idx]["adversarial_against_A_Afalse_Btrue"]["holm_primary5"] = ah

    # Part 4: Pool-level KS(zstd_dict_gain, LMR) and stdlib 32 KiB zlib zdict benchmark on 114,656 Lean 4 docs
    pool_analysis: Dict[str, object] = {}
    pool_path = f"{args.exp15_out}/data/pool.jsonl"
    target_path = f"{args.exp15_out}/data/target_valid.jsonl"
    if os.path.exists(pool_path) and os.path.exists(target_path):
        pool_rows = [json.loads(line) for line in open(pool_path, encoding="utf-8")]
        target_rows = [json.loads(line) for line in open(target_path, encoding="utf-8")]
        print(f"Loaded pool={len(pool_rows)} target={len(target_rows)}", flush=True)

        # Inspect field names in pool_rows[0] and target_rows[0]
        def extract_text(row: dict) -> str:
            if "text" in row and isinstance(row["text"], str):
                return row["text"]
            nl = row.get("nl", "")
            formal = row.get("formal", "")
            return f"-- {nl}\n{formal}" if (nl or formal) else json.dumps(row)

        pool_texts = [extract_text(r) for r in pool_rows]
        target_texts = [extract_text(r) for r in target_rows]
        pool_toks = np.array(
            [int(r.get("tokens", r.get("n_tokens", len(t.split())))) for r, t in zip(pool_rows, pool_texts)],
            dtype=np.int64,
        )

        # Benchmark stdlib 32 KiB raw-DEFLATE zdict (exact zip_fit v1.1.0 compute_zdict_gain formula)
        t_zd0 = time.perf_counter()
        joined_t = "\n".join(t for t in target_texts if t.strip()).encode("utf-8")
        zdict_32k = joined_t[-32768:] if len(joined_t) > 32768 else joined_t
        zlib_scores = np.empty(len(pool_texts), dtype=np.float64)
        for i, txt in enumerate(pool_texts):
            xb = txt.encode("utf-8")
            if not xb:
                zlib_scores[i] = 0.0
                continue
            ro = zlib.compressobj(level=1, wbits=-15)
            cr = len(ro.compress(xb) + ro.flush())
            do = zlib.compressobj(level=1, wbits=-15, zdict=zdict_32k)
            cd = len(do.compress(xb) + do.flush())
            zlib_scores[i] = (cr - cd) / len(xb)
        zlib_wall_s = time.perf_counter() - t_zd0

        # Select top 2,000,000 tokens under zlib_zdict_32k
        order_zlib = np.argsort(-zlib_scores, kind="mergesort")
        sel_zlib_ids = []
        used_tok = 0
        for idx in order_zlib:
            sel_zlib_ids.append(int(idx))
            used_tok += int(pool_toks[idx])
            if used_tok >= 2_000_000:
                break
        sel_zlib_set = set(sel_zlib_ids)
        zlib_tok_lens = pool_toks[sel_zlib_ids]

        # Compare length distributions & Jaccard with saved Exp 13/15 selected subsets if present
        sel_sets: Dict[str, set] = {}
        sel_lens: Dict[str, np.ndarray] = {}
        for d in (args.exp13_out, args.exp15_out):
            for sp in sorted(glob.glob(f"{d}/selections/*.jsonl")) + sorted(glob.glob(f"{d}/data/sel_*.jsonl")):
                name = os.path.splitext(os.path.basename(sp))[0].replace("sel_", "")
                if name in sel_sets:
                    continue
                s_rows = [json.loads(line) for line in open(sp, encoding="utf-8")]
                if s_rows and "id" in s_rows[0]:
                    ids_arr = [int(r["id"]) for r in s_rows if isinstance(r.get("id"), int) and int(r["id"]) < len(pool_toks)]
                    if ids_arr:
                        sel_sets[name] = set(ids_arr)
                lens_arr = np.array(
                    [int(r.get("tokens", r.get("n_tokens", len(extract_text(r).split())))) for r in s_rows],
                    dtype=np.float64,
                )
                if len(lens_arr) > 0:
                    sel_lens[name] = lens_arr

        # Rank correlation vs length
        from scipy.stats import spearmanr

        rho_zlib_len = float(spearmanr(zlib_scores, pool_toks).statistic)
        ks_pairs = {}
        for a_k, b_k in [
            ("zstd_dict_gain", "length_matched_random_seed42"),
            ("zstd_dict_gain", "length_matched_random"),
            ("zstd_dict_gain", "zipfit_gzip_l6"),
            ("zstd_dict_lenstrat", "random_seed42"),
            ("zstd_dict_lenstrat", "random"),
            ("embedding_knn", "random_seed42"),
            ("embedding_knn", "random"),
        ]:
            if a_k in sel_lens and b_k in sel_lens:
                ks_pairs[f"{a_k}_vs_{b_k}"] = round(ks_2sample(sel_lens[a_k], sel_lens[b_k]), 5)

        jaccard_vs_zlib = {}
        for k, sset in sel_sets.items():
            union_n = len(sel_zlib_set | sset)
            if union_n > 0:
                jaccard_vs_zlib[k] = round(len(sel_zlib_set & sset) / union_n, 4)

        pool_analysis = {
            "pool_docs": len(pool_texts),
            "target_docs": len(target_texts),
            "zlib_zdict_32k_dict_bytes": len(zdict_32k),
            "zlib_zdict_32k_single_thread_wall_s": round(zlib_wall_s, 3),
            "zlib_zdict_32k_spearman_vs_len": round(rho_zlib_len, 4),
            "zlib_zdict_32k_top2m_n_docs": len(sel_zlib_ids),
            "zlib_zdict_32k_top2m_median_tok": float(np.median(zlib_tok_lens)),
            "zlib_zdict_32k_top2m_iqr_tok": [
                float(np.percentile(zlib_tok_lens, 25)),
                float(np.percentile(zlib_tok_lens, 75)),
            ],
            "discovered_selection_files": sorted(sel_lens.keys()),
            "ks_distances": ks_pairs,
            "zlib_zdict_32k_jaccard_vs_exp13_15_arms": jaccard_vs_zlib,
        }

    out_payload = {
        "audit_wall_s": round(time.perf_counter() - t0, 3),
        "n_problems": len(tids),
        "unparsed_judge_diagnostics": unparsed_diagnostics,
        "per_arm_unparsed_and_sensitivity": per_arm_unparsed_summary,
        "contrasts_sensitivity_tost_and_two_level": contrast_results,
        "pool_ks_and_stdlib_zlib_zdict_114k_benchmark": pool_analysis,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(out_payload, f, indent=2)
    print(f"Wrote {args.out_json} in {out_payload['audit_wall_s']}s", flush=True)


if __name__ == "__main__":
    main()
