#!/usr/bin/env python3
"""Experiment 17 (Part C2 — Intra-Selection Lexical Diversity, Order-Invariant Whole-Selection
Compression Redundancy, 5-Gram Near-Duplicate Concentration, & Exact Per-Target Coverage Breadth):

Directly tests TMLR #10742 Reviewer 6hRP Weakness W2 ("independent scoring disregards redundancy/
overlap among high-scoring candidates" / potential mode-collapse onto a subset of targets) and
DMLR v2 Section 8 Limitation #5 across existing frozen 2M-token selections on BOTH domains:
1. Frozen 114,656-doc Lean 4 ProofNet# pool (all Exp 13/15 arms + zip_fit v1.1.0 zlib_zdict_32k,
   lz4_block_ncd, and exact 20-bin zstd_dict_lmr against the 185 ProofNet#-valid targets).
2. Frozen 47,072-doc decontaminated Python pool (all Exp 11/17 arms including zstd_dict_gain,
   zstd_dict_lmr, zstd_dict_lenstrat, zlib_zdict_32k, lz4_block_ncd, zipfit_gzip_l6, dsir, bm25,
   and random against the 82 HumanEval-A targets).

Metrics per 2M-BPE-token selection S:
- Rank-order-unbiased fixed-window lexical diversity: Distinct-1, Distinct-3, and Distinct-5 averaged
  across up to 5 disjoint 200,000-lexical-token windows after shuffling S (eliminating both document-
  count bias and score-rank ordering bias), plus total unique 5-grams (stride-2) across all of S.
- Order-invariant whole-selection compression redundancy: concatenated Zstandard (level 3) and gzip
  (level 6) bytes-per-byte ratios averaged over 3 random document permutations (lower ratio = more
  cross-document repetition / template redundancy inside S).
- Pairwise 5-gram bottom-64 sketch near-duplicate concentration across 1,200 sampled selected docs:
  mean & 90th-percentile nearest-neighbor 5-gram Jaccard, plus fraction of docs with >=0.50 and >=0.80.
- Exact per-target 3-gram coverage & nearest-target assignment entropy across ALL |T| targets
  (|T|=185 Lean 4; |T|=82 Python) via inverted index over S: mean & 10th-percentile (worst-decile)
  per-target top-1 and top-5 Jaccard_3 similarity, normalized Shannon entropy H/log|T| of nearest-
  target assignments, effective number of covered targets exp(H), and max single-target share.
"""

from __future__ import annotations

from collections import defaultdict
import argparse
import glob
import gzip
import hashlib
import json
import math
import os
import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Set, Tuple

import numpy as np
import zstandard as zstd

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "experiments" / "11_tmlr_major_revision_phase1_start_29Nov2026"))
sys.path.insert(0, str(REPO_ROOT / "experiments" / "13_lean4_7b_powered_length_structure_start_13Dec2026"))
sys.path.insert(0, str(REPO_ROOT / "experiments" / "15_deconfounded_compression_vs_embedding_knn_start_20Dec2026"))

TOKEN_RE = re.compile(r"\w+|[^\w\s]")


def tokenize_words(s: str) -> List[str]:
    return TOKEN_RE.findall(s)


def distinct_n_shuffled_windows(texts: List[str], window_tokens: int = 200_000, max_windows: int = 5, seed: int = 0) -> dict:
    """Shuffle selected docs first (eliminating score-rank-order bias), then average Distinct-1/3/5
    across disjoint `window_tokens` lexical-token chunks (eliminating document-count bias)."""
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(texts))
    flat: List[str] = []
    all_5grams = set()
    total_toks = 0
    cap = window_tokens * max_windows
    for idx in perm:
        w = tokenize_words(texts[int(idx)])
        total_toks += len(w)
        if len(w) >= 5:
            for j in range(0, len(w) - 4, 2):
                all_5grams.add((w[j], w[j + 1], w[j + 2], w[j + 3], w[j + 4]))
        if len(flat) < cap:
            flat.extend(w[: cap - len(flat)])

    n_chunks = max(1, len(flat) // window_tokens)
    d1s, d3s, d5s = [], [], []
    for c in range(n_chunks):
        chunk = flat[c * window_tokens : (c + 1) * window_tokens]
        if not chunk:
            chunk = flat
        n_eff = len(chunk)
        d1s.append(len(set(chunk)) / max(n_eff, 1))
        d3s.append(len({(chunk[i], chunk[i + 1], chunk[i + 2]) for i in range(max(0, n_eff - 2))}) / max(n_eff - 2, 1))
        d5s.append(
            len({(chunk[i], chunk[i + 1], chunk[i + 2], chunk[i + 3], chunk[i + 4]) for i in range(max(0, n_eff - 4))})
            / max(n_eff - 4, 1)
        )
    return {
        "n_windows_averaged": len(d1s),
        "window_tokens": min(len(flat), window_tokens),
        "total_lexical_tokens": total_toks,
        "distinct_1_at_200k": round(float(np.mean(d1s)), 5),
        "distinct_3_at_200k": round(float(np.mean(d3s)), 5),
        "distinct_5_at_200k": round(float(np.mean(d5s)), 5),
        "total_unique_5grams_stride2": len(all_5grams),
    }


def whole_corpus_compression_ratio(texts: List[str], n_perms: int = 3) -> dict:
    """Average whole-selection zstd-3 and gzip-6 compression ratios across `n_perms` random document
    permutations so score-sorted adjacency never creates artificial sliding-window savings."""
    z_ratios, g_ratios = [], []
    raw_b = 0
    zcomp = zstd.ZstdCompressor(level=3)
    for seed in range(n_perms):
        rng = np.random.default_rng(seed)
        perm = rng.permutation(len(texts))
        joined = "\n".join(texts[int(i)] for i in perm).encode("utf-8")
        raw_b = len(joined)
        z_ratios.append(len(zcomp.compress(joined)) / max(raw_b, 1))
        g_ratios.append(len(gzip.compress(joined, compresslevel=6, mtime=0)) / max(raw_b, 1))
    return {
        "raw_utf8_bytes": raw_b,
        "zstd_l3_ratio_shuffled": round(float(np.mean(z_ratios)), 5),
        "gzip_l6_ratio_shuffled": round(float(np.mean(g_ratios)), 5),
    }


def near_duplicate_5gram_audit(texts: List[str], max_sample: int = 1200, seed: int = 42) -> dict:
    """Sample up to `max_sample` docs from S, represent each by a bottom-64 hashed 5-gram sketch,
    and measure nearest-neighbor Jaccard similarity inside S."""
    rng = np.random.default_rng(seed)
    if len(texts) > max_sample:
        idx = rng.choice(len(texts), size=max_sample, replace=False)
        sub = [texts[int(i)] for i in idx]
    else:
        sub = texts

    sketches = []
    for t in sub:
        w = tokenize_words(t.lower())
        if len(w) < 5:
            hashes = {int.from_bytes(hashlib.blake2b(t.lower().encode("utf-8"), digest_size=8).digest(), "little")}
        else:
            hset = set()
            for j in range(len(w) - 4):
                g = f"{w[j]} {w[j+1]} {w[j+2]} {w[j+3]} {w[j+4]}".encode("utf-8")
                hset.add(int.from_bytes(hashlib.blake2b(g, digest_size=8).digest(), "little"))
            hashes = set(sorted(hset)[:64])
        sketches.append(hashes)

    max_sims = np.zeros(len(sketches), dtype=np.float64)
    for i in range(len(sketches)):
        si = sketches[i]
        if not si:
            continue
        best = 0.0
        for j in range(len(sketches)):
            if i == j or not sketches[j]:
                continue
            inter = len(si & sketches[j])
            if inter == 0:
                continue
            sim = inter / len(si | sketches[j])
            if sim > best:
                best = sim
        max_sims[i] = best

    return {
        "n_sampled_docs": len(sketches),
        "mean_nearest_neighbor_5gram_jaccard": round(float(max_sims.mean()), 5),
        "p90_nearest_neighbor_5gram_jaccard": round(float(np.percentile(max_sims, 90)), 5),
        "near_dup_frac_jaccard_ge_0p50": round(float(np.mean(max_sims >= 0.50)), 5),
        "near_dup_frac_jaccard_ge_0p80": round(float(np.mean(max_sims >= 0.80)), 5),
    }


def prepare_target_3gram_index(targets: List[str]) -> Tuple[List[Set[Tuple[str, str, str]]], Dict[Tuple[str, str, str], List[int]], np.ndarray]:
    t_sets: List[Set[Tuple[str, str, str]]] = []
    inv: Dict[Tuple[str, str, str], List[int]] = defaultdict(list)
    for k, t in enumerate(targets):
        w = tokenize_words(t.lower())
        s = {(w[j], w[j + 1], w[j + 2]) for j in range(max(0, len(w) - 2))}
        if not s and w:
            s = {(w[0], "", "")}
        t_sets.append(s)
        for g in s:
            inv[g].append(k)
    t_sizes = np.array([len(s) for s in t_sets], dtype=np.float64)
    return t_sets, dict(inv), t_sizes


def exact_target_coverage_breadth(
    sub_texts: List[str],
    inv: Dict[Tuple[str, str, str], List[int]],
    t_sizes: np.ndarray,
) -> dict:
    """Exact lexical 3-gram Jaccard target-coverage breadth & nearest-target entropy across ALL |T| targets."""
    m = len(t_sizes)
    # Keep top-5 Jaccard scores per target across all docs x in S
    top5 = np.zeros((m, 5), dtype=np.float64)
    nearest_counts = np.zeros(m, dtype=np.int64)
    matched_docs = 0

    for txt in sub_texts:
        w = tokenize_words(txt.lower())
        if len(w) >= 3:
            s_doc = {(w[j], w[j + 1], w[j + 2]) for j in range(len(w) - 2)}
        elif w:
            s_doc = {(w[0], "", "")}
        else:
            continue
        doc_len = len(s_doc)
        hits: Dict[int, int] = {}
        for g in s_doc:
            tlist = inv.get(g)
            if tlist is not None:
                for k in tlist:
                    hits[k] = hits.get(k, 0) + 1
        if not hits:
            continue
        best_k = -1
        best_j = 0.0
        for k, inter in hits.items():
            union = doc_len + t_sizes[k] - inter
            jac = inter / max(union, 1.0)
            if jac > best_j or (jac == best_j and (best_k < 0 or k < best_k)):
                best_j = jac
                best_k = k
            if jac > top5[k, 0]:
                top5[k, 0] = jac
                top5[k].sort()
        if best_k >= 0 and best_j > 0.0:
            nearest_counts[best_k] += 1
            matched_docs += 1

    top1_per_target = top5[:, -1]
    top5_mean_per_target = top5.mean(axis=1)
    if matched_docs > 0:
        probs = nearest_counts[nearest_counts > 0] / float(matched_docs)
        ent = -float(np.sum(probs * np.log(probs)))
        norm_ent = ent / max(math.log(m), 1e-12)
        eff_targets = math.exp(ent)
        max_share = float(nearest_counts.max() / float(matched_docs))
    else:
        norm_ent, eff_targets, max_share = 0.0, 0.0, 0.0

    return {
        "n_targets": m,
        "mean_target_top1_jaccard3": round(float(top1_per_target.mean()), 5),
        "p10_worst_decile_target_top1_jaccard3": round(float(np.percentile(top1_per_target, 10)), 5),
        "mean_target_top5_jaccard3": round(float(top5_mean_per_target.mean()), 5),
        "p10_worst_decile_target_top5_jaccard3": round(float(np.percentile(top5_mean_per_target, 10)), 5),
        "frac_targets_top1_ge_0p05": round(float(np.mean(top1_per_target >= 0.05)), 5),
        "n_targets_with_nearest_doc": int(np.sum(nearest_counts > 0)),
        "effective_targets_covered_expH": round(float(eff_targets), 2),
        "normalized_target_entropy": round(float(norm_ent), 5),
        "max_single_target_doc_share": round(max_share, 5),
    }


def audit_selections(pool_texts: List[str], targets: List[str], sel_map: Dict[str, List[int]]) -> Dict[str, dict]:
    _, inv, t_sizes = prepare_target_3gram_index(targets)
    out = {}
    for name, ids in sel_map.items():
        sub_texts = [pool_texts[i] for i in ids]
        out[name] = {
            "n_docs": len(ids),
            **distinct_n_shuffled_windows(sub_texts, window_tokens=200_000, max_windows=5, seed=0),
            **whole_corpus_compression_ratio(sub_texts, n_perms=3),
            **near_duplicate_5gram_audit(sub_texts, max_sample=1200, seed=42),
            **exact_target_coverage_breadth(sub_texts, inv, t_sizes),
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp13_out", default="/lfs/skampere3/0/brando9/zipfit_exp13/out")
    ap.add_argument("--exp15_out", default="/lfs/skampere3/0/brando9/zipfit_exp15/out")
    ap.add_argument("--partB_dir", default="/dfs/scratch0/brando9/zipfit_exp17/partB_humaneval")
    ap.add_argument("--out_json", required=True)
    args = ap.parse_args()

    from common import load_jsonl, statement_doc, strip_header
    import select_and_diagnose as s11
    from zip_fit import compute_zdict_gain, compute_zipfit_alignment

    t0 = time.perf_counter()
    print("[Part C2] Auditing intra-selection diversity, redundancy & 185-target coverage on 114,656-doc Lean 4 pool...", flush=True)
    lean_pool = [d["text"] for d in load_jsonl(f"{args.exp13_out}/data/pool.jsonl")]
    lean_valid = load_jsonl(f"{args.exp13_out}/data/target_valid.jsonl")
    lean_targets = [statement_doc(r["nl"], strip_header(r["formal"])) for r in lean_valid]
    lean_ntok = np.load(f"{args.exp13_out}/diagnostics/ntok.npy")

    lean_sels: Dict[str, List[int]] = {}
    for sp in sorted(glob.glob(f"{args.exp15_out}/selections/*.json")):
        name = os.path.basename(sp)[:-5]
        if name.endswith("_seed43") or name.endswith("_seed44"):
            continue
        lean_sels[name] = json.load(open(sp, encoding="utf-8"))["ids"]

    # Include exact 20-bin zstd_dict_lmr_seed42 plus zip_fit v1.1.0 zlib_zdict_32k and lz4_block_ncd on Lean 4!
    lean_sels["zstd_dict_lmr_seed42"] = s11.length_matched(lean_sels["zstd_dict_gain"], lean_ntok, 2_000_000, 42, n_bins=20)[0]
    zlib_lean = np.asarray(
        compute_zdict_gain(lean_pool, lean_targets, compress_level=1, max_dict_bytes=32768, filter_empty=False),
        dtype=np.float64,
    )
    lean_sels["zlib_zdict_32k"] = s11.fill_budget(np.argsort(-zlib_lean, kind="stable"), lean_ntok, 2_000_000)[0]
    lz4b_lean = np.asarray(
        compute_zipfit_alignment(
            lean_pool, lean_targets, compression_algorithm="lz4_block", compress_level=0, max_workers=32, filter_empty=False
        ),
        dtype=np.float64,
    )
    lean_sels["lz4_block_ncd"] = s11.fill_budget(np.argsort(-lz4b_lean, kind="stable"), lean_ntok, 2_000_000)[0]

    lean_audit = audit_selections(lean_pool, lean_targets, lean_sels)

    print("[Part C2] Auditing intra-selection diversity, redundancy & 82-target coverage on 47,072-doc Python pool...", flush=True)
    py_pool = [d["text"] for d in load_jsonl(f"{args.partB_dir}/data/pool.jsonl")]
    he_A = load_jsonl(f"{args.partB_dir}/data/humaneval_A.jsonl")
    py_targets = [p["prompt"] + p["canonical_solution"] for p in he_A]
    py_ntok = np.load(f"{args.partB_dir}/diagnostics/ntok.npy")

    py_sels: Dict[str, List[int]] = {}
    for sp in sorted(glob.glob(f"{args.partB_dir}/selections/*.json")):
        name = os.path.basename(sp)[:-5]
        if name.endswith("_seed43") or name.endswith("_seed44"):
            continue
        py_sels[name] = json.load(open(sp, encoding="utf-8"))["ids"]

    dsir_w = s11.dsir_logweights(py_pool, py_targets)
    g42 = np.random.default_rng(42).gumbel(size=len(py_pool))
    py_sels["dsir_seed42"] = s11.fill_budget(np.argsort(-(dsir_w + g42)), py_ntok, 2_000_000)[0]
    bm25_w = s11.bm25_scores(py_pool, py_targets)
    py_sels["bm25"] = s11.fill_budget(np.argsort(-bm25_w, kind="stable"), py_ntok, 2_000_000)[0]

    py_audit = audit_selections(py_pool, py_targets, py_sels)

    res = {
        "experiment_part": "17_C2_intra_selection_diversity_redundancy_and_target_coverage_audit_6hRP_W2",
        "wall_s": round(time.perf_counter() - t0, 2),
        "lean4_114k_selections_diversity": lean_audit,
        "python_47k_selections_diversity": py_audit,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    json.dump(res, open(args.out_json, "w", encoding="utf-8"), indent=2)
    print(f"[Part C2] Done in {res['wall_s']}s -> {args.out_json}", flush=True)


if __name__ == "__main__":
    main()
