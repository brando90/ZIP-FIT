#!/usr/bin/env python3
"""Experiment 17 (Part C + Part A/B Input Preparation — CPU-only on SNAP skampere3):
1. Part C: On the frozen 114,656-doc Lean 4 ProofNet# pool (read-only Exp 13 & Exp 15), constructs
   exact 20-bin zstd_dict_lmr (seeds 42,43,44) matched to zstd_dict_gain, computes full-pool
   zlib_zdict_32k and headerless lz4_block_ncd scores, decile-by-decile token-length distributions,
   and subpool (Lean-Workbook vs. Herald) R^2 & within-subpool Spearman decompositions.
2. Part A prep: Extracts all 434 unparsed unique items + 120 deterministic stratified already-parsed
   parity-control items (seed=20261229) from the read-only unified Exp 13/15 judge caches, verifying
   every SHA-256 jkey against reconstructed prompts so mercury2 can run rejudge17_partA.py directly.
3. Part B prep: Reconstructs and hash-verifies the exact frozen 47,072-doc 13-gram-decontaminated
   Python pool and disjoint 82/82 HumanEval split (Experiment 11), quantifies Alpaca vs. CodeParrot
   subpool token saturation, and writes frozen 2M-token selections for all 7 non-base Part B arms:
   zstd_dict_gain, zstd_dict_lmr (seeds 42,43,44), zstd_dict_lenstrat, zlib_zdict_32k,
   lz4_block_ncd, zipfit_gzip_l6, and random (seeds 42,43,44).
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import random
import re
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Dict, List, Tuple

import lz4.block
import numpy as np
import zstandard as zstd
from scipy.stats import spearmanr

REPO_ROOT = Path(__file__).resolve().parents[2]
EXP11_DIR = REPO_ROOT / "experiments" / "11_tmlr_major_revision_phase1_start_29Nov2026"
EXP13_DIR = REPO_ROOT / "experiments" / "13_lean4_7b_powered_length_structure_start_13Dec2026"
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(EXP11_DIR))

import select_and_diagnose as s11  # noqa: E402
from zip_fit import compute_zdict_gain  # noqa: E402

SEEDS = [42, 43, 44]
N_BINS_STRAT = 100

JUDGE_TEMPLATE = """You are checking a Lean 4 autoformalization.

Natural-language statement:
{nl}

Reference Lean 4 formalization (known correct):
{gold}

Candidate Lean 4 formalization:
{cand}

Question: Is the candidate a faithful formalization of the natural-language statement, i.e. logically equivalent to the reference up to renaming, notation, or harmless restatement, with the same objects, hypotheses, quantifiers and conclusion? A candidate that is weaker, stronger, trivial, about different objects, or missing/adding hypotheses is UNFAITHFUL.
Reply in exactly this format:
REASON: <one or two sentences>
VERDICT: FAITHFUL or UNFAITHFUL"""

PROMPT_NL = "Natural language statement:\n"
PROMPT_FL = "Lean 4 formal statement:\n"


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


def ckey(header: str, stmt: str) -> str:
    return hashlib.sha256((header + "\n\x00\n" + stmt).encode("utf-8")).hexdigest()


def jkey(pid: str, stmt: str) -> str:
    return hashlib.sha256((pid + "\x00" + stmt).encode("utf-8")).hexdigest()


def ks_2sample(a: np.ndarray, b: np.ndarray) -> float:
    sa = np.sort(np.asarray(a, dtype=np.float64))
    sb = np.sort(np.asarray(b, dtype=np.float64))
    grid = np.concatenate([sa, sb])
    cdf_a = np.searchsorted(sa, grid, side="right") / len(sa)
    cdf_b = np.searchsorted(sb, grid, side="right") / len(sb)
    return float(np.max(np.abs(cdf_a - cdf_b)))


def strat_100(scores: np.ndarray, ntok: np.ndarray, budget: int) -> Tuple[List[int], int]:
    edges = np.quantile(ntok, np.linspace(0, 1, N_BINS_STRAT + 1)[1:-1])
    bins = np.digitize(ntok, edges)
    frac = budget / float(ntok.sum())
    sel: List[int] = []
    tot = 0
    for b in np.unique(bins):
        idx = np.where(bins == b)[0]
        o = idx[np.argsort(-scores[idx], kind="stable")]
        quota = frac * float(ntok[idx].sum())
        got: List[int] = []
        t = 0
        for i in o:
            if t >= quota:
                break
            got.append(int(i))
            t += int(ntok[i])
        sel.extend(got)
        tot += t
    return sel, tot


def compute_zstd_dict_gain(texts: List[str], targets: List[str], dict_size: int = 112640, level: int = 3) -> Tuple[np.ndarray, dict]:
    t0 = time.perf_counter()
    target_samples = [t.encode("utf-8") for t in targets]
    zdict = zstd.train_dictionary(dict_size, target_samples)
    c_raw = zstd.ZstdCompressor(level=level)
    c_dict = zstd.ZstdCompressor(level=level, dict_data=zdict)
    gains = np.empty(len(texts), dtype=np.float64)
    raw_sizes = np.empty(len(texts), dtype=np.int64)
    dict_sizes = np.empty(len(texts), dtype=np.int64)
    for i, t in enumerate(texts):
        b = t.encode("utf-8")
        sr = len(c_raw.compress(b))
        sd = len(c_dict.compress(b))
        raw_sizes[i] = sr
        dict_sizes[i] = sd
        gains[i] = (sr - sd) / max(sr, 1)
    wall = time.perf_counter() - t0
    return gains, {
        "wall_s": wall,
        "dict_bytes": len(zdict.as_bytes()),
        "level": level,
        "mean_raw_bytes": float(raw_sizes.mean()),
        "mean_dict_bytes": float(dict_sizes.mean()),
    }


_LZ4B_TARGETS: List[bytes] = []
_LZ4B_TSIZES: List[int] = []


def _init_lz4b_pool(t_bytes: List[bytes], t_sizes: List[int]) -> None:
    global _LZ4B_TARGETS, _LZ4B_TSIZES
    _LZ4B_TARGETS = t_bytes
    _LZ4B_TSIZES = t_sizes


def _lz4b_worker(xb: bytes) -> float:
    if len(xb) == 0:
        return 0.0
    cx = len(lz4.block.compress(xb, store_size=False))
    acc = 0.0
    for tb, ct in zip(_LZ4B_TARGETS, _LZ4B_TSIZES):
        if ct == 0:
            continue
        cxy = len(lz4.block.compress(xb + tb, store_size=False))
        mn = cx if cx < ct else ct
        mx = cx if cx > ct else ct
        acc += 1.0 - (cxy - mn) / mx
    return acc / len(_LZ4B_TARGETS)


def compute_lz4_block_ncd_parallel(texts: List[str], targets: List[str], workers: int) -> Tuple[np.ndarray, dict]:
    t0 = time.perf_counter()
    t_bytes = [t.encode("utf-8") for t in targets]
    t_sizes = [len(lz4.block.compress(tb, store_size=False)) if tb else 0 for tb in t_bytes]
    x_bytes = [x.encode("utf-8") for x in texts]
    with Pool(processes=workers, initializer=_init_lz4b_pool, initargs=(t_bytes, t_sizes)) as pool:
        res = pool.map(_lz4b_worker, x_bytes, chunksize=256)
    arr = np.asarray(res, dtype=np.float64)
    wall = time.perf_counter() - t0
    return arr, {"wall_s": wall, "workers": workers}


def ols_r2(y: np.ndarray, X: np.ndarray) -> float:
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return 1.0 - ss_res / max(ss_tot, 1e-12)


def run_partC_lean4(exp13_out: str, exp15_out: str, workers: int) -> dict:
    print("[Part C] Loading frozen 114,656-doc Lean 4 ProofNet# pool...", flush=True)
    pool = [json.loads(line) for line in open(f"{exp13_out}/data/pool.jsonl", encoding="utf-8")]
    texts = [d["text"] for d in pool]
    srcs = np.array([d["src"] for d in pool])
    unique_srcs = sorted(set(srcs.tolist()))
    valid = [json.loads(line) for line in open(f"{exp13_out}/data/target_valid.jsonl", encoding="utf-8")]
    targets = [statement_doc(r["nl"], strip_header(r["formal"])) for r in valid]

    ntok = np.load(f"{exp13_out}/diagnostics/ntok.npy")
    gzip_sc = np.load(f"{exp13_out}/diagnostics/zipfit_scores.npy")
    zstd_sc = np.load(f"{exp15_out}/diagnostics/zstd_dict_gain_scores.npy")
    bge_sc = np.load(f"{exp15_out}/diagnostics/embedding_knn_scores.npy")
    ols_sc = np.load(f"{exp15_out}/diagnostics/ncd_ols_resid_scores.npy")

    assert len(texts) == 114656 and len(ntok) == 114656, "Lean 4 pool size mismatch"

    t0 = time.perf_counter()
    zlib_sc = np.asarray(
        compute_zdict_gain(texts, targets, compress_level=1, max_dict_bytes=32768, filter_empty=False),
        dtype=np.float64,
    )
    zlib_wall = time.perf_counter() - t0

    lz4b_sc, lz4b_meta = compute_lz4_block_ncd_parallel(texts, targets, workers=workers)

    # Load existing Exp 15 selections and construct exact zstd_dict_lmr (seeds 42, 43, 44)
    sel_zstd_gain = json.load(open(f"{exp15_out}/selections/zstd_dict_gain.json"))["ids"]
    sel_gzip_lmr42 = json.load(open(f"{exp15_out}/selections/length_matched_random_seed42.json"))["ids"]
    sel_rand42 = json.load(open(f"{exp15_out}/selections/random_seed42.json"))["ids"]
    sel_zlib, _ = s11.fill_budget(np.argsort(-zlib_sc, kind="stable"), ntok, 2_000_000)
    sel_lz4b, _ = s11.fill_budget(np.argsort(-lz4b_sc, kind="stable"), ntok, 2_000_000)
    sel_zlib_ls, _ = strat_100(zlib_sc, ntok, 2_000_000)
    sel_lz4b_ls, _ = strat_100(lz4b_sc, ntok, 2_000_000)

    zstd_lmr_stats = {}
    for sd in SEEDS:
        ids_lmr, tot_lmr = s11.length_matched(sel_zstd_gain, ntok, 2_000_000, sd, n_bins=20)
        zstd_lmr_stats[f"seed{sd}"] = {
            "n_docs": len(ids_lmr),
            "tokens": int(tot_lmr),
            "tok_median": float(np.median(ntok[ids_lmr])),
            "tok_mean": float(ntok[ids_lmr].mean()),
            "ks_vs_zstd_dict_gain": ks_2sample(ntok[ sel_zstd_gain ], ntok[ids_lmr]),
            "jaccard_vs_zstd_dict_gain": len(set(sel_zstd_gain) & set(ids_lmr)) / len(set(sel_zstd_gain) | set(ids_lmr)),
            "jaccard_vs_gzip_lmr_seed42": len(set(sel_gzip_lmr42) & set(ids_lmr)) / len(set(sel_gzip_lmr42) | set(ids_lmr)),
            "lean_workbook_frac": float(np.mean(srcs[ids_lmr] == "lean_workbook")),
        }

    # Decile-by-decile token share audit across pool length deciles
    dec_edges = np.quantile(ntok, np.linspace(0, 1, 11)[1:-1])
    dec_bins = np.digitize(ntok, dec_edges)  # 0..9

    def decile_doc_shares(ids_list: List[int]) -> List[float]:
        b = dec_bins[np.asarray(ids_list)]
        return [round(float(np.mean(b == d)), 4) for d in range(10)]

    # Subpool variance decomposition & within-subpool correlations
    is_wb = (srcs == "lean_workbook").astype(np.float64)
    log_l = np.log(np.maximum(ntok.astype(np.float64), 1.0))
    X_src = np.column_stack([np.ones_like(is_wb), is_wb])
    X_len = np.column_stack([np.ones_like(log_l), log_l, ntok.astype(np.float64), log_l ** 2])
    X_both = np.column_stack([np.ones_like(log_l), is_wb, log_l, ntok.astype(np.float64), log_l ** 2])

    scorers = {
        "zstd_dict_gain": zstd_sc,
        "zlib_zdict_32k": zlib_sc,
        "lz4_block_ncd": lz4b_sc,
        "zipfit_gzip_l6": gzip_sc,
        "ncd_ols_resid": ols_sc,
        "embedding_knn_bge": bge_sc,
    }
    decomp = {}
    for name, sc in scorers.items():
        y = sc.astype(np.float64)
        within = {}
        for sname in unique_srcs:
            m = srcs == sname
            within[sname] = {
                "n_docs": int(m.sum()),
                "mean_score": float(y[m].mean()),
                "std_score": float(y[m].std()),
                "spearman_vs_ntok": float(spearmanr(y[m], ntok[m]).correlation),
                "spearman_vs_bge_knn": float(spearmanr(y[m], bge_sc[m]).correlation),
                "spearman_vs_zstd_dict_gain": float(spearmanr(y[m], zstd_sc[m]).correlation),
            }
        decomp[name] = {
            "pool_spearman_vs_ntok": float(spearmanr(y, ntok).correlation),
            "pool_spearman_vs_bge_knn": float(spearmanr(y, bge_sc).correlation),
            "pool_spearman_vs_zstd_dict_gain": float(spearmanr(y, zstd_sc).correlation),
            "r2_subpool_only": ols_r2(y, X_src),
            "r2_length_poly_only": ols_r2(y, X_len),
            "r2_subpool_plus_length": ols_r2(y, X_both),
            "within_subpool": within,
        }

    return {
        "pool_docs": len(texts),
        "pool_tokens": int(ntok.sum()),
        "subpool_counts": {s: int((srcs == s).sum()) for s in unique_srcs},
        "subpool_tokens": {s: int(ntok[srcs == s].sum()) for s in unique_srcs},
        "subpool_median_ntok": {s: float(np.median(ntok[srcs == s])) for s in unique_srcs},
        "timings": {
            "zlib_zdict_32k_multiworker_pool_s": zlib_wall,
            "zlib_zdict_32k_workers": os.cpu_count() or 1,
            "lz4_block_ncd_parallel": lz4b_meta,
        },
        "exact_zstd_dict_lmr_audit": {
            "ks_zstd_dict_gain_vs_exp15_gzip_lmr_seed42": ks_2sample(ntok[sel_zstd_gain], ntok[sel_gzip_lmr42]),
            "zstd_dict_gain_lean_workbook_frac": float(np.mean(srcs[sel_zstd_gain] == "lean_workbook")),
            "exp15_gzip_lmr_seed42_lean_workbook_frac": float(np.mean(srcs[sel_gzip_lmr42] == "lean_workbook")),
            "exact_20bin_zstd_dict_lmr": zstd_lmr_stats,
            "decile_doc_shares_zstd_dict_gain": decile_doc_shares(sel_zstd_gain),
            "decile_doc_shares_exp15_gzip_lmr_s42": decile_doc_shares(sel_gzip_lmr42),
        },
        "new_v110_scorers_on_114k_lean4_pool": {
            "zlib_zdict_32k_top2M": {
                "n_docs": len(sel_zlib),
                "tok_median": float(np.median(ntok[sel_zlib])),
                "ks_vs_random42": ks_2sample(ntok[sel_zlib], ntok[sel_rand42]),
                "lean_workbook_frac": float(np.mean(srcs[sel_zlib] == "lean_workbook")),
                "jaccard_vs_zstd_dict_gain": len(set(sel_zlib) & set(sel_zstd_gain)) / len(set(sel_zlib) | set(sel_zstd_gain)),
            },
            "lz4_block_ncd_top2M": {
                "n_docs": len(sel_lz4b),
                "tok_median": float(np.median(ntok[sel_lz4b])),
                "ks_vs_random42": ks_2sample(ntok[sel_lz4b], ntok[sel_rand42]),
                "lean_workbook_frac": float(np.mean(srcs[sel_lz4b] == "lean_workbook")),
                "jaccard_vs_zstd_dict_gain": len(set(sel_lz4b) & set(sel_zstd_gain)) / len(set(sel_lz4b) | set(sel_zstd_gain)),
            },
            "zlib_zdict_32k_lenstrat_lean_workbook_frac": float(np.mean(srcs[sel_zlib_ls] == "lean_workbook")),
            "lz4_block_ncd_lenstrat_lean_workbook_frac": float(np.mean(srcs[sel_lz4b_ls] == "lean_workbook")),
        },
        "subpool_and_length_variance_decomposition": decomp,
    }


def prepare_partA_rejudge_inputs(exp13_out: str, exp15_out: str, partA_dir: str) -> dict:
    print("[Part A Prep] Reconstructing exact prompts for 434 unparsed + 120 stratified parity controls...", flush=True)
    os.makedirs(partA_dir, exist_ok=True)
    probs = [json.loads(line) for line in open(f"{exp13_out}/data/eval_test.jsonl", encoding="utf-8")]
    P = {p["id"]: p for p in probs}
    gold = {p["id"]: strip_header(p["formal"]) + " by sorry" for p in probs}
    ids = [p["id"] for p in probs]

    comp: Dict[str, bool] = {}
    for base in (exp13_out, exp15_out):
        for line in open(f"{base}/lean/compile_cache.jsonl", encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                comp[r["key"]] = bool(r["ok"])

    # Reconstruct every (key -> (pid, raw_cand_for_prompt, kind)) exactly as judge.py does
    items: Dict[str, Tuple[str, str, str]] = {}
    for p in probs:
        items[jkey(p["id"], gold[p["id"]])] = (p["id"], gold[p["id"]], "control_gold")
    for i, pid in enumerate(ids):
        other = gold[ids[(i + 1) % len(ids)]]
        items[jkey(pid, "MISMATCH\x00" + other)] = (pid, other, "control_mismatch")

    def corrupt(st: str):
        for x, y in (("≤", "<"), ("<", "≤"), ("≥", ">"), (">", "≥"), ("∀", "∃"), ("∃", "∀"), ("≠", "="), ("∧", "∨")):
            if x in st:
                return st.replace(x, y, 1)
        return None

    for p in probs:
        cg = corrupt(gold[p["id"]])
        if cg and cg != gold[p["id"]]:
            items[jkey(p["id"], "CORRUPT\x00" + cg)] = (p["id"], cg, "control_corrupt")

    for base in (exp13_out, exp15_out):
        for g in sorted(glob.glob(f"{base}/runs/*/generations.json")):
            obj = json.load(open(g, encoding="utf-8"))
            for rec in obj["problems"]:
                pid = rec["id"]
                hdr = P[pid]["header"]
                for it in [rec["greedy"]] + rec["samples"]:
                    if it["ok_shape"] and comp.get(ckey(hdr, it["stmt"])):
                        items.setdefault(jkey(pid, it["stmt"]), (pid, it["stmt"], "candidate"))

    cache13: Dict[str, dict] = {}
    for line in open(f"{exp13_out}/judge/judge_cache.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            cache13[r["key"]] = r
    cache_union = dict(cache13)
    for line in open(f"{exp15_out}/judge/judge_cache.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            cache_union[r["key"]] = r

    assert len(cache13) == 6853, f"Expected 6853 Exp 13 judge keys, got {len(cache13)}"
    assert len(cache_union) == 11278, f"Expected 11278 union judge keys, got {len(cache_union)}"

    unparsed_keys = sorted(k for k, r in cache_union.items() if not r.get("parsed"))
    assert len(unparsed_keys) == 434, f"Expected 434 unparsed keys, got {len(unparsed_keys)}"
    for k in unparsed_keys:
        assert k in items, f"Unparsed key {k} missing from reconstructed item map!"

    # Deterministic stratified 120-item parity sample from already-parsed union items
    rng = random.Random(20261229)
    cand_true = sorted(k for k, r in cache_union.items() if r.get("parsed") and r.get("kind") == "candidate" and r.get("faithful"))
    cand_false = sorted(k for k, r in cache_union.items() if r.get("parsed") and r.get("kind") == "candidate" and not r.get("faithful"))
    ctl_gold = sorted(k for k, r in cache_union.items() if r.get("parsed") and r.get("kind") == "control_gold")
    ctl_mis = sorted(k for k, r in cache_union.items() if r.get("parsed") and r.get("kind") == "control_mismatch")
    ctl_cor = sorted(k for k, r in cache_union.items() if r.get("parsed") and r.get("kind") == "control_corrupt")

    parity_keys = (
        rng.sample(cand_true, 30)
        + rng.sample(cand_false, 30)
        + rng.sample(ctl_gold, 20)
        + rng.sample(ctl_mis, 20)
        + rng.sample(ctl_cor, 20)
    )
    assert len(parity_keys) == 120 and len(set(parity_keys)) == 120
    assert not (set(parity_keys) & set(unparsed_keys))

    out_jsonl = f"{partA_dir}/items_to_judge_554.jsonl"
    with open(out_jsonl, "w", encoding="utf-8") as f:
        for role, klist in [("parity_120", parity_keys), ("unparsed_434", unparsed_keys)]:
            for k in klist:
                pid, cand, kind = items[k]
                orig = cache_union[k]
                user_content = JUDGE_TEMPLATE.format(nl=P[pid]["nl"].strip(), gold=gold[pid], cand=cand)
                rec = {
                    "role": role,
                    "key": k,
                    "id": pid,
                    "kind": kind,
                    "in_exp13": k in cache13,
                    "orig_parsed": bool(orig["parsed"]),
                    "orig_faithful": bool(orig["faithful"]),
                    "orig_reply_tail": orig.get("reply", ""),
                    "user_content": user_content,
                }
                f.write(json.dumps(rec) + "\n")

    # Also export a compact metadata map of all 11 arms' compiled samples -> jkey so aggregate17.py runs anywhere
    arm_runs = {}
    for base_dir, allowed in [
        (exp13_out, {"zipfit_gzip_l6", "gzip_level0_control", "length_matched_random", "ncd_top_lenstrat", "random", "ncd_bottom_lenstrat", "base"}),
        (exp15_out, {"zstd_dict_gain", "zstd_dict_lenstrat", "embedding_knn", "ncd_ols_resid"}),
    ]:
        for g in sorted(glob.glob(f"{base_dir}/runs/*/generations.json")):
            obj = json.load(open(g, encoding="utf-8"))
            m = obj["method"]
            sd = int(obj["seed"])
            if m not in allowed:
                continue
            per_p = {}
            for rec in obj["problems"]:
                pid = rec["id"]
                hdr = P[pid]["header"]
                g_it = rec["greedy"]
                g_jk = jkey(pid, g_it["stmt"]) if (g_it["ok_shape"] and comp.get(ckey(hdr, g_it["stmt"]))) else None
                s_jks = [
                    jkey(pid, it["stmt"]) if (it["ok_shape"] and comp.get(ckey(hdr, it["stmt"]))) else None
                    for it in rec["samples"]
                ]
                per_p[pid] = {"greedy_jkey": g_jk, "sample_jkeys": s_jks}
            arm_runs[f"{m}_seed{sd}"] = {"method": m, "seed": sd, "problems": per_p}

    # Save archived union verdicts (boolean map only, compact) + arm_runs index to partA_dir
    archived_map = {
        k: {"kind": r["kind"], "parsed": bool(r["parsed"]), "faithful": bool(r["faithful"]), "in_exp13": k in cache13}
        for k, r in cache_union.items()
    }
    json.dump(
        {"problem_ids": ids, "archived_judge_map": archived_map, "arm_runs": arm_runs},
        open(f"{partA_dir}/exp13_15_judge_index.json", "w", encoding="utf-8"),
    )
    return {
        "n_unparsed_exported": len(unparsed_keys),
        "n_parity_controls_exported": len(parity_keys),
        "n_arm_runs_indexed": len(arm_runs),
        "items_jsonl": out_jsonl,
    }


def prepare_partB_python_selections(partB_dir: str, tokenizer_path: str, workers: int, budget: int = 2_000_000) -> dict:
    print("[Part B Prep] Building & verifying frozen 47,072-doc Python pool and 82/82 HumanEval split...", flush=True)
    for sub in ("data", "splits", "selections", "diagnostics", "runs"):
        os.makedirs(f"{partB_dir}/{sub}", exist_ok=True)

    probs, A, B, split = s11.load_humaneval(partB_dir)
    frozen_split = json.load(open(EXP11_DIR / "splits" / "humaneval_split.json", encoding="utf-8"))
    for k in ("A_ids_sha256", "B_ids_sha256", "A_content_sha256", "B_content_sha256"):
        assert split[k] == frozen_split[k], f"HumanEval split SHA-256 mismatch on {k}!"

    pool, pstats = s11.build_pool(probs, 30000, 18612, partB_dir)
    assert pstats["kept"] == 47072 and pstats["exact_dup"] == 11 and pstats["humaneval_13gram"] == 1529, (
        f"Python pool stats drifted from frozen Exp 11: {pstats}"
    )

    texts = [d["text"] for d in pool]
    srcs = np.array([d["src"] for d in pool])
    targets = [p["prompt"] + p["canonical_solution"] for p in A]

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(tokenizer_path)
    ntok = np.array([min(len(x), s11.MAX_TOK_PER_DOC) + 1 for x in tok(texts, add_special_tokens=False)["input_ids"]])
    assert int(ntok.sum()) == 24655941, f"Python pool total tokens {int(ntok.sum())} != frozen 24655941!"
    np.save(f"{partB_dir}/diagnostics/ntok.npy", ntok)

    # Subpool token & document saturation capacity
    subpool_capacity = {}
    for sname in sorted(set(srcs.tolist())):
        m = srcs == sname
        subpool_capacity[sname] = {
            "total_docs": int(m.sum()),
            "total_tokens": int(ntok[m].sum()),
            "median_tok": float(np.median(ntok[m])),
            "mean_tok": float(ntok[m].mean()),
        }
    alpaca_total_docs = subpool_capacity["python_code_instructions_18k_alpaca"]["total_docs"]
    alpaca_total_tokens = subpool_capacity["python_code_instructions_18k_alpaca"]["total_tokens"]

    # 1. zipfit_gzip_l6 (verify exact parity with Exp 11!)
    t0 = time.perf_counter()
    sc_gzip6 = s11.zipfit_scores(texts, targets, "gzip", 6, False, False, workers)
    gzip6_wall = time.perf_counter() - t0
    sel_gzip6, tot_gzip6 = s11.fill_budget(np.argsort(-sc_gzip6, kind="stable"), ntok, budget)
    assert len(sel_gzip6) == 16610 and int(tot_gzip6) == 2000078, (
        f"zipfit_gzip_l6 drifted from Exp 11 (got {len(sel_gzip6)} docs, {tot_gzip6} tok)!"
    )

    # 2. zstd_dict_gain (single-thread CPU)
    sc_zstd, zstd_meta = compute_zstd_dict_gain(texts, targets, dict_size=112640, level=3)
    sel_zstd, tot_zstd = s11.fill_budget(np.argsort(-sc_zstd, kind="stable"), ntok, budget)

    # 3. zstd_dict_lenstrat (100-bin pool-length-stratified)
    sel_zstd_ls, tot_zstd_ls = strat_100(sc_zstd, ntok, budget)

    # 4. zlib_zdict_32k (zip_fit v1.1.0 scoring_mode='zdict', single-thread CPU)
    t0 = time.perf_counter()
    sc_zlib = np.asarray(
        compute_zdict_gain(texts, targets, compress_level=1, max_dict_bytes=32768, filter_empty=False),
        dtype=np.float64,
    )
    zlib_wall = time.perf_counter() - t0
    sel_zlib, tot_zlib = s11.fill_budget(np.argsort(-sc_zlib, kind="stable"), ntok, budget)

    # 5. lz4_block_ncd (zip_fit v1.1.0 headerless lz4_block, parallel + single-thread sample timing)
    sc_lz4b, lz4b_meta = compute_lz4_block_ncd_parallel(texts, targets, workers=workers)
    sel_lz4b, tot_lz4b = s11.fill_budget(np.argsort(-sc_lz4b, kind="stable"), ntok, budget)

    # Save deterministic selections
    det_arms = [
        ("zipfit_gzip_l6", sel_gzip6, tot_gzip6, sc_gzip6, {"wall_s": gzip6_wall, "workers": workers}),
        ("zstd_dict_gain", sel_zstd, tot_zstd, sc_zstd, zstd_meta),
        ("zstd_dict_lenstrat", sel_zstd_ls, tot_zstd_ls, sc_zstd, {"wall_s": zstd_meta["wall_s"], "n_bins": 100}),
        ("zlib_zdict_32k", sel_zlib, tot_zlib, sc_zlib, {"wall_s": zlib_wall, "workers": os.cpu_count() or 1, "dict_bytes": 32768}),
        ("lz4_block_ncd", sel_lz4b, tot_lz4b, sc_lz4b, lz4b_meta),
    ]

    # Stochastic arms: random and zstd_dict_lmr (seeds 42, 43, 44)
    all_sel_ids: Dict[str, List[int]] = {}
    selection_records: Dict[str, dict] = {}

    for sd in SEEDS:
        order_r = np.random.default_rng(sd).permutation(len(texts))
        sr, tr = s11.fill_budget(order_r, ntok, budget)
        rname = f"random_seed{sd}"
        all_sel_ids[rname] = sr
        rec_r = {
            "method": "random",
            "selection_seed": sd,
            "ids": sr,
            "n_docs": len(sr),
            "tokens": int(tr),
            "tok_len": {"mean": float(ntok[sr].mean()), "median": float(np.median(ntok[sr]))},
            "alpaca_doc_frac": float(np.mean(srcs[sr] == "python_code_instructions_18k_alpaca")),
            "alpaca_pool_doc_exhaustion": float(np.sum(srcs[sr] == "python_code_instructions_18k_alpaca") / alpaca_total_docs),
            "alpaca_pool_tok_exhaustion": float(ntok[sr][srcs[sr] == "python_code_instructions_18k_alpaca"].sum() / alpaca_total_tokens),
        }
        json.dump(rec_r, open(f"{partB_dir}/selections/{rname}.json", "w", encoding="utf-8"))
        selection_records[rname] = {k: v for k, v in rec_r.items() if k != "ids"}

        sl, tl = s11.length_matched(sel_zstd, ntok, budget, sd, n_bins=20)
        lname = f"zstd_dict_lmr_seed{sd}"
        all_sel_ids[lname] = sl
        rec_l = {
            "method": "zstd_dict_lmr",
            "selection_seed": sd,
            "ids": sl,
            "n_docs": len(sl),
            "tokens": int(tl),
            "tok_len": {"mean": float(ntok[sl].mean()), "median": float(np.median(ntok[sl]))},
            "ks_vs_zstd_dict_gain": ks_2sample(ntok[sel_zstd], ntok[sl]),
            "alpaca_doc_frac": float(np.mean(srcs[sl] == "python_code_instructions_18k_alpaca")),
            "alpaca_pool_doc_exhaustion": float(np.sum(srcs[sl] == "python_code_instructions_18k_alpaca") / alpaca_total_docs),
            "alpaca_pool_tok_exhaustion": float(ntok[sl][srcs[sl] == "python_code_instructions_18k_alpaca"].sum() / alpaca_total_tokens),
        }
        json.dump(rec_l, open(f"{partB_dir}/selections/{lname}.json", "w", encoding="utf-8"))
        selection_records[lname] = {k: v for k, v in rec_l.items() if k != "ids"}

    rand42_ids = all_sel_ids["random_seed42"]
    zlmr42_ids = all_sel_ids["zstd_dict_lmr_seed42"]

    for name, sel, tot, sc, meta in det_arms:
        all_sel_ids[name] = sel
        alp_mask = srcs[sel] == "python_code_instructions_18k_alpaca"
        rec = {
            "method": name,
            "selection_seed": None,
            "ids": sel,
            "n_docs": len(sel),
            "tokens": int(tot),
            "tok_len": {
                "mean": float(ntok[sel].mean()),
                "median": float(np.median(ntok[sel])),
                "p10": float(np.percentile(ntok[sel], 10)),
                "p90": float(np.percentile(ntok[sel], 90)),
            },
            "ks_vs_random_seed42": ks_2sample(ntok[sel], ntok[rand42_ids]),
            "ks_vs_zstd_dict_lmr_seed42": ks_2sample(ntok[sel], ntok[zlmr42_ids]),
            "alpaca_doc_frac": float(np.mean(alp_mask)),
            "alpaca_selected_docs": int(np.sum(alp_mask)),
            "alpaca_pool_doc_exhaustion": float(np.sum(alp_mask) / alpaca_total_docs),
            "alpaca_pool_tok_exhaustion": float(ntok[sel][alp_mask].sum() / alpaca_total_tokens),
            "spearman_score_vs_ntok_full_pool": float(spearmanr(sc, ntok).correlation),
            "spearman_score_vs_ntok_within_alpaca": float(
                spearmanr(sc[srcs == "python_code_instructions_18k_alpaca"], ntok[srcs == "python_code_instructions_18k_alpaca"]).correlation
            ),
            "spearman_score_vs_ntok_within_codeparrot": float(
                spearmanr(sc[srcs == "codeparrot-clean-valid"], ntok[srcs == "codeparrot-clean-valid"]).correlation
            ),
            "timing_and_meta": meta,
        }
        json.dump(rec, open(f"{partB_dir}/selections/{name}.json", "w", encoding="utf-8"))
        selection_records[name] = {k: v for k, v in rec.items() if k != "ids"}

    jaccard = {}
    for k1, s1_list in all_sel_ids.items():
        s1_set = set(s1_list)
        jaccard[k1] = {
            k2: round(len(s1_set & set(s2_list)) / max(1, len(s1_set | set(s2_list))), 4)
            for k2, s2_list in all_sel_ids.items()
        }

    score_vecs = {
        "zipfit_gzip_l6": sc_gzip6,
        "zstd_dict_gain": sc_zstd,
        "zlib_zdict_32k": sc_zlib,
        "lz4_block_ncd": sc_lz4b,
    }
    score_spearman = {
        k1: {k2: round(float(spearmanr(v1, v2).correlation), 4) for k2, v2 in score_vecs.items()}
        for k1, v1 in score_vecs.items()
    }

    out_summary = {
        "pool_stats": pstats,
        "pool_tokens_total": int(ntok.sum()),
        "subpool_capacity": subpool_capacity,
        "split_hashes": {k: split[k] for k in ("A_ids_sha256", "B_ids_sha256", "A_content_sha256", "B_content_sha256")},
        "selections": selection_records,
        "jaccard_matrix": jaccard,
        "score_spearman_matrix": score_spearman,
    }
    json.dump(out_summary, open(f"{partB_dir}/diagnostics/selection_summary_exp17.json", "w", encoding="utf-8"), indent=2)
    return out_summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp13_out", default="/lfs/skampere3/0/brando9/zipfit_exp13/out")
    ap.add_argument("--exp15_out", default="/lfs/skampere3/0/brando9/zipfit_exp15/out")
    ap.add_argument("--work_dir", default="/dfs/scratch0/brando9/zipfit_exp17")
    ap.add_argument("--tokenizer", default="/dfs/scratch0/brando9/zipfit_exp17/hf_models/Qwen2.5-1.5B")
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--out_json", required=True)
    args = ap.parse_args()

    partC = run_partC_lean4(args.exp13_out, args.exp15_out, workers=args.workers)
    partA_prep = prepare_partA_rejudge_inputs(args.exp13_out, args.exp15_out, f"{args.work_dir}/partA_rejudge")
    partB_prep = prepare_partB_python_selections(f"{args.work_dir}/partB_humaneval", args.tokenizer, workers=args.workers)

    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    combined = {
        "experiment": "17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026",
        "partC_lean4_subpool_and_exact_lmr_audit": partC,
        "partA_rejudge_input_manifest": partA_prep,
        "partB_python_humaneval_selection_audit": partB_prep,
    }
    json.dump(combined, open(args.out_json, "w", encoding="utf-8"), indent=2)
    print(f"[select17_and_partC] Saved combined selection & Part C audit to {args.out_json}", flush=True)


if __name__ == "__main__":
    main()
