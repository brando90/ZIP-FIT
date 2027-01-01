"""Reanalyze the published Experiment 18 lexical receipts from local Git blobs."""

from bisect import bisect_left
from hashlib import sha256
import json
from math import fsum, isclose, isfinite
from pathlib import Path
from random import Random
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "98bcbe5960e7bf80e74a8bfadde08029a559f594"
RECEIPTS = "experiments/18_lean4_zstd_matched_control_start_31Dec2026/results"
DIGESTS = {
    "lexical_losses.json": "81488ad5ce1d11c49f5171f581410d986fc07673b16a4c35a798cd8623a8e550",
    "lexical_report.json": "94f38fda2db2f31ceec401ea84f40cb6d75cbd8baa2b1cc4022182162e1effe6",
}
N_PROBLEMS = 186
N_TOKENS = 13883
TREATMENT = "zstd_dict_gain"
SEEDS = (42, 43, 44)
CONTROLS = {"20bin": "zstd_dict_lmr", "exact": "exact"}
ARMS = {TREATMENT} | {
    f"{prefix}_seed{seed}" for prefix in CONTROLS.values() for seed in SEEDS
}
BOOT_DRAWS = 50_000
BOOT_SEED = 20261231
ESTIMANDS = ("equal_problem", "suffix_token_weighted")


def read_receipt(name):
    raw = subprocess.check_output(
        ["git", "--no-lazy-fetch", "show", f"{SOURCE}:{RECEIPTS}/{name}"], cwd=ROOT
    )
    if sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Wrong published receipt digest for {name}")
    return json.loads(raw)


def validate(data):
    lengths, losses = data["suffix_tokens"], data["nats"]
    if (len(lengths) != N_PROBLEMS
            or any(type(n) is not int or n <= 0 for n in lengths)
            or sum(lengths) != N_TOKENS):
        raise ValueError("Expected all 186 positive suffix lengths and 13,883 tokens")
    if set(losses) != ARMS:
        raise ValueError("Expected the fixed Zstandard fit and all six control fits")
    for arm, values in losses.items():
        if len(values) != N_PROBLEMS or any(
            type(x) not in (int, float) or not isfinite(x) or x < 0 for x in values
        ):
            raise ValueError(f"Expected 186 finite nonnegative losses for {arm}")
    return lengths, losses


def mean(values):
    return fsum(values) / len(values)


def means(values, lengths):
    if not lengths:
        return dict.fromkeys(ESTIMANDS)
    return {
        "equal_problem": mean(values),
        "suffix_token_weighted": fsum(x * n for x, n in zip(values, lengths, strict=True))
        / sum(lengths),
    }


def signs(gains):
    return {
        "wins": sum(gain > 0 for gain in gains),
        "ties": sum(gain == 0 for gain in gains),
        "losses": sum(gain < 0 for gain in gains),
    }


def pool(seed_gains):
    return [mean(pair) for pair in zip(*seed_gains, strict=True)]


def spans(estimates):
    return {key: [min(row[key] for row in estimates), max(row[key] for row in estimates)]
            for key in ESTIMANDS}


def omit_problems(gains, lengths):
    total_gain = fsum(gains)
    total_tokens = sum(lengths)
    total_nats = fsum(d * n for d, n in zip(gains, lengths, strict=True))
    return spans([
        {
            "equal_problem": (total_gain - d) / (len(gains) - 1),
            "suffix_token_weighted": (total_nats - n * d) / (total_tokens - n),
        }
        for d, n in zip(gains, lengths, strict=True)
    ])


def omit_seeds(seed_gains, lengths):
    after_omission = {
        seed: means(pool([gains for other, gains in seed_gains.items() if other != seed]), lengths)
        for seed in SEEDS
    }
    return {"by_omitted_seed": after_omission, "range": spans(list(after_omission.values()))}


def fixed_quartiles(lengths):
    ordered = sorted(lengths)
    cuts = [ordered[(k * len(ordered) + 3) // 4 - 1] for k in (1, 2, 3)]
    groups = [[] for _ in range(4)]
    for position, length in enumerate(lengths):
        groups[bisect_left(cuts, length)].append(position)
    return cuts, groups


def panel(gains, lengths, indices):
    group_gains = [gains[i] for i in indices]
    group_lengths = [lengths[i] for i in indices]
    return {
        "problems": len(group_lengths),
        "suffix_tokens": sum(group_lengths),
        **means(group_gains, group_lengths),
        **signs(group_gains),
    }


def tail_sensitivity(gains, lengths, upper_quartile_cut):
    ordered = sorted(lengths, reverse=True)
    thresholds = {f"longest_{k}": ordered[k - 1] for k in (1, 5, 10)}
    thresholds["longest_quartile"] = upper_quartile_cut + 1
    full_nats = fsum(d * n for d, n in zip(gains, lengths, strict=True))
    tails = {}
    for label, minimum in thresholds.items():
        removed = [i for i, n in enumerate(lengths) if n >= minimum]
        retained = [i for i, n in enumerate(lengths) if n < minimum]
        tails[label] = {
            "minimum_length_included": minimum,
            "problems": len(removed),
            "suffix_tokens": sum(lengths[i] for i in removed),
            "signed_nats_share": fsum(gains[i] * lengths[i] for i in removed) / full_nats
            if full_nats else None,
            "remaining_panel": panel(gains, lengths, retained),
        }
    return tails


def percentile_interval(values):
    ordered = sorted(values)
    limits = []
    for probability in (0.025, 0.975):
        index = probability * (len(values) - 1)
        lo = int(index)
        hi = min(lo + 1, len(values) - 1)
        limits.append(ordered[lo] + (index - lo) * (ordered[hi] - ordered[lo]))
    return limits


def paired_bootstrap(gains_20bin, gains_exact, lengths, draws=BOOT_DRAWS, seed=BOOT_SEED):
    n = len(lengths)
    rng = Random(seed)
    rows = list(zip(
        gains_20bin, gains_exact,
        (gain * length for gain, length in zip(gains_20bin, lengths, strict=True)),
        (gain * length for gain, length in zip(gains_exact, lengths, strict=True)),
        lengths, strict=True,
    ))
    samples = {
        "20bin": {key: [] for key in (*ESTIMANDS, "weighted_minus_equal")},
        "exact": {key: [] for key in (*ESTIMANDS, "weighted_minus_equal")},
        "20bin_minus_exact": {key: [] for key in ESTIMANDS},
    }
    for _ in range(draws):
        sampled = [rows[int(rng.random() * n)] for _ in range(n)]
        eq_20_sum, eq_exact_sum, wt_20_sum, wt_exact_sum, tokens = map(fsum, zip(*sampled))
        equal_20, equal_exact = eq_20_sum / n, eq_exact_sum / n
        weighted_20, weighted_exact = wt_20_sum / tokens, wt_exact_sum / tokens
        samples["20bin"]["equal_problem"].append(equal_20)
        samples["20bin"]["suffix_token_weighted"].append(weighted_20)
        samples["20bin"]["weighted_minus_equal"].append(weighted_20 - equal_20)
        samples["exact"]["equal_problem"].append(equal_exact)
        samples["exact"]["suffix_token_weighted"].append(weighted_exact)
        samples["exact"]["weighted_minus_equal"].append(weighted_exact - equal_exact)
        samples["20bin_minus_exact"]["equal_problem"].append(equal_20 - equal_exact)
        samples["20bin_minus_exact"]["suffix_token_weighted"].append(weighted_20 - weighted_exact)
    return {
        comparison: {key: percentile_interval(values) for key, values in estimates.items()}
        for comparison, estimates in samples.items()
    }


def reconstruct(losses, lengths):
    treatment = losses[TREATMENT]
    cuts, quartiles = fixed_quartiles(lengths)
    comparisons = {}
    contrasts = {}
    for label, prefix in CONTROLS.items():
        control = {seed: losses[f"{prefix}_seed{seed}"] for seed in SEEDS}
        paired = {seed: [c - t for c, t in zip(values, treatment, strict=True)]
                  for seed, values in control.items()}
        gains = pool(paired.values())
        contrasts[label] = gains
        headline = panel(gains, lengths, range(len(lengths)))
        comparisons[label] = {
            **headline,
            "weighted_minus_equal": headline["suffix_token_weighted"] - headline["equal_problem"],
            "control_loss": means(pool(control.values()), lengths),
            "per_seed": {seed: means(values, lengths) for seed, values in paired.items()},
            "leave_one_problem_out_range": omit_problems(gains, lengths),
            "leave_one_control_seed_out": omit_seeds(paired, lengths),
            "quartiles": [panel(gains, lengths, group) for group in quartiles],
            "tails": tail_sensitivity(gains, lengths, cuts[-1]),
        }
    return {
        "problems": len(lengths),
        "suffix_tokens_per_fit": sum(lengths),
        "loss_values": len(lengths) * len(losses),
        "treatment_loss": means(treatment, lengths),
        "quartile_cutoffs": [
            {"length": cut, "problems_at_cutoff": lengths.count(cut)} for cut in cuts
        ],
        "comparisons": comparisons,
    }, contrasts


def check_published(report, published):
    def match(observed, expected, label):
        if not isclose(observed, expected, rel_tol=0, abs_tol=1e-12):
            raise ValueError(f"Published equal-problem replay disagrees on {label}")

    match(report["treatment_loss"]["equal_problem"], published["zstd"], TREATMENT)
    for label, reconstructed in report["comparisons"].items():
        receipt = published["comparisons"][label]
        match(reconstructed["equal_problem"], receipt["delta"], label)
        match(reconstructed["control_loss"]["equal_problem"], receipt["control"], f"{label} control")
        for seed, expected in zip(SEEDS, receipt["seed_deltas"], strict=True):
            match(reconstructed["per_seed"][seed]["equal_problem"], expected, f"{label} seed {seed}")
        for key in ("wins", "ties", "losses"):
            if reconstructed[key] != receipt[key]:
                raise ValueError(f"Published count disagrees on {label} {key}")


def main():
    lengths, losses = validate(read_receipt("lexical_losses.json"))
    report, gains = reconstruct(losses, lengths)
    check_published(report, read_receipt("lexical_report.json"))
    report["bootstrap"] = {
        "draws": BOOT_DRAWS,
        "seed": BOOT_SEED,
        "percentile_95_intervals": paired_bootstrap(gains["20bin"], gains["exact"], lengths),
    }
    report["source_revision"] = SOURCE
    report["source_receipt_sha256"] = DIGESTS
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
