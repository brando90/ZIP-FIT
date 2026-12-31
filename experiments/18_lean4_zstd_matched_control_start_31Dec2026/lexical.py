"""Fixed interpolated five-gram probe. No neural outputs are read."""
import argparse
from importlib.metadata import version
import json
import math
from pathlib import Path
from prepare import ARMS, REV, load_jsonl, prepare, sha, write_once
from common import strip_header
from stats18 import lexical_report


def events(prompt, suffix):
    seq = tuple(prompt) + tuple(suffix)
    for i in range(len(prompt), len(seq)):
        yield seq[max(0, i-4):i], seq[i]


def fit_score(docs, queries, vocab):
    # Materialize only queried counts. Denominators count ALL training
    # continuations of these histories, including end-of-text.
    histories = {}
    for query in queries:
        for h, token in query:
            for k in range(len(h)+1):
                histories.setdefault(h[len(h)-k:], [0, {}])[1][token] = 0
    for doc in docs:
        seq = tuple(doc)
        for i, token in enumerate(seq):
            for start in range(max(0, i-4), i+1):
                row = histories.get(seq[start:i])
                if row is not None:
                    row[0] += 1
                    if token in row[1]:
                        row[1][token] += 1
    losses = []
    for query in queries:
        nll = 0.
        for h, token in query:
            p = 1. / vocab
            for k in range(len(h)+1):
                total, counts = histories[h[len(h)-k:]]
                p = (counts[token] + 5*p) / (total + 5)
            nll -= math.log(p)
        losses.append(nll / len(query))
    return losses


def evaluate(out, model):
    from transformers import AutoTokenizer
    if model.name != REV:
        raise ValueError("unexpected tokenizer revision")
    tok = AutoTokenizer.from_pretrained(str(model), local_files_only=True)
    audit = json.loads((out / "selection_audit.json").read_text())
    ids = {}
    for arm in ARMS:
        path = out / "selections" / (arm + ".json")
        if sha(path) != audit[arm]["sha256"]:
            raise ValueError(f"unverified selection {arm}")
        ids[arm] = json.loads(path.read_text())["ids"]
    pool = load_jsonl(out / "data/pool.jsonl")
    test = load_jsonl(out / "data/eval_test.jsonl")
    selected = sorted(set().union(*ids.values()))
    docs = {}
    for i in range(0, len(selected), 512):
        ix = selected[i:i+512]
        seqs = tok([pool[j]["text"] for j in ix], add_special_tokens=False)["input_ids"]
        for j, seq in zip(ix, seqs, strict=True):
            docs[j] = seq[:1024] + [tok.eos_token_id]
    queries = []
    for problem in test:
        prefix = tok(problem["prompt"], add_special_tokens=False)["input_ids"]
        suffix = tok(strip_header(problem["formal"]) + " by sorry\n", add_special_tokens=False)["input_ids"]
        queries.append(list(events(prefix, suffix)))
    results = {}
    for arm in ARMS:
        if sum(len(docs[i]) for i in ids[arm]) != audit[arm]["tokens"]:
            raise ValueError(f"tokenizer mismatch in {arm}")
        results[arm] = fit_score((docs[i] for i in ids[arm]), queries, len(tok))
        print(f"{arm}: {len(results[arm])} problems", flush=True)
    data = dict(revision=REV, vocab=len(tok), suffix_tokens=list(map(len, queries)),
                selection_sha256=sha(out / "selection_audit.json"), nats=results,
                versions={p:version(p) for p in ("transformers", "tokenizers", "numpy")})
    write_once(out / "lexical_losses.json", data)
    report = lexical_report([results[arm] for arm in ARMS])
    write_once(out / "lexical_report.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for name in ("exp15-out", "lengths", "model", "out"):
        ap.add_argument("--" + name, required=True, type=Path)
    args = ap.parse_args()
    prepare(args.exp15_out, args.lengths, args.out)
    evaluate(args.out, args.model)
