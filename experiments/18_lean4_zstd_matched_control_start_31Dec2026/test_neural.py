"""Synthetic end-to-end checks. No model files, benchmark data or cluster access."""
from hashlib import sha256
import json

import pytest

import neural as h
import stats18


def lines(rows):
    return b"".join((json.dumps(row) + "\n").encode() for row in rows)


def item(raw):
    statement, valid = h.extract_statement(raw)
    return dict(raw=raw, stmt=statement, ok_shape=valid)


@pytest.fixture
def panel(tmp_path, monkeypatch):
    old, new = tmp_path / "old", tmp_path / "new"
    problems = [dict(id=str(i), header="import Sample\n", nl=f"test {i}",
                     prompt=h.eval_prompt(f"test {i}"), formal=f"theorem x{i} : 1 ≤ 2 := by sorry")
                for i in range(h.N)]
    test = lines(problems)
    monkeypatch.setattr(h, "TEST_HASH", sha256(test).hexdigest())

    valid, unknown, timeout, greedy = [item(f"theorem {label} : True := by trivial")
                                       for label in ("ok", "missing", "timeout", "greedy")]
    compile_rows = [dict(key=h.ckey(problems[0]["header"], it["stmt"]),
                         ok=it != timeout, rc="timeout" if it == timeout else 0)
                    for it in (valid, unknown, timeout, greedy)]
    controls = [dict(key=k, id=pid, kind=kind, parsed=True, faithful=kind == "control_gold")
                for k, (pid, kind) in h.control_keys(problems).items()]
    judge_rows = controls + [
        dict(key=h.jkey(p["id"], it["stmt"]), id=p["id"], kind="candidate",
             parsed=it != unknown, faithful=it == valid)
        for p in problems for it in (valid, greedy, unknown) if it != unknown or p["id"] == "0"
    ]
    # This unrelated warm row must not contribute to the judge-failure denominator.
    judge_rows.append(dict(key="a" * 64, id="0", kind="candidate", parsed=False, faithful=False))
    report = dict(judge_model="/snapshot/" + h.JUDGE_REV, gold_faithful_rate=1.0,
                  n_corrupt=h.N, n_items=5 * h.N + 1, unparsed=1,
                  mismatch_faithful_rate=0.0, corrupt_faithful_rate=0.0)
    for root, method in ((old, h.GAIN), (new, h.MATCH)):
        for name in ["data", "lean", "judge", "runs", "selections"]:
            (root / name).mkdir(parents=True)
        (root / "data/eval_test.jsonl").write_bytes(test)
        (root / "lean/compile_cache.jsonl").write_bytes(lines(compile_rows))
        (root / "judge/judge_cache.jsonl").write_bytes(lines(judge_rows))
        (root / "judge/controls.json").write_text(json.dumps(report))
        records = []
        for i, p in enumerate(problems):
            samples = [valid] * (2 if method == h.GAIN else 1) + [timeout]
            if i == 0:
                samples += [unknown] * (1 if method == h.GAIN else 2)
            samples += [item("")] * (h.K - len(samples))
            records.append(dict(id=p["id"], greedy=greedy, samples=samples))
        audit = {}
        for seed in h.SEEDS:
            name = f"{method}_seed{seed}"
            run = root / "runs" / name
            run.mkdir()
            filename = f"{method if method == h.GAIN else name}.json"
            sel = dict(method=method, selection_seed=None if method == h.GAIN else seed,
                       n_docs=2000, tokens=2_000_000, ids=list(range(2000)))
            data = json.dumps(sel).encode()
            (root / "selections" / filename).write_bytes(data)
            digest = sha256(data).hexdigest()
            if method == h.GAIN:
                monkeypatch.setattr(h, "GAIN_HASH", digest)
            audit[name] = dict(sha256=digest, tokens=sel["tokens"], n_docs=sel["n_docs"])
            meta = dict(method=method, seed=seed, selection_file=filename, model="Qwen/Qwen2.5-7B",
                        n_docs=sel["n_docs"], selected_tokens=sel["tokens"], final_train_loss=0.5,
                        gpu="synthetic", **h.SETTINGS)
            (run / "train_meta.json").write_text(json.dumps(dict(meta=meta)))
            obj = dict(method=method, seed=seed, temperature=0.8, n=h.K, problems=records)
            (run / "generations.json").write_text(json.dumps(obj))
        (root / "selection_audit.json").write_text(json.dumps(audit))
    return old, new


def test_shared_unknown_and_zero_scores(panel):
    result = h.aggregate(*panel)
    assert result["status"] == "SUPPORTED"
    assert result["samples_per_arm"] == 8928
    assert result["unique_judge_keys"] == 5 * h.N + 1 and result["unparsed"] == 1
    assert result["judge_controls"]["gold"]["accepted"] == h.N
    assert result["test"]["ci95"] == [1/16, 1/16]
    assert result["seed_deltas"] == [1/16] * 3
    assert result["arms"][h.GAIN]["compile_rate"] == (h.N * 2 + 1) / (16 * h.N)
    # One common missing key occurs three times in gain and six in match.
    assert result["adverse_delta"] == (3 * h.N - 3) / 8928
    assert "theorem" not in json.dumps(result)


def test_failed_parse_gate(panel):
    for root in panel:
        cache = root / "judge/judge_cache.jsonl"
        rows = [json.loads(line) for line in cache.read_bytes().splitlines()]
        for row in rows:
            if row["kind"] == "candidate" and not row["faithful"]:
                row["parsed"] = False
        cache.write_bytes(lines(rows))
        report = root / "judge/controls.json"
        report.write_text(json.dumps({**json.loads(report.read_text()), "unparsed": h.N + 1}))
    result = h.aggregate(*panel)
    assert result["test"]["delta"] > 0 and result["status"] == "INCONCLUSIVE"
    assert not result["gates"]["parse"]


@pytest.mark.parametrize("fault", ["short", "duplicate_id", "wrong_shape", "wrong_seed",
                                   "wrong_model", "duplicate_cache", "bad_prefix", "no_control",
                                   "no_compile", "no_verdict", "string_flag", "missing_file",
                                   "stale_report", "bad_train_tokens", "wrong_judge"])
def test_corruption_stops_before_inference(panel, fault, monkeypatch):
    monkeypatch.setattr(stats18, "paired", lambda _: pytest.fail("inference on corrupt input"))
    _, new = panel
    run = new / "runs" / f"{h.MATCH}_seed42"
    gen = run / "generations.json"
    obj = json.loads(gen.read_text())
    first = obj["problems"][0]
    cache = new / "judge/judge_cache.jsonl"
    if fault == "short":
        first["samples"].pop()
    elif fault == "duplicate_id":
        first["id"] = "1"
    elif fault == "wrong_shape":
        first["samples"][0]["ok_shape"] = False
    elif fault == "wrong_seed":
        obj["seed"] = 44
    elif fault == "wrong_model":
        meta = run / "train_meta.json"
        meta.write_text(meta.read_text().replace("Qwen2.5-7B", "Qwen2.5-1.5B"))
    elif fault == "duplicate_cache":
        cache.write_bytes(cache.read_bytes() + cache.read_bytes().splitlines(keepends=True)[0])
    elif fault == "bad_prefix":
        cache.write_bytes(cache.read_bytes().replace(b"true", b"false", 1))
    elif fault == "no_control":
        for root in panel:
            path = root / "judge/judge_cache.jsonl"
            path.write_bytes(path.read_bytes().split(b"\n", 1)[1])
    elif fault == "no_compile":
        for root in panel:
            path = root / "lean/compile_cache.jsonl"
            path.write_bytes(path.read_bytes().split(b"\n", 1)[1])
    elif fault == "no_verdict":
        for root in panel:
            path = root / "judge/judge_cache.jsonl"
            rows = [json.loads(line) for line in path.read_bytes().splitlines()]
            rows.pop(3 * h.N)
            path.write_bytes(lines(rows))
    elif fault == "string_flag":
        for root in panel:
            path = root / "judge/judge_cache.jsonl"
            path.write_bytes(path.read_bytes().replace(b"true", b'"true"', 1))
    elif fault == "stale_report":
        report = new / "judge/controls.json"
        report.write_text(json.dumps({**json.loads(report.read_text()), "unparsed": 0}))
    elif fault == "bad_train_tokens":
        meta = run / "train_meta.json"
        meta.write_text(meta.read_text().replace("1998848", "1000000"))
    elif fault == "wrong_judge":
        report = new / "judge/controls.json"
        report.write_text(report.read_text().replace(h.JUDGE_REV, "wrong-model"))
    elif fault == "missing_file":
        (run / "train_meta.json").unlink()
    gen.write_text(json.dumps(obj))
    with pytest.raises((ValueError, FileNotFoundError)):
        h.aggregate(*panel)


def test_historical_manifest_detects_synchronized_edits(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    for root in (old, new):
        (root / "lean").mkdir(parents=True)
    path = "lean/compile_cache.jsonl"
    original = lines([dict(key="b" * 64, ok=True, rc=0)])
    manifest = tmp_path / "history.sha256"
    manifest.write_text(f"{sha256(original).hexdigest()}  {path}\n")
    (old / path).write_bytes(original)
    h.verify_history(old, manifest)
    for root in (old, new):
        (root / path).write_bytes(lines([dict(key="b" * 64, ok=False, rc=1)]))
    h.cache(old, new, path)  # The two files still agree.
    with pytest.raises(ValueError, match="modified Experiment 15 input"):
        h.verify_history(old, manifest)
