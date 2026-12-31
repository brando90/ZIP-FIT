"""Rebuild the registered Lean controls without touching the historical runs."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "11_tmlr_major_revision_phase1_start_29Nov2026"))
sys.path.insert(0, str(EXP / "13_lean4_7b_powered_length_structure_start_13Dec2026"))
from select_and_diagnose import length_matched
from common import eval_prompt, load_jsonl

SEEDS = (42, 43, 44)
ARMS = ("zstd_dict_gain", *(f"zstd_dict_lmr_seed{s}" for s in SEEDS),
        *(f"exact_seed{s}" for s in SEEDS))
REV = "d149729398750b98c0af14eb82c78cfe92750796"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def write_once(path, obj):
    data = (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"refuse to overwrite different output {path}")
    else:
        with path.open("xb") as f:
            f.write(data)


def exact(ref, lengths, sources, seed):
    cells = defaultdict(list)
    key = list(zip(map(int, lengths), sources))
    need = Counter(key[i] for i in ref)
    for i, cell in enumerate(key):
        if cell in need:
            cells[cell].append(i)
    rng = np.random.default_rng(seed)
    ids = [int(i) for c in sorted(need) for i in rng.permutation(cells[c])[:need[c]]]
    if Counter(key[i] for i in ids) != need:
        raise ValueError("length and source counts changed")
    return ids


def distance(a, b, weighted=False):
    def cdf(v):
        x = np.bincount(v, weights=v if weighted else None, minlength=1026)
        return x.cumsum() / x.sum()
    return float(np.max(np.abs(cdf(a) - cdf(b))))


def prepare(old, lengths_path, out):
    hashes = dict((name, h) for h, name in re.findall(
        r"^([0-9a-f]{64})  (\S+)$", (HERE / "PREREG.md").read_text(), re.M))
    data = old / "data"
    zfile = old / "selections/zstd_dict_gain.json"
    for p in [data / name for name in ("pool.jsonl", "target_valid.jsonl", "eval_test.jsonl")] + [lengths_path, zfile]:
        if sha(p) != hashes[p.name]:
            raise ValueError(f"input mismatch {p}")
    pool, valid, test = [load_jsonl(data / f"{name}.jsonl") for name in ("pool", "target_valid", "eval_test")]
    if [len(pool), len(valid), len(test)] != [114656, 185, 186]:
        raise ValueError("split counts changed")
    if len({p["id"] for p in test}) != len(test) or any(p["prompt"] != eval_prompt(p["nl"]) for p in test):
        raise ValueError("test key or prompt mismatch")
    if not {p["id"] for p in valid}.isdisjoint(p["id"] for p in test):
        raise ValueError("split overlap")
    if any(p["id"] != i for i, p in enumerate(pool)):
        raise ValueError("pool row alignment")
    src = [row["src"] for row in pool]
    lengths = np.load(lengths_path, allow_pickle=False)
    ref = json.loads(zfile.read_text())["ids"]
    prior = json.loads(next(EXP.glob("17_*/results/partC_lean4_and_python_selection_audit.json")).read_text())
    audit = prior["partC_lean4_subpool_and_exact_lmr_audit"]["exact_zstd_dict_lmr_audit"]["exact_20bin_zstd_dict_lmr"]
    dest = out / "selections"
    dest.mkdir(parents=True, exist_ok=True)
    if not (out / "data").exists():
        (out / "data").symlink_to(data.resolve(), target_is_directory=True)
    if (out / "data").resolve() != data.resolve():
        raise ValueError("wrong output data")
    records = {}
    for name in ARMS:
        method, _, label = name.partition("_seed")
        seed = int(label) if label else None
        if method == "zstd_dict_gain":
            ids = ref
        elif method == "exact":
            ids = exact(ref, lengths, src, seed)
        else:
            ids, _ = length_matched(ref, lengths, 2_000_000, seed, n_bins=20)
        if len(set(ids)) != len(ids) or min(ids) < 0 or max(ids) >= len(pool):
            raise ValueError(name)
        n, tokens = len(ids), int(lengths[ids].sum())
        ks = distance(lengths[ref], lengths[ids])
        common = len(set(ids).intersection(ref))
        if method == "zstd_dict_lmr":
            a = audit[f"seed{seed}"]
            if (a["n_docs"], a["tokens"]) != (n, tokens) or abs(a["ks_vs_zstd_dict_gain"] - ks) > 1e-12:
                raise ValueError("Part C1 mismatch")
            if abs(a["jaccard_vs_zstd_dict_gain"] - common / (n + len(ref) - common)) > 1e-12:
                raise ValueError("overlap mismatch")
        destfile = dest / f"{name}.json"
        write_once(destfile, dict(method=method, selection_seed=seed, ids=ids, tokens=tokens, n_docs=n))
        records[name] = dict(n_docs=n, tokens=tokens, sha256=sha(destfile), common=common,
                             source_counts=Counter(src[i] for i in ids), ks=ks,
                             ks_tokens=distance(lengths[ref], lengths[ids], True))
    write_once(out / "selection_audit.json", records)
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp15-out", required=True, type=Path)
    ap.add_argument("--lengths", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    prepare(a.exp15_out, a.lengths, a.out)
