#!/usr/bin/env python3
"""Experiment 16 (Part A): Deterministic local audit of zip_fit v1.1.0 package parity,
empty-string guard, headerless lz4_block, O(N) zdict gain, and O(N) memory scaling."""

from __future__ import annotations

import gzip
import json
import platform
import sys
import time
import tracemalloc
import zlib
from pathlib import Path
from typing import Dict, List

import lz4.block
import lz4.frame
import numpy as np
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import zip_fit
from zip_fit import ZIPFIT, build_target_zdict, compute_zdict_gain, compute_zipfit_alignment

EXP10_SCRIPT = ROOT / "experiments/10_dmlr_submission_v2_start_29Nov2026/run_cpu_mechanics_study.py"
OUT_DIR = Path(__file__).resolve().parent / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _load_exp10_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location("exp10_mechanics", EXP10_SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def legacy_unfiltered_gzip1_score(candidate: str, targets: List[str]) -> float:
    """Reproduce v1.0.8/1.0.9 unguarded NCD similarity formula on empty strings."""
    cb = len(gzip.compress(candidate.encode("utf-8"), compresslevel=1))
    sims = []
    for t in targets:
        ct = len(gzip.compress(t.encode("utf-8"), compresslevel=1))
        cbt = len(gzip.compress((candidate + t).encode("utf-8"), compresslevel=1))
        ncd = (cbt - min(cb, ct)) / max(cb, ct)
        sims.append(1.0 - ncd)
    return float(np.mean(sims))


def main() -> None:
    t_start = time.perf_counter()
    exp10 = _load_exp10_module()

    pn_valid = exp10.load_proofnet_split(ROOT / "data/split_data/proofnet/valid.jsonl", "formal_statement")
    pn_test = exp10.load_proofnet_split(ROOT / "data/split_data/proofnet/test.jsonl", "formal_statement")
    prose_all = exp10.build_distinct_english_prose(210)
    prose_186 = prose_all[:186]

    matched_cands = list(pn_test) + list(prose_186)
    matched_labels = np.array([1] * len(pn_test) + [0] * len(prose_186))

    long_pn_30 = exp10.make_distinct_concats(pn_test, m=15, count=30)
    long_prose_30 = exp10.make_distinct_concats(prose_186, m=15, count=30)
    mixed_cands = list(pn_test[:30]) + list(long_pn_30) + list(prose_186) + list(long_prose_30)
    mixed_labels = np.array([1] * 60 + [0] * (len(prose_186) + 30))

    # 1. Exact numerical parity between zip_fit v1.1.0 public API and Exp 10 reference functions
    ref_map = {
        "gzip": exp10.ncd_mean_scores(mixed_cands, pn_valid, exp10.comp_gzip(1, raw=False)),
        "lz4": exp10.ncd_mean_scores(mixed_cands, pn_valid, exp10.comp_lz4(0, block=False)),
        "lz4_block": exp10.ncd_mean_scores(mixed_cands, pn_valid, exp10.comp_lz4(0, block=True)),
        "zdict": exp10.zdict_gain_scores(mixed_cands, pn_valid, level=1, max_dict_bytes=32768),
    }
    ref_matched_map = {
        "gzip": exp10.ncd_mean_scores(matched_cands, pn_valid, exp10.comp_gzip(1, raw=False)),
        "lz4": exp10.ncd_mean_scores(matched_cands, pn_valid, exp10.comp_lz4(0, block=False)),
        "lz4_block": exp10.ncd_mean_scores(matched_cands, pn_valid, exp10.comp_lz4(0, block=True)),
        "zdict": exp10.zdict_gain_scores(matched_cands, pn_valid, level=1, max_dict_bytes=32768),
    }

    parity_results: Dict[str, Dict[str, float]] = {}
    for mode_key in ("gzip", "lz4", "lz4_block", "zdict"):
        t0 = time.perf_counter()
        if mode_key == "zdict":
            zf = ZIPFIT(None, None, k=len(mixed_cands), scoring_mode="zdict", max_workers=1)
            zf_matched = ZIPFIT(None, None, k=len(matched_cands), scoring_mode="zdict", max_workers=1)
        else:
            zf = ZIPFIT(
                None,
                None,
                k=len(mixed_cands),
                compression_algorithm=mode_key,
                max_workers=1,
            )
            zf_matched = ZIPFIT(
                None,
                None,
                k=len(matched_cands),
                compression_algorithm=mode_key,
                max_workers=1,
            )
        ranked_mixed = zf._rank_with_indices(mixed_cands, pn_valid)
        dt_mixed_ms = (time.perf_counter() - t0) * 1000.0
        pkg_scores = np.zeros(len(mixed_cands), dtype=np.float64)
        for idx, _txt, sc in ranked_mixed:
            pkg_scores[idx] = sc

        ranked_matched = zf_matched._rank_with_indices(matched_cands, pn_valid)
        pkg_matched = np.zeros(len(matched_cands), dtype=np.float64)
        for idx, _txt, sc in ranked_matched:
            pkg_matched[idx] = sc

        max_abs_diff = float(np.max(np.abs(pkg_scores - ref_map[mode_key])))
        max_abs_diff_matched = float(np.max(np.abs(pkg_matched - ref_matched_map[mode_key])))
        assert max_abs_diff < 1e-12, f"Mixed parity mismatch for {mode_key}: {max_abs_diff}"
        assert max_abs_diff_matched < 1e-12, f"Matched parity mismatch for {mode_key}: {max_abs_diff_matched}"

        order = np.argsort(-pkg_scores, kind="mergesort")
        parity_results[mode_key] = {
            "n_matched_items": len(matched_cands),
            "n_mixed_items": len(mixed_cands),
            "max_abs_diff_vs_exp10_ref": max_abs_diff,
            "max_abs_diff_matched_vs_exp10_ref": max_abs_diff_matched,
            "matched_auroc": float(roc_auc_score(matched_labels, pkg_matched)),
            "mixed_auroc": float(roc_auc_score(mixed_labels, pkg_scores)),
            "mixed_precision_at_30": float(mixed_labels[order[:30]].mean()),
            "mixed_precision_at_60": float(mixed_labels[order[:60]].mean()),
            "long_pn_mean": float(pkg_scores[30:60].mean()),
            "short_prose_mean": float(pkg_scores[60 : 60 + len(prose_186)].mean()),
            "single_thread_mixed_ms": round(dt_mixed_ms, 2),
        }

    # 2. Empty-string contamination audit on ProofNet targets
    legacy_empty_vs_hello = legacy_unfiltered_gzip1_score("", ["hello"])
    legacy_empty_vs_pn_valid = legacy_unfiltered_gzip1_score("", pn_valid)
    long_pn_gzip_scores = ref_map["gzip"][30:60]
    frac_long_pn_beaten_by_empty = float(np.mean(legacy_empty_vs_pn_valid > long_pn_gzip_scores))

    polluted_pool = ["", "   ", "\n\t"] * 20 + list(long_pn_30)
    zf_guarded = ZIPFIT(None, None, k=30, compression_algorithm="gzip", max_workers=1)
    selected_guarded = zf_guarded.rank_sequences_by_alignment(polluted_pool, pn_valid)
    zf_unfiltered = ZIPFIT(
        None, None, k=len(polluted_pool), compression_algorithm="gzip", filter_empty=False, max_workers=1
    )
    scores_unfiltered = dict(zf_unfiltered.rank_sequences_by_alignment(["", long_pn_30[0]], pn_valid))

    empty_audit = {
        "legacy_gzip1_empty_vs_hello": round(legacy_empty_vs_hello, 6),
        "legacy_gzip1_empty_vs_proofnet_valid185": round(legacy_empty_vs_pn_valid, 6),
        "long_proofnet_30_gzip1_mean": round(float(long_pn_gzip_scores.mean()), 6),
        "long_proofnet_30_gzip1_max": round(float(long_pn_gzip_scores.max()), 6),
        "fraction_long_proofnet_beaten_by_legacy_empty": frac_long_pn_beaten_by_empty,
        "v1_1_0_alignment_empty_vs_hello": compute_zipfit_alignment([""], ["hello"], compression_algorithm="gzip"),
        "v1_1_0_alignment_empty_vs_pn_valid": compute_zipfit_alignment([""], pn_valid, compression_algorithm="gzip"),
        "v1_1_0_filter_empty_true_blank_selected_count": sum(not t.strip() for t, _ in selected_guarded),
        "v1_1_0_filter_empty_false_empty_score": scores_unfiltered[""],
    }

    # 3. O(N) vs O(N * n) Python heap memory benchmark (N = 2,000 candidates x n = 185 targets = 370,000 pairs)
    scale_pool = [f"{mixed_cands[i % len(mixed_cands)]} // idx={i}" for i in range(2000)]

    # Measure legacy defaultdict(list) memory footprint for 2,000 x 185 floats
    from collections import defaultdict

    tracemalloc.start()
    legacy_store = defaultdict(list)
    for i in range(2000):
        for j in range(185):
            legacy_store[i].append(0.25 + 1e-6 * j)
    _legacy_cur, legacy_peak_bytes = tracemalloc.get_traced_memory()
    del legacy_store
    tracemalloc.stop()

    # Measure v1.1.0 rank_sequences_by_alignment memory footprint (lz4_block & zdict)
    tracemalloc.start()
    t_lz4b = time.perf_counter()
    zf_scale_ncd = ZIPFIT(None, None, k=50, compression_algorithm="lz4_block", max_workers=1)
    _top_ncd = zf_scale_ncd.rank_sequences_by_alignment(scale_pool, pn_valid)
    lz4b_scale_ms = (time.perf_counter() - t_lz4b) * 1000.0
    _ncd_cur, ncd_peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracemalloc.start()
    t_zd = time.perf_counter()
    zf_scale_zd = ZIPFIT(None, None, k=50, scoring_mode="zdict", max_workers=1)
    _top_zd = zf_scale_zd.rank_sequences_by_alignment(scale_pool, pn_valid)
    zdict_scale_ms = (time.perf_counter() - t_zd) * 1000.0
    _zd_cur, zdict_peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    memory_and_scaling = {
        "n_candidates": len(scale_pool),
        "n_targets": len(pn_valid),
        "n_pairs": len(scale_pool) * len(pn_valid),
        "legacy_defaultdict_list_peak_mib": round(legacy_peak_bytes / (1024 * 1024), 3),
        "v1_1_0_ncd_lz4_block_peak_mib": round(ncd_peak_bytes / (1024 * 1024), 3),
        "v1_1_0_zdict_peak_mib": round(zdict_peak_bytes / (1024 * 1024), 3),
        "peak_memory_reduction_ratio_ncd": round(legacy_peak_bytes / max(1, ncd_peak_bytes), 2),
        "v1_1_0_lz4_block_single_thread_ms": round(lz4b_scale_ms, 2),
        "v1_1_0_zdict_single_thread_ms": round(zdict_scale_ms, 2),
        "zdict_speedup_over_lz4_block_at_2000x185": round(lz4b_scale_ms / max(1e-6, zdict_scale_ms), 2),
        "target_zdict_byte_len": len(build_target_zdict(pn_valid)),
    }

    report = {
        "zip_fit_version": zip_fit.__version__,
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "zlib_version": zlib.ZLIB_VERSION,
        "total_audit_sec": round(time.perf_counter() - t_start, 3),
        "parity_vs_exp10": parity_results,
        "empty_string_guard_audit": empty_audit,
        "memory_and_scaling_2000x185": memory_and_scaling,
    }
    out_file = OUT_DIR / "local_package_parity_and_memory.json"
    out_file.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
