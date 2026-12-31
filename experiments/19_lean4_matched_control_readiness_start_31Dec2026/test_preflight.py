"""Receipt and synthetic checks for the offline prerequisite."""

import json
from pathlib import Path
import sys

import numpy as np
import pytest

import preflight as p

sys.path.insert(0, str(p.ROOT / "experiments" / p.EXP18))
import neural as h
from test_neural import item, lines, panel
from train_and_eval import build_blocks


def test_published_receipts():
    ids, report = p.verify_receipts()
    assert len(ids) == 186
    assert list(report["controls"]) == [42, 43, 44]
    assert [c["tail_tokens"] for c in report["controls"].values()] == [167, 181, 188]
    assert all((c["full_blocks"], c["scheduled_blocks"]) == (1953, 1952)
               for c in report["controls"].values())
    assert report["dated_device_window"]["eligible_checks"] == 0
    assert report["dated_device_window"]["total_checks"] == 13
    assert report["h18_judgment_coverage"].startswith("unchecked")


def test_registered_packer_caps_each_document_and_drops_only_incomplete_tail():
    class SyntheticTokenizer:
        eos_token_id = 99

        def __call__(self, texts, *, add_special_tokens):
            assert texts == ["first", "second", "third"]
            assert add_special_tokens is False
            return {"input_ids": [[1] * 1024 + [42, 43], [2] * 1022, [3]]}

    blocks = build_blocks(SyntheticTokenizer(), ["first", "second", "third"])
    np.testing.assert_array_equal(blocks, [[1] * 1024, [99] + [2] * 1022 + [99]])


@pytest.mark.parametrize("fault", ["reorder", "duplicate", "short", "foreign"])
def test_archived_cell_checks_exact_order_on_every_seed(fault):
    ids = [f"synthetic-{i}" for i in range(186)]
    changed = ids.copy()
    if fault == "reorder":
        changed[0], changed[1] = changed[1], changed[0]
    elif fault == "duplicate":
        changed[0] = changed[1]
    elif fault == "short":
        changed.pop()
    else:
        changed[-1] = "foreign"

    def read_cell(root, method, seed):
        assert root == Path("synthetic") and method == h.GAIN
        return [{"id": pid} for pid in (changed if seed == 44 else ids)], {}

    with pytest.raises(ValueError, match="seed 44"):
        p.verify_cell_panels(Path("synthetic"), ids, read_cell)


def test_archived_cell_checks_registered_seed_metadata(panel, monkeypatch):
    old, _ = panel
    ids = [str(i) for i in range(186)]
    checked = []
    monkeypatch.setattr(h, "verify_history", checked.append)
    p.verify_archived_panel(old, ids)
    assert checked == [old]
    path = old / "runs/zstd_dict_gain_seed43/generations.json"
    cell = json.loads(path.read_bytes())
    path.write_text(json.dumps({**cell, "seed": 42}))
    with pytest.raises(ValueError, match="wrong or missing seed"):
        p.verify_archived_panel(old, ids)


@pytest.mark.parametrize("fault", [None, "mode", "symlink", "stale"])
def test_fresh_directory_is_private_and_empty(tmp_path, fault):
    run = tmp_path / "run"
    run.mkdir(mode=0o700)
    if fault is None:
        p.verify_fresh_directory(run)
        assert not list(run.iterdir())
        return
    if fault == "mode":
        run.chmod(0o755)
    elif fault == "symlink":
        link = tmp_path / "alias"
        link.symlink_to(run, target_is_directory=True)
        run = link
    else:
        (run / "existing").touch()
    with pytest.raises(ValueError, match="owner-only|empty"):
        p.verify_fresh_directory(run)


@pytest.mark.parametrize("unparsed, passes", [(18, True), (19, False)])
def test_registered_unique_unparsed_gate_at_two_percent(panel, unparsed, passes):
    old, new = panel
    extra = item("theorem synthetic_extra : True := by trivial")
    gen = new / "runs/zstd_dict_lmr_seed42/generations.json"
    cell = json.loads(gen.read_bytes())
    extra_judge = []
    for i, problem in enumerate(cell["problems"][:19]):
        problem["samples"][-1] = extra
        pid = problem["id"]
        extra_judge.append(dict(key=h.jkey(pid, extra["stmt"]), id=pid, kind="candidate",
                                parsed=i >= unparsed - 1, faithful=False))
    gen.write_text(json.dumps(cell))
    # Add these fixtures only to the new cache, preserving the historical prefix.
    comp = new / "lean/compile_cache.jsonl"
    judge = new / "judge/judge_cache.jsonl"
    comp.write_bytes(comp.read_bytes() + lines([dict(key=h.ckey("import Sample\n", extra["stmt"]),
                                                    ok=True, rc=0)]))
    judge.write_bytes(judge.read_bytes() + lines(extra_judge))
    controls = new / "judge/controls.json"
    report = json.loads(controls.read_bytes())
    controls.write_text(json.dumps({**report, "n_items": 950, "unparsed": unparsed}))
    result = h.aggregate(old, new)
    assert result["unique_judge_keys"] == 950 and result["unparsed"] == unparsed
    assert result["gates"]["parse"] is passes
    assert result["status"] == ("SUPPORTED" if passes else "INCONCLUSIVE")
