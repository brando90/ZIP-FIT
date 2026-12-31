#!/usr/bin/env python3
"""Replay H18 only after both trees contain every training, generation and verdict record.

Run neural.py --exp15-out OLD/out --out NEW/out --output h18.json.
NEW must retain the byte prefixes of OLD's 512-token judge and compiler caches.
Only records reached from the six registered cells or their controls enter counts.
All rates and differences are fractions. No prompts, generations or replies are exported.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "13_lean4_7b_powered_length_structure_start_13Dec2026"))
from common import eval_prompt, extract_statement, strip_header
from judge import jkey
from lean_check import key as ckey

GAIN, MATCH = "zstd_dict_gain", "zstd_dict_lmr"
SEEDS = (42, 43, 44)
N, K = 186, 16
TEST_HASH = "284026407ec6356a17eec2da7145861e8599baf2f0e760a866256f9a482164fd"
GAIN_HASH = "e2c0788fdea8b03477d501897df4cda745da40bd061c7013302706c5c2261294"
MODEL_REV = "d149729398750b98c0af14eb82c78cfe92750796"
JUDGE_REV = "6a9e13bd6fc8f0983b9b99948120bc37f49c13e9"
SETTINGS = dict(budget_tokens=2_000_000, seq=1024, bs=4, ga=4, steps=122,
                trained_tokens=1_998_848, lr=2e-4, lora_r=64)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_history(old, manifest=HERE / "exp15.sha256"):
    """Reject edits to the comparator, including a changed prefix in both trees."""
    for line in manifest.read_text().splitlines():
        expected, name = line.split("  ", 1)
        require(sha256((old / name).read_bytes()).hexdigest() == expected,
                f"modified Experiment 15 input: {name}")


def unique_object(pairs):
    record = dict(pairs)
    require(len(pairs) == len(record), "duplicate JSON field")
    return record


def load(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def check_fields(record, **expected):
    for name, value in expected.items():
        require(type(record.get(name)) is type(value) and record[name] == value,
                f"wrong or missing {name}")


def cache(old, new, path):
    original = (old / path).read_bytes()
    combined = (new / path).read_bytes()
    require(original.endswith(b"\n") and combined.endswith(b"\n"), f"incomplete {path}")
    require(combined.startswith(original), f"modified historical prefix of {path}")
    rows = {}
    historical = set()
    for raw, is_old in [(original, True), (combined[len(original):], False)]:
        for line in raw.splitlines():
            r = load(line)
            key = r["key"]
            require(re.fullmatch("[0-9a-f]{64}", key) and key not in rows,
                    f"malformed or duplicate key in {path}")
            if is_old:
                historical.add(key)
            if path.startswith("lean/"):
                rc = r["rc"]
                require(type(r["ok"]) is bool and
                        (rc == "timeout" or (type(rc) is int and rc in (0, 1))) and
                        (not r["ok"] or rc == 0), "invalid compiler record")
            else:
                require(type(r["parsed"]) is bool and type(r["faithful"]) is bool and
                        (r["parsed"] or not r["faithful"]), "invalid judge verdict")
            rows[key] = r
    return rows, historical


def control_keys(problems):
    # Reconstruct the keys in Experiment 13 judge.py. Gold takes precedence if
    # a generation is identical to a control. The cache contains unrelated arms.
    ids = [p["id"] for p in problems]
    gold = [strip_header(p["formal"]) + " by sorry" for p in problems]
    controls = {}
    for i, pid in enumerate(ids):
        controls[jkey(pid, gold[i])] = (pid, "control_gold")
        controls[jkey(pid, "MISMATCH\0" + gold[(i + 1) % N])] = (pid, "control_mismatch")
        for a, b in (("≤", "<"), ("<", "≤"), ("≥", ">"), (">", "≥"), ("∀", "∃"),
                     ("∃", "∀"), ("≠", "="), ("∧", "∨")):
            if a in gold[i]:
                controls[jkey(pid, "CORRUPT\0" + gold[i].replace(a, b, 1))] = (pid, "control_corrupt")
                break
    return controls


def read_cell(root, method, seed):
    name = f"{method}_seed{seed}"
    run = root / "runs" / name
    filename = f"{method if method == GAIN else name}.json"
    raw = (root / "selections" / filename).read_bytes()
    sel = load(raw)
    check_fields(sel, method=method, selection_seed=None if method == GAIN else seed)
    require(type(sel["tokens"]) is int and type(sel["n_docs"]) is int and
            len(set(sel["ids"])) == len(sel["ids"]) == sel["n_docs"] > 0 and
            all(type(i) is int and 0 <= i < 114656 for i in sel["ids"]) and
            2_000_000 <= sel["tokens"] <= 2_001_024, "bad selection")
    digest = sha256(raw).hexdigest()
    if method == GAIN:
        require(digest == GAIN_HASH, "wrong historical selection")
    else:
        audit = load((root / "selection_audit.json").read_bytes())[name]
        check_fields(audit, sha256=digest, tokens=sel["tokens"], n_docs=sel["n_docs"])
    meta = load((run / "train_meta.json").read_bytes())["meta"]
    check_fields(meta, method=method, seed=seed, selection_file=filename,
                 n_docs=sel["n_docs"], selected_tokens=sel["tokens"], **SETTINGS)
    model = meta["model"]
    require(model == "Qwen/Qwen2.5-7B" or
            (Path(model).is_absolute() and Path(model).name == MODEL_REV), "wrong model")
    require(type(meta["final_train_loss"]) in (float, int) and
            math.isfinite(meta["final_train_loss"]) and meta["final_train_loss"] >= 0,
            "invalid training loss")
    data = (run / "generations.json").read_bytes()
    g = load(data)
    check_fields(g, method=method, seed=seed, n=K, temperature=0.8)
    return g["problems"], {"selection_sha256": digest, "generations_sha256": sha256(data).hexdigest(),
                           "gpu": meta["gpu"], "final_train_loss": meta["final_train_loss"]}


def aggregate(old, new):
    test = (old / "data/eval_test.jsonl").read_bytes()
    require(sha256(test).hexdigest() == TEST_HASH and (new / "data/eval_test.jsonl").read_bytes() == test,
            "wrong evaluation split")
    problems = [load(row) for row in test.splitlines()]
    ids = [p["id"] for p in problems]
    require(len(ids) == len(set(ids)) == N and
            all(eval_prompt(p["nl"]) == p["prompt"] for p in problems), "bad test panel")
    comp, comp_old = cache(old, new, "lean/compile_cache.jsonl")
    judge, judge_old = cache(old, new, "judge/judge_cache.jsonl")
    controls = control_keys(problems)
    for key, (pid, kind) in controls.items():
        require(key in judge_old, "missing historical judge control")
        check_fields(judge[key], id=pid, kind=kind)
    rates = {}
    for group in ("gold", "mismatch", "corrupt"):
        rows = [judge[k] for k, (_, kind) in controls.items() if kind == "control_" + group]
        require(rows, f"no {group} controls")
        accepted = sum(row["faithful"] for row in rows)
        rates[group] = dict(accepted=accepted, total=len(rows), rate=accepted / len(rows),
                            unparsed=sum(not row["parsed"] for row in rows))

    # Include greedy candidates for judge coverage as in judge.py. Only stochastic
    # samples contribute to the primary outcome, compilation rate and adverse bound.
    seen = set(controls)
    imbalance = Counter()
    cells = {}
    counts = np.zeros((2, 3, N, 2), dtype=int)  # arm, seed, problem, compiled/faithful
    for arm, (method, root) in enumerate(((GAIN, old), (MATCH, new))):
        report = load((root / "judge/controls.json").read_bytes())
        require(Path(report["judge_model"]).name == JUDGE_REV, "wrong judge checkpoint")
        check_fields(report, n_corrupt=rates["corrupt"]["total"])
        for group, info in rates.items():
            check_fields(report, **{group + "_faithful_rate": info["rate"]})
        arm_seen = set(controls)
        for s, seed in enumerate(SEEDS):
            records, metadata = read_cell(root, method, seed)
            require([rec["id"] for rec in records] == ids, "missing, duplicate or misordered problem")
            for i, (p, rec) in enumerate(zip(problems, records)):
                require(isinstance(rec["samples"], list) and len(rec["samples"]) == K,
                        "incomplete sample list")
                for pos, item in enumerate([rec["greedy"], *rec["samples"]]):
                    statement, valid = extract_statement(item["raw"])
                    check_fields(item, stmt=statement, ok_shape=valid)
                    if not valid:
                        continue
                    ck = ckey(p["header"], statement)
                    require(ck in (comp_old if arm == 0 else comp), "missing compiler row")
                    if not comp[ck]["ok"]:
                        continue
                    key = jkey(p["id"], statement)
                    require(key in (judge_old if arm == 0 else judge), "missing judge row")
                    row = judge[key]
                    if key not in controls:
                        check_fields(row, id=p["id"], kind="candidate")
                    arm_seen.add(key)
                    if pos:
                        counts[arm, s, i, 0] += 1
                        counts[arm, s, i, 1] += int(row["faithful"])
                        if not row["parsed"]:
                            imbalance[key] += 1 if arm == 0 else -1
            cells[f"{method}_seed{seed}"] = {
                **metadata, "compiled": int(counts[arm, s, :, 0].sum()),
                "faithful": int(counts[arm, s, :, 1].sum()), "samples": N * K,
            }

        if method == MATCH:
            # Unlike the multi-arm historical tree, the new run is exclusively
            # these three cells. A stale control report must fail closed.
            check_fields(report, n_items=len(arm_seen),
                         unparsed=sum(not judge[k]["parsed"] for k in arm_seen))
        seen.update(arm_seen)
    from stats18 import paired  # inference only after all six cells and controls pass validation
    faithful = counts[:, :, :, 1]
    diff = faithful[0] - faithful[1]
    per_seed = (diff.mean(axis=1) / K).tolist()
    test_result = paired(diff.mean(axis=0) / K)
    total = len(SEEDS) * N * K
    # Each missing key receives a single binary value across both arms and all seeds.
    # Set it to one exactly when it favors the comparator more than the treatment.
    adverse = (int(diff.sum()) + sum(min(0, x) for x in imbalance.values())) / total
    unparsed = sum(not judge[k]["parsed"] for k in seen)
    relative = int(diff.sum()) / max(float(faithful[1].sum()), 0.05 * total)
    gates = dict(lower_positive=test_result["ci95"][0] > 0, significant=test_result["p"] < 0.05,
                 all_seeds=all(d > 0 for d in per_seed), margin=int(diff.sum()) >= 0.015 * total,
                 relative=relative >= 0.25, gold=rates["gold"]["rate"] >= 0.95,
                 mismatch=rates["mismatch"]["rate"] <= 0.05, corrupt=rates["corrupt"]["rate"] <= 0.05,
                 parse=unparsed / len(seen) < 0.02, adverse=adverse > 0)
    return {
        "status": "SUPPORTED" if all(gates.values()) else "INCONCLUSIVE", "gates": gates,
        "contrast": GAIN + " minus " + MATCH, "unit": "fraction", "test": test_result,
        "relative_gain": relative, "seed_deltas": per_seed, "adverse_delta": adverse,
        "judge_controls": rates, "unique_judge_keys": len(seen), "unparsed": unparsed,
        "unparsed_fraction": unparsed / len(seen), "samples_per_arm": total, "cells": cells,
        "test_sha256": TEST_HASH, "seeds": list(SEEDS),
        "arms": {method: {"compile_rate": float(counts[a, :, :, 0].sum() / total),
                          "faithful_rate": float(faithful[a].sum() / total),
                          "compiled_counts_by_seed_problem": counts[a, :, :, 0].tolist(),
                          "faithful_counts_by_seed_problem": faithful[a].tolist()}
                 for a, method in enumerate((GAIN, MATCH))},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exp15-out", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    verify_history(args.exp15_out)
    require((args.out / "selection_audit.json").read_bytes() ==
            (HERE / "results/selection_audit.json").read_bytes(), "modified selection audit")
    result = aggregate(args.exp15_out, args.out)
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    with args.output.open("x", encoding="utf-8") as f:
        f.write(payload)
    print(result["status"], args.output)
