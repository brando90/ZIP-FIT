"""Replay both registered lexical tests from the committed problem losses."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from prepare import ARMS, HERE, REV, sha
from stats18 import lexical_report

R = HERE / "results"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify():
    for digest, path in [
        ("006ae0b5f1aa497dccce5da15478d32ab2da3dee736cd6c8c9afa9b729b4c339", HERE / "PREREG.md"),
        ("81488ad5ce1d11c49f5171f581410d986fc07673b16a4c35a798cd8623a8e550", R / "lexical_losses.json"),
        ("94f38fda2db2f31ceec401ea84f40cb6d75cbd8baa2b1cc4022182162e1effe6", R / "lexical_report.json"),
        ("c7846e21dc7f07f4b92439559e51e3cc21f400c00a3bc45efb51bec11a2eebab", R / "selection_audit.json"),
    ]:
        check(sha(path) == digest, f"unexpected bytes in {path}")
    selections, data, result = [json.loads((R / (name + ".json")).read_text())
                                for name in ("selection_audit", "lexical_losses", "lexical_report")]
    check(sha(R / "selection_audit.json") == data["selection_sha256"], "unlinked controls")
    check(data["revision"] == REV and data["vocab"] == 151665, "wrong tokenizer")
    n = data["suffix_tokens"]
    check(len(n) == 186 and min(n) > 0 and sum(n) == 13883, "wrong problem or token count")
    check(set(ARMS) == set(selections) == set(data["nats"]), "wrong arms")
    with np.load(R / "ordered_indices.npz", allow_pickle=False) as indices:
        check(set(indices.files) == set(ARMS), "wrong selection keys")
        for arm in ARMS:
            ids = indices[arm].tolist()
            method, _, label = arm.partition("_seed")
            meta = selections[arm]
            check(len(ids) == len(set(ids)) == meta["n_docs"] and
                  min(ids) >= 0 and max(ids) < 114656, "invalid pool indices")
            check(len(set(ids).intersection(indices[ARMS[0]])) == meta["common"], "overlap")
            record = dict(ids=ids, n_docs=len(ids), method=method, tokens=meta["tokens"],
                          selection_seed=int(label) if label else None)
            raw = json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
            check(sha256(raw.encode()).hexdigest() == meta["sha256"], "order or membership")
    ref = selections[ARMS[0]]
    for arm in ARMS[1:]:
        s = selections[arm]
        check(sum(s["source_counts"].values()) == s["n_docs"], arm)
        if arm.startswith("exact"):
            check(all(s[k] == ref[k] for k in ("n_docs", "tokens", "ks", "ks_tokens", "source_counts")), arm)
        else:
            check(0.0078 <= s["ks"] <= 0.00811 and 0.0042 <= s["ks_tokens"] <= 0.00443, arm)
    replay = lexical_report([data["nats"][arm] for arm in ARMS])
    def compare(x, y):
        if isinstance(x, dict):
            check(x.keys() == y.keys(), "report fields")
            for k in x:
                compare(x[k], y[k])
        elif isinstance(x, bool):
            check(x is y, "decision")
        else:
            np.testing.assert_allclose(x, y, rtol=0, atol=1e-12)
    compare(replay, result)
    for key, wins, mean, lo, hi in [("20bin", 148, .252, .205, .301), ("exact", 146, .239, .190, .288)]:
        a = replay["comparisons"][key]
        check(a["wins"] == wins and a["ties"] == 0 and a["losses"] == 186-wins, key)
        check([round(z, 3) for z in [a["delta"], *a["ci95"]]] == [mean, lo, hi], key)
        check(a["holm"] == 2/50001 and a["supported"], key)
    print("PASS: 7 lexical fits x 186 problems, 13,883 suffix tokens per fit, both Holm contrasts.")
    print("This replay does not evaluate neural faithfulness.")


if __name__ == "__main__":
    verify()
