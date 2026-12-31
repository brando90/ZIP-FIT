#!/usr/bin/env python3
"""Validate a frozen Experiment 17A snapshot or replay the released metadata.

Export requires both cluster files. Without arguments, verify the committed
sanitized checkpoint. Never infer a verdict from a missing parse. No final
control or downstream analysis is performed here.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np

from aggregate17 import binary_agreement_metrics

ROOT = Path(__file__).resolve().parent / "results"
ITEMS_HASH = "74f5c1473f54c7e25c9c0385e8a658fafa8a29513b38e187fc8b563b7a46f8e7"
IDENTITY = ("key", "id", "role", "kind", "in_exp13", "orig_parsed", "orig_faithful")
PUBLIC = IDENTITY + ("input_tokens", "output_tokens", "exceeded_512_tokens",
                     "finish_reason", "parsed", "faithful", "faithful_last_match",
                     "verdict_match_count")
STRATA = Counter({("candidate", True): 30, ("candidate", False): 30,
                  ("control_gold", True): 20, ("control_mismatch", False): 20,
                  ("control_corrupt", False): 20})


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read_rows(data):
    require(data.endswith(b"\n"), "empty or unfinished record")
    rows = [json.loads(line) for line in data.splitlines()]
    keys = [r["key"] for r in rows]
    require(all(re.fullmatch("[a-f0-9]{64}", k) for k in keys), "invalid key")
    require(len(set(keys)) == len(keys), "duplicate key")
    return rows


def validate(rows):
    for r in rows:
        require(set(r) == set(PUBLIC), "unexpected columns")
        require(r["role"] in {"parity_120", "unparsed_434"}, "unknown role")
        require(r["orig_parsed"] == (r["role"] == "parity_120"), "wrong stratum")
        require(0 < r["input_tokens"] and 0 < r["output_tokens"] <= 2048, "token count")
        require(r["exceeded_512_tokens"] == (r["output_tokens"] > 512), "length flag")
        require(r["finish_reason"] in ("eos", "length", "stop"), "finish reason")
        require(r["finish_reason"] != "length" or r["output_tokens"] == 2048, "cap")
        require(r["parsed"] == (r["verdict_match_count"] > 0), "parse flag")
        require(r["verdict_match_count"] > 1 or r["faithful"] == r["faithful_last_match"],
                "parser mismatch")
    parity = [r for r in rows if r["role"] == "parity_120"]
    rest = [r for r in rows if r["role"] == "unparsed_434"]
    require(len(rest) <= 434, "too many reruns")
    require(Counter((r["kind"], r["orig_faithful"]) for r in parity) == STRATA,
            "need all 120 preregistered parity items")
    summary = {"parity_parsed": sum(r["parsed"] for r in parity),
               "previously_unparsed_records": len(rest),
               "previously_unparsed_remaining": 434 - len(rest),
               "first_last_differences": sum(r["faithful"] != r["faithful_last_match"]
                                              for r in rows),
               "total": len(rows)}
    if summary["parity_parsed"] == 120:
        ref = np.array([int(r["orig_faithful"]) for r in parity])
        for field in ("faithful", "faithful_last_match"):
            stats = binary_agreement_metrics(ref, np.array([int(r[field]) for r in parity]))
            stats["matches"] = stats["tp"] + stats["tn"]
            summary[field] = stats
        primary = summary["faithful"]
        summary["G17A_parity_PASS"] = (primary["matches"] >= 114 and
                                       primary["cohen_kappa"] >= 0.90)
    else:
        # The denominator stays 120. An absent verdict cannot count as
        # agreement or supply a binary kappa, so never certify that gate.
        summary["G17A_parity_PASS"] = False
    return summary


def export(items_path, raw_path, dest):
    items_data, raw = items_path.read_bytes(), raw_path.read_bytes()
    require(sha256(items_data).hexdigest() == ITEMS_HASH, "wrong frozen input")
    items = {r["key"]: r for r in read_rows(items_data)}
    require(len(items) == 554, "wrong input count")
    rows = []
    for r in read_rows(raw):
        require(all(items[r["key"]][k] == r[k] for k in IDENTITY), "wrong input join")
        rows.append({k: r[k] for k in PUBLIC})
    summary = validate(rows)
    data = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()
    receipt = {"items_sha256": ITEMS_HASH, "raw_sha256": sha256(raw).hexdigest(),
               "public_sha256": sha256(data).hexdigest(), "summary": summary}
    dest.mkdir(exist_ok=True, parents=True)
    (dest / "partA_metadata.jsonl").write_bytes(data)
    (dest / "partA_checkpoint.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")


def verify(dest):
    data = (dest / "partA_metadata.jsonl").read_bytes()
    receipt = json.loads((dest / "partA_checkpoint.json").read_text())
    require(receipt["items_sha256"] == ITEMS_HASH, "input identity")
    require(receipt["public_sha256"] == sha256(data).hexdigest(), "metadata digest")
    summary = validate(read_rows(data))
    for field, value in summary.items():
        saved = receipt["summary"][field]
        if isinstance(value, dict):
            require(saved.keys() == value.keys(), "metric list")
            for k, v in value.items():
                np.testing.assert_allclose(saved[k], v, rtol=0, atol=1e-12)
        else:
            require(value == saved, field)
    require(summary.keys() == receipt["summary"].keys(), "summary fields")
    print(f'17A verified {summary["total"]}/554. Parity pass = {summary["G17A_parity_PASS"]}. '
          f'Remaining reruns = {summary["previously_unparsed_remaining"]}/434.')


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--export", nargs=2, type=Path, metavar=("ITEMS", "OUTPUTS"))
    ap.add_argument("--dest", type=Path, default=ROOT)
    args = ap.parse_args()
    if args.export:
        export(*args.export, args.dest)
    verify(args.dest)
