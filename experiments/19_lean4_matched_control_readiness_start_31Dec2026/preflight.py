#!/usr/bin/env python3
"""Verify published H18 receipts and optionally check an authorized staging directory."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE = "14384014cd0975487f8e07c03c0ccd4d5f662859"
EXP12 = "12_lean4_autoformalization_length_control_start_02Dec2026"
EXP16 = "16_package_parity_and_exp15_sensitivity_audit_start_28Dec2026"
EXP17 = "17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026"
EXP18 = "18_lean4_zstd_matched_control_start_31Dec2026"
SEEDS = (42, 43, 44)
N_PROBLEMS = 186
POOL_DOCS = 114_656


def require(condition, message):
    if not condition:
        raise ValueError(message)


def published(experiment, path):
    return subprocess.check_output(
        ["git", "show", f"{SOURCE}:experiments/{experiment}/{path}"], cwd=ROOT
    )


def receipt(experiment, path):
    return json.loads(published(experiment, path))


def verify_ids(ids, expected_digest):
    require(len(ids) == N_PROBLEMS and all(type(i) is str and i and "\n" not in i for i in ids)
            and len(set(ids)) == N_PROBLEMS, "expected 186 distinct problem IDs")
    digest = sha256("\n".join(ids).encode()).hexdigest()
    require(digest == expected_digest, "problem identity or order changed")
    return digest


def verify_selections(audit, prior, indices):
    reference = indices["zstd_dict_gain"]
    report = {}
    for seed in SEEDS:
        name = f"zstd_dict_lmr_seed{seed}"
        selected = audit[name]
        ids = indices[name].tolist()
        count, tokens = selected["n_docs"], selected["tokens"]
        require(len(ids) == len(set(ids)) == count and
                all(type(i) is int and 0 <= i < POOL_DOCS for i in ids), "invalid pool IDs")
        encoded = json.dumps(
            dict(ids=ids, method="zstd_dict_lmr", selection_seed=seed, n_docs=count, tokens=tokens),
            sort_keys=True, separators=(",", ":"),
        ) + "\n"
        require(sha256(encoded.encode()).hexdigest() == selected["sha256"],
                f"selection identity or order changed for seed {seed}")
        earlier = prior[f"seed{seed}"]
        require((count, tokens) == (earlier["n_docs"], earlier["tokens"]) and
                abs(selected["ks"] - earlier["ks_vs_zstd_dict_gain"]) < 1e-12,
                f"20-bin receipt mismatch for seed {seed}")
        overlap = len(set(ids).intersection(reference))
        require(overlap == selected["common"] and
                abs(overlap / (count + len(reference) - overlap) -
                    earlier["jaccard_vs_zstd_dict_gain"]) < 1e-12,
                f"20-bin overlap mismatch for seed {seed}")
        blocks, tail = divmod(tokens, 1024)
        scheduled = 122 * 4 * 4
        require(2_000_000 <= tokens <= 2_001_024 and blocks >= scheduled,
                f"insufficient or out-of-budget packing for seed {seed}")
        report[seed] = dict(documents=count, selected_tokens=tokens, full_blocks=blocks,
                            tail_tokens=tail, scheduled_blocks=scheduled, length_ks=selected["ks"])
    return report


def verify_receipts():
    split = receipt(EXP12, "results/splits/proofnet_split.json")
    ids = receipt(EXP16, "results/exp13_15_per_arm_problem_matrices.json")["problem_ids"]
    digest = verify_ids(ids, split["eval_ids_sha256"])
    audit = receipt(EXP18, "results/selection_audit.json")
    earlier = receipt(EXP17, "results/partC_lean4_and_python_selection_audit.json")
    prior = earlier["partC_lean4_subpool_and_exact_lmr_audit"]["exact_zstd_dict_lmr_audit"]
    with np.load(BytesIO(published(EXP18, "results/ordered_indices.npz")), allow_pickle=False) as indices:
        selections = verify_selections(audit, prior["exact_20bin_zstd_dict_lmr"], indices)

    controller, *checks, closed = published(EXP18, "results/gpu_window_utc.txt").decode().splitlines()
    require(len(checks) == 13 and all(
        re.fullmatch(r"\S+ free candidates \[\] min used MiB \d+", line) for line in checks
    ), "unexpected device-window receipt")
    require(re.fullmatch(r"closed (\S+) unlaunched \[42, 43, 44\]", closed),
            "device receipt does not end with all seeds unlaunched")
    closure = receipt(EXP16, "results/exp13_15_statistical_and_zdict_closure.json")
    judge = closure["candidate_and_unparsed_diagnostics"]["deduplicated_judge_cache_population"]
    return ids, dict(
        source=SOURCE, packing="derived from dated selection receipts",
        controls=selections, problems=len(ids), ordered_ids_sha256=digest,
        dated_device_window=dict(controller=controller, closed_utc=closed.split()[1],
                                 eligible_checks=0, total_checks=len(checks), unlaunched=SEEDS),
        historical_exp15_judge=dict(unparsed=judge["exp15_unparsed_unique_items"],
                                    unique=judge["exp15_unique_judge_items_incl_controls_and_greedy"]),
        h18_judgment_coverage="unchecked; registered scorer gate after all three matched cells",
    )


def verify_cell_panels(old, ids, read_cell):
    for seed in SEEDS:
        records, _ = read_cell(old, "zstd_dict_gain", seed)
        require([row["id"] for row in records] == ids,
                f"archived comparator seed {seed}: missing, duplicate or misordered problem IDs")


def verify_archived_panel(old, ids):
    # The authorized host already has the registered sources and pinned input tree.
    sys.path.insert(0, str(ROOT / "experiments" / EXP18))
    from neural import TEST_HASH, load, verify_history, read_cell

    raw = (old / "data/eval_test.jsonl").read_bytes()
    require(sha256(raw).hexdigest() == TEST_HASH, "frozen evaluation file mismatch")
    require([load(line)["id"] for line in raw.splitlines()] == ids,
            "frozen evaluation file does not match published problem IDs in order")
    verify_history(old)
    verify_cell_panels(old, ids, read_cell)


def verify_fresh_directory(path):
    info = path.lstat()
    require(path.is_absolute() and stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
            and stat.S_IMODE(info.st_mode) == 0o700 and os.access(path, os.W_OK | os.X_OK),
            "run directory must be an absolute, writable, owner-only (0700) directory")
    require(next(path.iterdir(), None) is None, "run directory must be empty")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exp15-out", type=Path, help="authorized frozen comparator tree")
    parser.add_argument("--fresh-dir", type=Path, help="existing empty private run directory")
    args = parser.parse_args()
    try:
        ids, report = verify_receipts()
        report["current_archived_panel"] = "unchecked"
        report["current_run_directory"] = "unchecked"
        report["current_device_and_queue"] = "unchecked; coordinator gate"
        report["current_token_streams"] = "unchecked; registered run18.sh check gate"
        if args.exp15_out is not None:
            verify_archived_panel(args.exp15_out, ids)
            report["current_archived_panel"] = "verified"
        if args.fresh_dir is not None:
            verify_fresh_directory(args.fresh_dir)
            report["current_run_directory"] = "verified"
    except (OSError, ValueError, KeyError, TypeError, ImportError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Preflight blocked: {exc}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
