#!/usr/bin/env python3
"""Experiment 16 (Part B, v2 post-QA hardened): Strict SNAP CPU statistical, provenance, and
dictionary-parity closure audit on frozen Exp 13 + Exp 15 outputs.

Fixes every Reviewer-2 / Codex QA audit item (M1, M2, M3, M4, M5, M6, M7, M8, M14, m4, m7):
1. Strict manifest assertions (zero silent swallows: exact 11 arms, exact paired seeds [42,43,44]
   and base [42], exact 186 problem IDs, 16 samples + greedy per problem, 100% compile_cache &
   judge_cache coverage, duplicate-cell identity check, exact 5-contrast primary Holm family).
2. Exact deduplicated 7B candidate counts across Exp 13 + Exp 15 (distinguishing sampled T=0.8
   continuations, greedy continuations, ok_shape candidates, compiled candidates, and controls)
   plus sanitized per-problem (11 arms x seeds x 186 problems) numeric outcome matrices and
   per-arm bootstrap 95% CIs for 100% offline Git reproducibility.
3. Both unparsed-judge denominator populations reported explicitly:
   (a) deduplicated unique judge-cache items (Exp 13: 244/6,853 = 3.56%; Exp 15: 226/5,847 = 3.87%;
       union: 434/11,278 = 3.85%), and
   (b) sampled-output-weighted compiled continuations (Exp 13 7 arms: 263/8,040 = 3.27%; Exp 15
       4 new arms: 239/6,512 = 3.67%; all 11 arms: 502/14,552 = 3.45%),
   with non-causal reply-suffix length diagnostics (noting judge.py saves txt[-500:] with
   enable_thinking=False requested and omits token count / finish_reason).
4. Finite-resample Phipson & Smyth (2010) p-values ((tail_hits + 1) / (n_boot + 1)) at
   n_boot = 50,000 across:
   - baseline (unparsed -> False),
   - shared-key-consistent worst-case adversarial against A (jkey-consistent val in {0,1}
     minimizing mean(A - B)),
   - per-arm outer adversarial against A (A unparsed -> False, B unparsed -> True),
   - shared-key-consistent & outer adversarial against B (demonstrating TOST sensitivity),
   - optimistic both True, and
   - two-level (seed x problem) cluster bootstrap under both baseline and shared-key-consistent
     adversarial imputation, with Holm-5 adjustment.
5. Apples-to-apples stdlib 32 KiB raw-DEFLATE zdict benchmark on all 114,656 Lean 4 ProofNet#
   pool documents using the exact frozen ntok.npy token counts, exact statement_doc(nl,
   strip_header(formal)) target formatting, exact fill_budget(..., 2_000_000) selector, and
   exact selections/*.json ID arrays for KS and Jaccard verification.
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
from typing import Dict, List, Set, Tuple

import numpy as np
from scipy.stats import spearmanr

PROMPT_NL = "Natural language statement:\n"
PROMPT_FL = "Lean 4 formal statement:\n"

EXPECTED_ARM_SEEDS: Dict[str, List[int]] = {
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
EXP13_ARMS = {
    "zipfit_gzip_l6",
    "gzip_level0_control",
    "length_matched_random",
    "ncd_top_lenstrat",
    "random",
    "ncd_bottom_lenstrat",
    "base",
}
EXP15_NEW_ARMS = {
    "zstd_dict_gain",
    "zstd_dict_lenstrat",
    "embedding_knn",
    "ncd_ols_resid",
}


def strip_header(formal: str) -> str:
    lines = [
        line
        for line in formal.splitlines()
        if not re.match(
            r"\s*(import|open|set_option|namespace|end\s|section|universe|variable)\b",
            line,
        )
    ]
    s = "\n".join(lines).strip()
    s = re.sub(r":=\s*(by\s+)?sorry\s*$", ":=", s, flags=re.S)
    if not s.endswith(":="):
        s = s + " :="
    return s


def statement_doc(nl: str, formal_stmt: str) -> str:
    return f"{PROMPT_NL}{nl.strip()}\n{PROMPT_FL}{formal_stmt.strip()} by sorry\n"


def fill_budget(order: np.ndarray, ntok: np.ndarray, budget: int) -> Tuple[List[int], int]:
    sel: List[int] = []
    tot = 0
    for i in order:
        if tot >= budget:
            break
        idx = int(i)
        sel.append(idx)
        tot += int(ntok[idx])
    return sel, tot


def ckey(header: str, stmt: str) -> str:
    return hashlib.sha256((header + "\n\x00\n" + stmt).encode("utf-8")).hexdigest()


def jkey(pid: str, stmt: str) -> str:
    return hashlib.sha256((pid + "\x00" + stmt).encode("utf-8")).hexdigest()


def ks_2sample(a: np.ndarray, b: np.ndarray) -> float:
    sa = np.sort(np.asarray(a, dtype=np.float64))
    sb = np.sort(np.asarray(b, dtype=np.float64))
    if len(sa) == 0 or len(sb) == 0:
        raise ValueError("Empty array passed to ks_2sample")
    grid = np.concatenate([sa, sb])
    cdf_a = np.searchsorted(sa, grid, side="right") / len(sa)
    cdf_b = np.searchsorted(sb, grid, side="right") / len(sb)
    return float(np.max(np.abs(cdf_a - cdf_b)))


def phipson_smyth_two_sided_p(bs: np.ndarray) -> Tuple[float, float, int]:
    n_boot = len(bs)
    tail_hits = int(min(np.sum(bs <= 0.0), np.sum(bs >= 0.0)))
    p_raw = float(min(1.0, 2.0 * tail_hits / n_boot))
    p_ps = float(min(1.0, 2.0 * (tail_hits + 1) / (n_boot + 1)))
    return p_ps, p_raw, tail_hits


def paired_boot(diff: np.ndarray, n_boot: int = 50000, seed: int = 54321) -> Dict[str, object]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    bs = diff[idx].mean(axis=1)
    p_ps, p_raw, tail_hits = phipson_smyth_two_sided_p(bs)
    ci95 = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    ci90 = [float(np.percentile(bs, 5.0)), float(np.percentile(bs, 95.0))]
    return {
        "n_boot": n_boot,
        "delta": float(diff.mean()),
        "ci95": ci95,
        "ci90": ci90,
        "zero_tail_hits": tail_hits,
        "p_two_sided_phipson_smyth": p_ps,
        "p_two_sided_empirical": p_raw,
        "tost_equiv_1p5pp": bool(ci90[0] > -0.015 and ci90[1] < 0.015),
        "tost_equiv_2p0pp": bool(ci90[0] > -0.020 and ci90[1] < 0.020),
        "noninferior_1p5pp": bool(ci90[0] > -0.015),
    }


def single_arm_boot_ci(vec: np.ndarray, n_boot: int = 10000, seed: int = 12345) -> List[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vec), size=(n_boot, len(vec)))
    bs = vec[idx].mean(axis=1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def two_level_seed_problem_boot(
    mat_a: np.ndarray, mat_b: np.ndarray, n_boot: int = 50000, seed: int = 20261228
) -> Dict[str, object]:
    if mat_a.shape != mat_b.shape:
        raise ValueError(f"Shape mismatch in two_level_seed_problem_boot: {mat_a.shape} vs {mat_b.shape}")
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
        "n_boot": n_boot,
        "delta": float(diff_mat.mean()),
        "two_level_ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
        "zero_tail_hits": tail_hits,
        "two_level_p_phipson_smyth": p_ps,
        "two_level_p_empirical": p_raw,
    }


def holm_adjust(pvals: List[float]) -> List[float]:
    m = len(pvals)
    if m == 0:
        raise ValueError("Empty p-value family passed to holm_adjust")
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        running_max = max(running_max, min(1.0, (m - rank) * pvals[idx]))
        adj[idx] = running_max
    return adj


def load_strict_jsonl_cache(path: str, key_field: str = "key") -> Tuple[Dict[str, dict], int]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required cache file missing: {path}")
    out: Dict[str, dict] = {}
    n_lines = 0
    with open(path, encoding="utf-8") as f:
        for line_num, line in enumerate(f, start=1):
            if not line.strip():
                continue
            n_lines += 1
            rec = json.loads(line)
            if not isinstance(rec, dict) or key_field not in rec:
                raise ValueError(f"Malformed cache record at {path}:{line_num}")
            out[rec[key_field]] = rec
    return out, n_lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp13_out", default="/lfs/skampere3/0/brando9/zipfit_exp13/out")
    ap.add_argument("--exp15_out", default="/lfs/skampere3/0/brando9/zipfit_exp15/out")
    ap.add_argument("--out_json", required=True)
    ap.add_argument("--out_matrices_json", required=True)
    args = ap.parse_args()

    t0 = time.perf_counter()
    probs = [json.loads(line) for line in open(f"{args.exp15_out}/data/eval_test.jsonl", encoding="utf-8")]
    if len(probs) != 186:
        raise AssertionError(f"Expected 186 ProofNet#-test problems, got {len(probs)}")
    headers = {p["id"]: p["header"] for p in probs}
    tids = [p["id"] for p in probs]
    tid_to_idx = {pid: idx for idx, pid in enumerate(tids)}

    comp13, comp13_lines = load_strict_jsonl_cache(f"{args.exp13_out}/lean/compile_cache.jsonl")
    comp15, comp15_lines = load_strict_jsonl_cache(f"{args.exp15_out}/lean/compile_cache.jsonl")
    jud13, jud13_lines = load_strict_jsonl_cache(f"{args.exp13_out}/judge/judge_cache.jsonl")
    jud15, jud15_lines = load_strict_jsonl_cache(f"{args.exp15_out}/judge/judge_cache.jsonl")

    comp: Dict[str, bool] = {}
    for k, r in {**comp13, **comp15}.items():
        if k in comp13 and k in comp15 and bool(comp13[k]["ok"]) != bool(comp15[k]["ok"]):
            raise AssertionError(f"Conflicting compile_cache verdict for key {k}")
        comp[k] = bool(r["ok"])

    jud_rec: Dict[str, dict] = {}
    for k, r in {**jud13, **jud15}.items():
        if k in jud13 and k in jud15:
            if bool(jud13[k].get("parsed", False)) != bool(jud15[k].get("parsed", False)) or bool(
                jud13[k].get("faithful", False)
            ) != bool(jud15[k].get("faithful", False)):
                raise AssertionError(f"Conflicting judge_cache verdict for key {k}")
        jud_rec[k] = r

    # Unparsed judge diagnostics across Exp 13 cache, Exp 15 cache, and union
    unp13 = [r for r in jud13.values() if not r.get("parsed", False)]
    unp15 = [r for r in jud15.values() if not r.get("parsed", False)]
    unparsed_records = [r for r in jud_rec.values() if not r.get("parsed", False)]
    neg_cue_re = re.compile(
        r"\b(not\s+faithful|unfaithful|not\s+equivalent|contradict|missing\s+hypothes|wrong|incorrect|weaker|stronger)\b",
        re.IGNORECASE,
    )
    pos_cue_re = re.compile(
        r"\b(is\s+faithful|are\s+equivalent|logically\s+equivalent|matches\s+the\s+reference)\b",
        re.IGNORECASE,
    )
    unp_lens = [len(r.get("reply", "")) for r in unparsed_records]
    n_len_ge_480 = sum(L >= 480 for L in unp_lens)
    n_len_eq_500 = sum(L == 500 for L in unp_lens)
    n_neg_cue = sum(bool(neg_cue_re.search(r.get("reply", ""))) for r in unparsed_records)
    n_pos_cue_only = sum(
        bool(pos_cue_re.search(r.get("reply", ""))) and not bool(neg_cue_re.search(r.get("reply", "")))
        for r in unparsed_records
    )

    # Strict loading of all 31 generation cells with duplicate-identity check & zero missing cache tolerance
    raw_cells: Dict[Tuple[str, int], dict] = {}
    for d in (args.exp13_out, args.exp15_out):
        for gpath in sorted(glob.glob(f"{d}/runs/*/generations.json")):
            G = json.load(open(gpath, encoding="utf-8"))
            key = (G["method"], int(G["seed"]))
            if key in raw_cells:
                if raw_cells[key] != G:
                    raise AssertionError(f"Duplicate cell {key} differs between Exp 13 and Exp 15!")
                continue
            raw_cells[key] = G

    found_arm_seeds: Dict[str, List[int]] = {}
    for m, s in sorted(raw_cells):
        found_arm_seeds.setdefault(m, []).append(s)
    if found_arm_seeds != EXPECTED_ARM_SEEDS:
        raise AssertionError(f"Arm/seed manifest mismatch:\nFound: {found_arm_seeds}\nExpected: {EXPECTED_ARM_SEEDS}")

    # Track exact deduplicated 7B candidate counts & per-(arm, seed, problem) arrays + unparsed jkey weights
    all_sampled_ckeys: Set[str] = set()
    all_sampled_plus_greedy_ckeys: Set[str] = set()
    all_ok_shape_ckeys: Set[str] = set()
    all_compiled_ckeys: Set[str] = set()
    exp13_ok_shape_ckeys: Set[str] = set()
    exp15_new_ok_shape_ckeys: Set[str] = set()

    arms_data: Dict[str, Dict[int, Dict[str, Dict[str, object]]]] = {}
    arm_compiled_counts: Dict[str, int] = {}
    arm_unparsed_counts: Dict[str, int] = {}
    # For shared-key-consistent adversarial bounds: weight[method][seed_idx][prob_idx][unparsed_jkey] += 1/16
    arm_unparsed_jkey_occ: Dict[str, Dict[int, Dict[int, List[str]]]] = {}

    for (m, s), G in sorted(raw_cells.items()):
        prob_list = G["problems"]
        if [rec["id"] for rec in prob_list] != tids:
            raise AssertionError(f"Problem ID list mismatch in {m} seed {s}")
        per_prob: Dict[str, Dict[str, object]] = {}
        seed_unp_occ: Dict[int, List[str]] = {}
        for p_idx, rec in enumerate(prob_list):
            pid = rec["id"]
            hdr = headers[pid]
            samples = rec["samples"]
            if len(samples) != 16:
                raise AssertionError(f"Expected 16 samples in {m} seed {s} {pid}, got {len(samples)}")
            if "greedy" not in rec:
                raise AssertionError(f"Missing greedy output in {m} seed {s} {pid}")

            # Record greedy candidate keys too
            g_it = rec["greedy"]
            g_ck = ckey(hdr, g_it["stmt"])
            all_sampled_plus_greedy_ckeys.add(g_ck)
            if g_it["ok_shape"]:
                if g_ck not in comp:
                    raise AssertionError(f"Missing compile_cache entry for greedy {m} seed {s} {pid}")
                all_ok_shape_ckeys.add(g_ck)
                if m in EXP13_ARMS:
                    exp13_ok_shape_ckeys.add(g_ck)
                if m in EXP15_NEW_ARMS:
                    exp15_new_ok_shape_ckeys.add(g_ck)
                if comp[g_ck]:
                    all_compiled_ckeys.add(g_ck)
                    g_jk = jkey(pid, g_it["stmt"])
                    if g_jk not in jud_rec:
                        raise AssertionError(f"Missing judge_cache entry for greedy {m} seed {s} {pid}")

            cs, f_false, f_true, f_heur = [], [], [], []
            unp_jkeys_here: List[str] = []
            for it in samples:
                ck = ckey(hdr, it["stmt"])
                all_sampled_ckeys.add(ck)
                all_sampled_plus_greedy_ckeys.add(ck)
                if it["ok_shape"]:
                    if ck not in comp:
                        raise AssertionError(f"Missing compile_cache entry for {m} seed {s} {pid}")
                    all_ok_shape_ckeys.add(ck)
                    if m in EXP13_ARMS:
                        exp13_ok_shape_ckeys.add(ck)
                    if m in EXP15_NEW_ARMS:
                        exp15_new_ok_shape_ckeys.add(ck)
                is_c = bool(it["ok_shape"] and comp[ck])
                cs.append(is_c)
                if not is_c:
                    f_false.append(False)
                    f_true.append(False)
                    f_heur.append(False)
                else:
                    all_compiled_ckeys.add(ck)
                    arm_compiled_counts[m] = arm_compiled_counts.get(m, 0) + 1
                    jk = jkey(pid, it["stmt"])
                    if jk not in jud_rec:
                        raise AssertionError(f"Missing judge_cache entry for {m} seed {s} {pid}")
                    jr = jud_rec[jk]
                    if not jr.get("parsed", False):
                        arm_unparsed_counts[m] = arm_unparsed_counts.get(m, 0) + 1
                        unp_jkeys_here.append(jk)
                        f_false.append(False)
                        f_true.append(True)
                        tail = jr.get("reply", "")
                        is_pos_heur = bool(pos_cue_re.search(tail)) and not bool(neg_cue_re.search(tail))
                        f_heur.append(is_pos_heur)
                    else:
                        val = bool(jr.get("faithful", False))
                        f_false.append(val)
                        f_true.append(val)
                        f_heur.append(val)
            if unp_jkeys_here:
                seed_unp_occ[p_idx] = unp_jkeys_here
            per_prob[pid] = {
                "compile": float(np.mean(cs)),
                "f_false": float(np.mean(f_false)),
                "f_true": float(np.mean(f_true)),
                "f_heur": float(np.mean(f_heur)),
                "f16_false": float(any(f_false)),
                "c16": float(any(cs)),
            }
        arms_data.setdefault(m, {})[s] = per_prob
        arm_unparsed_jkey_occ.setdefault(m, {})[s] = seed_unp_occ

    exp13_sampled_compiled = sum(arm_compiled_counts.get(m, 0) for m in EXP13_ARMS)
    exp13_sampled_unparsed = sum(arm_unparsed_counts.get(m, 0) for m in EXP13_ARMS)
    exp15_new_sampled_compiled = sum(arm_compiled_counts.get(m, 0) for m in EXP15_NEW_ARMS)
    exp15_new_sampled_unparsed = sum(arm_unparsed_counts.get(m, 0) for m in EXP15_NEW_ARMS)
    all11_sampled_compiled = exp13_sampled_compiled + exp15_new_sampled_compiled
    all11_sampled_unparsed = exp13_sampled_unparsed + exp15_new_sampled_unparsed

    candidate_and_unparsed_diagnostics = {
        "unique_compile_cache_keys_exp13": len(comp13),
        "unique_compile_cache_keys_exp15": len(comp15),
        "unique_compile_cache_keys_union_incl_controls": len(comp),
        "unique_7b_sampled_plus_greedy_candidate_keys": len(all_sampled_plus_greedy_ckeys),
        "unique_7b_sampled_only_candidate_keys": len(all_sampled_ckeys),
        "unique_7b_ok_shape_verified_keys_union": len(all_ok_shape_ckeys),
        "unique_7b_ok_shape_verified_keys_exp13_7arms": len(exp13_ok_shape_ckeys),
        "unique_7b_ok_shape_verified_keys_exp15_4new_arms": len(exp15_new_ok_shape_ckeys),
        "unique_7b_compiled_candidate_keys_union": len(all_compiled_ckeys),
        "deduplicated_judge_cache_population": {
            "exp13_unique_judge_items_incl_controls_and_greedy": len(jud13),
            "exp13_unparsed_unique_items": len(unp13),
            "exp13_unparsed_pct": round(100.0 * len(unp13) / len(jud13), 4),
            "exp15_unique_judge_items_incl_controls_and_greedy": len(jud15),
            "exp15_unparsed_unique_items": len(unp15),
            "exp15_unparsed_pct": round(100.0 * len(unp15) / len(jud15), 4),
            "union_unique_judge_items": len(jud_rec),
            "union_unparsed_unique_items": len(unparsed_records),
            "union_unparsed_pct": round(100.0 * len(unparsed_records) / len(jud_rec), 4),
        },
        "sampled_output_weighted_compiled_population": {
            "exp13_7arms_compiled_samples": exp13_sampled_compiled,
            "exp13_7arms_unparsed_samples": exp13_sampled_unparsed,
            "exp13_7arms_unparsed_pct": round(100.0 * exp13_sampled_unparsed / exp13_sampled_compiled, 4),
            "exp15_4new_arms_compiled_samples": exp15_new_sampled_compiled,
            "exp15_4new_arms_unparsed_samples": exp15_new_sampled_unparsed,
            "exp15_4new_arms_unparsed_pct": round(100.0 * exp15_new_sampled_unparsed / exp15_new_sampled_compiled, 4),
            "all11_arms_compiled_samples": all11_sampled_compiled,
            "all11_arms_unparsed_samples": all11_sampled_unparsed,
            "all11_arms_unparsed_pct": round(100.0 * all11_sampled_unparsed / all11_sampled_compiled, 4),
        },
        "saved_reply_suffix_diagnostics": {
            "saved_suffix_cap_chars_in_judge_py": 500,
            "enable_thinking_flag_in_judge_py": False,
            "token_count_or_finish_reason_saved": False,
            "unparsed_reply_len_min": int(min(unp_lens)),
            "unparsed_reply_len_median": float(np.median(unp_lens)),
            "unparsed_reply_len_max": int(max(unp_lens)),
            "unparsed_with_saved_suffix_ge_480_chars": n_len_ge_480,
            "unparsed_with_saved_suffix_eq_500_chars": n_len_eq_500,
            "unparsed_tail_with_explicit_negative_cue": n_neg_cue,
            "unparsed_tail_with_positive_only_cue": n_pos_cue_only,
            "unparsed_tail_ambiguous_mid_reasoning": len(unparsed_records) - n_neg_cue - n_pos_cue_only,
        },
    }

    def get_mat(method: str, key: str) -> np.ndarray:
        seeds = sorted(arms_data[method])
        return np.array([[float(arms_data[method][s][pid][key]) for pid in tids] for s in seeds], dtype=np.float64)

    def build_key_consistent_adversarial_mats(
        a_name: str, b_name: str, minimize_a_minus_b: bool = True
    ) -> Tuple[np.ndarray, np.ndarray, int]:
        """Assign each unique unparsed jkey a single consistent label in {0, 1} across both arms
        chosen to minimize (or maximize) mean(A - B). Returns (mat_a, mat_b, n_shared_unparsed_jkeys)."""
        seeds_a = sorted(arms_data[a_name])
        seeds_b = sorted(arms_data[b_name])
        if seeds_a != seeds_b:
            raise ValueError(f"Seed mismatch between {a_name} ({seeds_a}) and {b_name} ({seeds_b})")
        weight_a: Dict[str, float] = {}
        weight_b: Dict[str, float] = {}
        for s in seeds_a:
            for _p_idx, jks in arm_unparsed_jkey_occ[a_name][s].items():
                for jk in jks:
                    weight_a[jk] = weight_a.get(jk, 0.0) + 1.0
            for _p_idx, jks in arm_unparsed_jkey_occ[b_name][s].items():
                for jk in jks:
                    weight_b[jk] = weight_b.get(jk, 0.0) + 1.0
        shared_keys = set(weight_a) & set(weight_b)
        all_keys = set(weight_a) | set(weight_b)
        assign_one: Set[str] = set()
        for jk in all_keys:
            net = weight_a.get(jk, 0.0) - weight_b.get(jk, 0.0)
            if minimize_a_minus_b:
                # Set label=1 iff B gets strictly greater weight than A
                if net < 0.0:
                    assign_one.add(jk)
            else:
                # Maximize A - B: set label=1 iff A gets >= weight than B
                if net > 0.0:
                    assign_one.add(jk)

        mat_a = get_mat(a_name, "f_false").copy()
        mat_b = get_mat(b_name, "f_false").copy()
        for s_i, s in enumerate(seeds_a):
            for p_idx, jks in arm_unparsed_jkey_occ[a_name][s].items():
                add_a = sum(1 for jk in jks if jk in assign_one)
                if add_a:
                    mat_a[s_i, p_idx] += add_a / 16.0
            for p_idx, jks in arm_unparsed_jkey_occ[b_name][s].items():
                add_b = sum(1 for jk in jks if jk in assign_one)
                if add_b:
                    mat_b[s_i, p_idx] += add_b / 16.0
        return mat_a, mat_b, len(shared_keys)

    per_arm_summary = {}
    exported_matrices = {"problem_ids": tids, "arms": {}}
    for m in sorted(arms_data):
        comp_n = arm_compiled_counts.get(m, 0)
        unp_n = arm_unparsed_counts.get(m, 0)
        f_mat = get_mat(m, "f_false")
        ft_mat = get_mat(m, "f_true")
        c_mat = get_mat(m, "compile")
        f_prob = f_mat.mean(axis=0)
        c_prob = c_mat.mean(axis=0)
        ci_f_10k = single_arm_boot_ci(f_prob, n_boot=10000, seed=12345)
        ci_c_10k = single_arm_boot_ci(c_prob, n_boot=10000, seed=12345)
        ci_f_50k = single_arm_boot_ci(f_prob, n_boot=50000, seed=20261228)
        ci_c_50k = single_arm_boot_ci(c_prob, n_boot=50000, seed=20261228)
        per_arm_summary[m] = {
            "seeds": sorted(arms_data[m]),
            "compiled_sample_continuations": comp_n,
            "unparsed_sample_continuations": unp_n,
            "unparsed_pct_of_compiled_samples": round(100.0 * unp_n / max(1, comp_n), 4),
            "faithful_at_1_pct": round(100.0 * float(f_prob.mean()), 4),
            "faithful_at_1_ci95_seed12345_10k": [round(100.0 * x, 4) for x in ci_f_10k],
            "faithful_at_1_ci95_50k": [round(100.0 * x, 4) for x in ci_f_50k],
            "faithful_at_1_unparsed_true_pct": round(100.0 * float(ft_mat.mean()), 4),
            "compile_at_1_pct": round(100.0 * float(c_prob.mean()), 4),
            "compile_at_1_ci95_seed12345_10k": [round(100.0 * x, 4) for x in ci_c_10k],
            "compile_at_1_ci95_50k": [round(100.0 * x, 4) for x in ci_c_50k],
            "faithful_at_16_pct": round(100.0 * float(get_mat(m, "f16_false").mean()), 4),
        }
        exported_matrices["arms"][m] = {
            "seeds": sorted(arms_data[m]),
            "compile_matrix": [[round(float(x), 6) for x in row] for row in c_mat],
            "faithful_unparsed_false_matrix": [[round(float(x), 6) for x in row] for row in f_mat],
            "faithful_unparsed_true_matrix": [[round(float(x), 6) for x in row] for row in ft_mat],
        }

    contrast_pairs: List[Tuple[str, str, str]] = [
        ("zstd_dict_gain", "length_matched_random", "primary"),
        ("zstd_dict_lenstrat", "random", "primary"),
        ("embedding_knn", "random", "primary"),
        ("zstd_dict_gain", "zstd_dict_lenstrat", "primary"),
        ("embedding_knn", "zipfit_gzip_l6", "primary"),
        ("zstd_dict_lenstrat", "length_matched_random", "h15a_original_conjunction_check"),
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
            raise AssertionError(f"Required contrast arm missing: {a_name} vs {b_name}")
        mat_a_false = get_mat(a_name, "f_false")
        mat_b_false = get_mat(b_name, "f_false")
        mat_a_true = get_mat(a_name, "f_true")
        mat_b_true = get_mat(b_name, "f_true")
        mat_a_comp = get_mat(a_name, "compile")
        mat_b_comp = get_mat(b_name, "compile")

        mat_a_kc_min, mat_b_kc_min, n_shared_unp = build_key_consistent_adversarial_mats(
            a_name, b_name, minimize_a_minus_b=True
        )
        mat_a_kc_max, mat_b_kc_max, _ = build_key_consistent_adversarial_mats(
            a_name, b_name, minimize_a_minus_b=False
        )

        base_stats = paired_boot(mat_a_false.mean(axis=0) - mat_b_false.mean(axis=0), n_boot=50000, seed=54321)
        kc_adv_a_stats = paired_boot(mat_a_kc_min.mean(axis=0) - mat_b_kc_min.mean(axis=0), n_boot=50000, seed=54321)
        kc_adv_b_stats = paired_boot(mat_a_kc_max.mean(axis=0) - mat_b_kc_max.mean(axis=0), n_boot=50000, seed=54321)
        outer_adv_a_stats = paired_boot(mat_a_false.mean(axis=0) - mat_b_true.mean(axis=0), n_boot=50000, seed=54321)
        outer_adv_b_stats = paired_boot(mat_a_true.mean(axis=0) - mat_b_false.mean(axis=0), n_boot=50000, seed=54321)
        opt_both_stats = paired_boot(mat_a_true.mean(axis=0) - mat_b_true.mean(axis=0), n_boot=50000, seed=54321)
        comp_stats = paired_boot(mat_a_comp.mean(axis=0) - mat_b_comp.mean(axis=0), n_boot=50000, seed=54321)

        two_lvl_base = two_level_seed_problem_boot(mat_a_false, mat_b_false, n_boot=50000, seed=20261228)
        two_lvl_kc_adv_a = two_level_seed_problem_boot(mat_a_kc_min, mat_b_kc_min, n_boot=50000, seed=20261228)

        contrast_results.append(
            {
                "A": a_name,
                "B": b_name,
                "family": fam,
                "shared_unparsed_jkeys_between_A_and_B": n_shared_unp,
                "baseline_unparsed_false": base_stats,
                "key_consistent_adversarial_against_A": kc_adv_a_stats,
                "key_consistent_adversarial_against_B": kc_adv_b_stats,
                "outer_per_arm_adversarial_against_A": outer_adv_a_stats,
                "outer_per_arm_adversarial_against_B": outer_adv_b_stats,
                "optimistic_both_true": opt_both_stats,
                "compile_at_1_judge_free": comp_stats,
                "two_level_seed_x_problem_baseline": two_lvl_base,
                "two_level_seed_x_problem_key_consistent_adv_A": two_lvl_kc_adv_a,
            }
        )

    prim_indices = [i for i, r in enumerate(contrast_results) if r["family"] == "primary"]
    if len(prim_indices) != 5:
        raise AssertionError(f"Expected exactly 5 primary contrasts, got {len(prim_indices)}")

    base_holm = holm_adjust(
        [contrast_results[i]["baseline_unparsed_false"]["p_two_sided_phipson_smyth"] for i in prim_indices]
    )
    kc_adv_holm = holm_adjust(
        [contrast_results[i]["key_consistent_adversarial_against_A"]["p_two_sided_phipson_smyth"] for i in prim_indices]
    )
    outer_adv_holm = holm_adjust(
        [contrast_results[i]["outer_per_arm_adversarial_against_A"]["p_two_sided_phipson_smyth"] for i in prim_indices]
    )
    comp_holm = holm_adjust(
        [contrast_results[i]["compile_at_1_judge_free"]["p_two_sided_phipson_smyth"] for i in prim_indices]
    )
    two_lvl_base_holm = holm_adjust(
        [contrast_results[i]["two_level_seed_x_problem_baseline"]["two_level_p_phipson_smyth"] for i in prim_indices]
    )
    two_lvl_adv_holm = holm_adjust(
        [
            contrast_results[i]["two_level_seed_x_problem_key_consistent_adv_A"]["two_level_p_phipson_smyth"]
            for i in prim_indices
        ]
    )
    for idx, bh, kch, oah, ch, tbh, tah in zip(
        prim_indices, base_holm, kc_adv_holm, outer_adv_holm, comp_holm, two_lvl_base_holm, two_lvl_adv_holm
    ):
        contrast_results[idx]["baseline_unparsed_false"]["holm_primary5_phipson_smyth"] = bh
        contrast_results[idx]["key_consistent_adversarial_against_A"]["holm_primary5_phipson_smyth"] = kch
        contrast_results[idx]["outer_per_arm_adversarial_against_A"]["holm_primary5_phipson_smyth"] = oah
        contrast_results[idx]["compile_at_1_judge_free"]["holm_primary5_phipson_smyth"] = ch
        contrast_results[idx]["two_level_seed_x_problem_baseline"]["holm_primary5_phipson_smyth"] = tbh
        contrast_results[idx]["two_level_seed_x_problem_key_consistent_adv_A"]["holm_primary5_phipson_smyth"] = tah

    # Apples-to-apples Pool-level KS, Jaccard, and stdlib 32 KiB zlib zdict benchmark
    pool_path = f"{args.exp15_out}/data/pool.jsonl"
    target_path = f"{args.exp15_out}/data/target_valid.jsonl"
    ntok_path = f"{args.exp13_out}/diagnostics/ntok.npy"
    for p in (pool_path, target_path, ntok_path):
        if not os.path.exists(p):
            raise FileNotFoundError(f"Required pool/token file missing: {p}")

    pool_rows = [json.loads(line) for line in open(pool_path, encoding="utf-8")]
    target_rows = [json.loads(line) for line in open(target_path, encoding="utf-8")]
    ntok = np.load(ntok_path)
    if len(pool_rows) != 114656 or len(ntok) != 114656 or len(target_rows) != 185:
        raise AssertionError(f"Unexpected pool/target counts: pool={len(pool_rows)}, ntok={len(ntok)}, target={len(target_rows)}")

    pool_texts = [r["text"] for r in pool_rows]
    # Exact target document rendering matching Exp 13 / Exp 15 select15.py!
    target_texts = [statement_doc(r["nl"], strip_header(r["formal"])) for r in target_rows]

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

    order_zlib = np.argsort(-zlib_scores, kind="mergesort")
    sel_zlib_ids, sel_zlib_tokens = fill_budget(order_zlib, ntok, 2_000_000)
    sel_zlib_set = set(sel_zlib_ids)
    zlib_tok_lens = ntok[sel_zlib_ids]

    sel_sets: Dict[str, Set[int]] = {}
    sel_lens: Dict[str, np.ndarray] = {}
    for sp in sorted(glob.glob(f"{args.exp15_out}/selections/*.json")):
        name = os.path.splitext(os.path.basename(sp))[0]
        obj = json.load(open(sp, encoding="utf-8"))
        ids_arr = [int(x) for x in obj["ids"]]
        if not ids_arr:
            raise AssertionError(f"Empty selection IDs in {sp}")
        sel_sets[name] = set(ids_arr)
        sel_lens[name] = ntok[ids_arr].astype(np.float64)

    if len(sel_sets) < 15:
        raise AssertionError(f"Expected >=15 selection JSONs in {args.exp15_out}/selections, got {len(sel_sets)}")

    sel_sets["zlib_zdict_32k"] = sel_zlib_set
    sel_lens["zlib_zdict_32k"] = zlib_tok_lens.astype(np.float64)

    ks_pairs = {}
    for a_k, b_k in [
        ("zstd_dict_gain", "length_matched_random_seed42"),
        ("zstd_dict_gain", "zipfit_gzip_l6"),
        ("zstd_dict_lenstrat", "random_seed42"),
        ("ncd_top_lenstrat", "random_seed42"),
        ("ncd_top_lenstrat", "ncd_bottom_lenstrat"),
        ("embedding_knn", "random_seed42"),
        ("gzip_level0_control", "zipfit_gzip_l6"),
        ("zlib_zdict_32k", "zstd_dict_gain"),
        ("zlib_zdict_32k", "zipfit_gzip_l6"),
        ("zlib_zdict_32k", "length_matched_random_seed42"),
        ("zlib_zdict_32k", "random_seed42"),
    ]:
        ks_pairs[f"{a_k}_vs_{b_k}"] = round(ks_2sample(sel_lens[a_k], sel_lens[b_k]), 5)

    jaccard_vs_zlib = {}
    for k, sset in sorted(sel_sets.items()):
        if k == "zlib_zdict_32k":
            continue
        jaccard_vs_zlib[k] = round(len(sel_zlib_set & sset) / len(sel_zlib_set | sset), 4)

    # Decile-stratified token-length share check across pool ntok deciles (10 quantile bins)
    decile_edges = np.quantile(ntok, np.linspace(0.0, 1.0, 11)[1:-1])
    pool_deciles = np.digitize(ntok, decile_edges)  # 0..9
    decile_shares = {}
    for arm_k in (
        "zstd_dict_gain",
        "length_matched_random_seed42",
        "zipfit_gzip_l6",
        "gzip_level0_control",
        "zstd_dict_lenstrat",
        "ncd_top_lenstrat",
        "ncd_ols_resid",
        "embedding_knn",
        "zlib_zdict_32k",
        "random_seed42",
    ):
        if arm_k in sel_sets:
            ids_list = sorted(sel_sets[arm_k])
            d_bins = pool_deciles[ids_list]
            shares = [round(float(np.mean(d_bins == b)), 4) for b in range(10)]
            decile_shares[arm_k] = {
                "decile_shares_1_to_10": shares,
                "deciles_6_to_10_share": round(float(sum(shares[5:])), 4),
            }

    rho_zlib_ntok = float(spearmanr(zlib_scores, ntok).statistic)
    zstd_scores_path = f"{args.exp15_out}/diagnostics/zstd_dict_gain_scores.npy"
    zipfit_scores_path = f"{args.exp13_out}/diagnostics/zipfit_scores.npy"
    rho_zlib_vs_zstd = (
        round(float(spearmanr(zlib_scores, np.load(zstd_scores_path)).statistic), 4)
        if os.path.exists(zstd_scores_path)
        else None
    )
    rho_zlib_vs_gzip6 = (
        round(float(spearmanr(zlib_scores, np.load(zipfit_scores_path)).statistic), 4)
        if os.path.exists(zipfit_scores_path)
        else None
    )

    pool_analysis = {
        "pool_docs": len(pool_texts),
        "pool_tokens_ntok": int(ntok.sum()),
        "target_docs": len(target_texts),
        "target_format": "statement_doc(nl, strip_header(formal)) (exact Exp 13/15 parity)",
        "zlib_zdict_32k_dict_bytes": len(zdict_32k),
        "zlib_zdict_32k_single_thread_wall_s": round(zlib_wall_s, 3),
        "zlib_zdict_32k_spearman_vs_ntok": round(rho_zlib_ntok, 4),
        "zlib_zdict_32k_spearman_vs_zstd_dict_gain": rho_zlib_vs_zstd,
        "zlib_zdict_32k_spearman_vs_zipfit_gzip_l6": rho_zlib_vs_gzip6,
        "zlib_zdict_32k_top2m_n_docs": len(sel_zlib_ids),
        "zlib_zdict_32k_top2m_tokens": int(sel_zlib_tokens),
        "zlib_zdict_32k_top2m_median_ntok": float(np.median(zlib_tok_lens)),
        "zlib_zdict_32k_top2m_iqr_ntok": [
            float(np.percentile(zlib_tok_lens, 25)),
            float(np.percentile(zlib_tok_lens, 75)),
        ],
        "verified_selection_files_count": len(sel_sets) - 1,
        "ks_distances_ntok": ks_pairs,
        "zlib_zdict_32k_jaccard_vs_exp13_15_arms": jaccard_vs_zlib,
        "pool_ntok_decile_shares": decile_shares,
    }

    out_payload = {
        "schema_version": "1.1.0-post-qa-v2",
        "audit_wall_s": round(time.perf_counter() - t0, 3),
        "n_problems": len(tids),
        "candidate_and_unparsed_diagnostics": candidate_and_unparsed_diagnostics,
        "per_arm_unparsed_and_sensitivity": per_arm_summary,
        "contrasts_sensitivity_tost_and_two_level": contrast_results,
        "pool_ks_and_stdlib_zlib_zdict_114k_benchmark": pool_analysis,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(out_payload, f, indent=2)
    with open(args.out_matrices_json, "w", encoding="utf-8") as f:
        json.dump(exported_matrices, f)
    print(f"Wrote {args.out_json} and {args.out_matrices_json} in {out_payload['audit_wall_s']}s", flush=True)


if __name__ == "__main__":
    main()
