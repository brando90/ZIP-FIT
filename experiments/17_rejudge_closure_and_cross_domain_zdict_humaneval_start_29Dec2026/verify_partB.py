"""Check the recovered Experiment 17B receipt offline, without generating samples."""
import hashlib
import json
from pathlib import Path

import numpy as np

from aggregate17 import holm_adjust, paired_boot, two_level_seed_problem_boot, single_arm_boot_ci

HERE = Path(__file__).resolve().parent
SPLIT = HERE.parent / "11_tmlr_major_revision_phase1_start_29Nov2026/splits/humaneval_split.json"
RECEIPT = HERE / "results/partB_humaneval_dictionary_stress_test.json"
SHA256 = "6bb17d6951462d67996d239234602a9de2ad6e072a7f8747ee7e0285a18b0f49"
PAIRS = [
    ("zstd_dict_gain", "zstd_dict_lmr"),
    ("zstd_dict_lenstrat", "random"),
    ("zstd_dict_gain", "zipfit_gzip_l6"),
    ("zlib_zdict_32k", "zipfit_gzip_l6"),
    ("lz4_block_ncd", "zipfit_gzip_l6"),
]


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so verification is enabled.")
    assert hashlib.sha256(RECEIPT.read_bytes()).hexdigest() == SHA256
    record = json.loads(RECEIPT.read_text())
    split = json.loads(SPLIT.read_text())
    offline = record["offline_per_problem_matrices"]
    assert offline["task_ids"] == split["B_eval_ids"]
    assert len(set(offline["task_ids"])) == 82
    assert len(set(split["A_target_ids"])) == 82
    assert not set(offline["task_ids"]).intersection(split["A_target_ids"])
    assert offline["seeds"] == [42, 43, 44]
    assert record["n_cells_verified"] == 24 and record["n_heldout_problems"] == 82
    assert record["trained_tokens_per_finetuned_cell"] == 122 * 4 * 4 * 1024
    assert set(record["arms"]) == {arm for pair in PAIRS for arm in pair} | {"base"}

    # The export rounds to six decimals. Recover the original estimator's
    # float operations before counting bootstrap ties at exactly zero.
    from math import comb
    mats = {}
    for arm, row in record["arms"].items():
        rates = np.array(offline["arms_pass_at_1"][arm])
        assert rates.shape == (3, 82)
        counts = np.rint(20 * rates).astype(int)
        assert np.all((0 <= counts) & (counts <= 20))
        np.testing.assert_allclose(rates, counts / 20, atol=1e-12, rtol=0)
        mat = np.array([[1 - float(np.prod(1 - 1 / np.arange(21 - c, 21)))
                         for c in seed] for seed in counts])
        np.testing.assert_allclose(mat.mean(1), row["pass_at_1_per_seed"], atol=1e-12, rtol=0)
        np.testing.assert_allclose(mat.mean(), row["pass_at_1_mean"], atol=1e-12, rtol=0)
        np.testing.assert_allclose(single_arm_boot_ci(mat.mean(0)), row["pass_at_1_ci95"])
        p10 = np.array([[1 - comb(20 - c, 10) / comb(20, 10) for c in seed] for seed in counts])
        np.testing.assert_allclose(p10, offline["arms_pass_at_10"][arm], atol=5.01e-7, rtol=0)
        np.testing.assert_allclose(p10.mean(), row["pass_at_10_mean"])
        mats[arm] = mat

    primary = record["primary5_contrasts"]
    assert [(c["A"], c["B"]) for c in primary] == PAIRS
    raw = []
    for i, c in enumerate(primary, start=1):
        assert c["hypothesis_id"] == f"H17B-{i}"
        a, b = mats[c["A"]], mats[c["B"]]
        diff = a.mean(0) - b.mean(0)
        boot = paired_boot(diff)
        assert boot["n_boot"] == 50000
        for key, value in boot.items():
            np.testing.assert_allclose(value, c["pass_at_1"][key], atol=1e-12, rtol=0)
        raw.append(boot["p_two_sided_phipson_smyth"])
        for key, value in two_level_seed_problem_boot(a, b).items():
            np.testing.assert_allclose(value, c["pass_at_1_two_level_seed_x_problem"][key],
                                       atol=1e-12, rtol=0)
        np.testing.assert_allclose(a.mean(1) - b.mean(1), c["pass_at_1_seed_deltas"], atol=1e-12)
    for c, adj in zip(primary, holm_adjust(raw)):
        p = c["pass_at_1"]
        assert abs(adj - p["holm_primary5_phipson_smyth"]) < 1e-12
        assert all(d < 0 for d in c["pass_at_1_seed_deltas"])
        if adj < .05:
            assert p["ci95"][1] < 0 and c["verdict"] == "REFUTED_NEGATIVE"
        else:
            assert c["verdict"] == "NOT_SUPPORTED_NULL" and p["tost_equiv_2p0pp"]
        print(c["hypothesis_id"], f'{100*p["delta"]:+.2f} pp, Holm p={adj:.5f}', c["verdict"])
    print("Verified 24 cells, 82 held-out problems, 39,360 samples and 5 primary contrasts.")


if __name__ == "__main__":
    main()
