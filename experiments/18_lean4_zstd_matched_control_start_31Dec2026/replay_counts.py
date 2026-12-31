"""Slow verification of every reported five-gram loss, using full n-gram counts.

This is a deterministic replay. It does not run significance tests or select
hyperparameters. Run on the original host with --data and --model.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "13_lean4_7b_powered_length_structure_start_13Dec2026"))
from common import strip_header


def direct(documents, scored, vocab):
    """Count every order separately, then evaluate only the requested suffixes."""
    predictions = [1 / vocab] * len(scored)
    for k in range(5):
        numerators = Counter()
        denominators = Counter()
        for doc in documents:
            numerators.update(zip(*(doc[offset:] for offset in range(k+1))))
            if k:
                denominators.update(zip(*(doc[offset:-1] for offset in range(k))))
            else:
                denominators[()] += len(doc)
        for i, seq in enumerate(scored):
            gram = seq[-1-k:]
            predictions[i] = (numerators[gram] + predictions[i]*5) / (denominators[gram[:-1]] + 5)
    return [-math.log(p) for p in predictions]


def replay(data, model):
    from transformers import AutoTokenizer
    results = HERE / "results"
    saved = json.loads((results / "lexical_losses.json").read_text())
    if model.name != saved["revision"]:
        raise ValueError("unexpected model")
    tok = AutoTokenizer.from_pretrained(str(model), local_files_only=True)
    def encode(text):
        return tok.encode(text, add_special_tokens=False)
    def read(name):
        path = data / name
        if f"{sha256(path.read_bytes()).hexdigest()}  {name}" not in (HERE / "PREREG.md").read_text():
            raise ValueError("unexpected data")
        return [json.loads(line) for line in path.read_bytes().splitlines()]
    pool, test = read("pool.jsonl"), read("eval_test.jsonl")
    scored, offsets = [], [0]
    for row in test:
        prompt = encode(row["prompt"])
        reference = encode(strip_header(row["formal"]) + " by sorry\n")
        seq = prompt + reference
        for idx in range(len(prompt), len(seq)):
            scored.append(tuple(seq[idx-4:idx+1]))
        offsets.append(len(scored))
    if any(len(g) != 5 for g in scored) or np.diff(offsets).tolist() != saved["suffix_tokens"]:
        raise ValueError("reference tokenization differs")
    with np.load(results / "ordered_indices.npz", allow_pickle=False) as bundle:
        cache = {}
        baseline = None
        for arm in saved["nats"]:
            docs, strata = [], Counter()
            for i in bundle[arm]:
                if i not in cache:
                    cache[i] = encode(pool[i]["text"])[:1024] + [tok.eos_token_id]
                docs.append(cache[i])
                strata[len(cache[i]), pool[i]["src"]] += 1
            if arm.startswith("exact") or arm == "zstd_dict_gain":
                baseline = strata if baseline is None else baseline
                if strata != baseline:
                    raise ValueError(f"{arm} length and source mismatch")
            nll = direct(docs, scored, len(tok))
            x = [math.fsum(nll[a:b]) / (b-a) for a, b in zip(offsets, offsets[1:])]
            ref = saved["nats"][arm]
            np.testing.assert_allclose(x, ref, rtol=0, atol=1e-12)
            print(arm, len(x), max(abs(a-b) for a,b in zip(x,ref)), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--model", required=True, type=Path)
    args = ap.parse_args()
    replay(args.data, args.model)
