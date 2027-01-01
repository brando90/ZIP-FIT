"""Synthetic checks for the lexical sensitivity analysis and one receipt check."""

from copy import deepcopy
from math import isclose
import unittest
from unittest.mock import patch

import analyze


class InputTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "suffix_tokens": [74] * 185 + [193],
            "nats": {arm: [2.0] * 186 for arm in analyze.ARMS},
        }

    def test_accepts_complete_family(self):
        lengths, losses = analyze.validate(self.data)
        self.assertEqual(sum(lengths), 13883)
        self.assertEqual(sum(map(len, losses.values())), 1302)

    def test_rejects_wrong_length_count_type_and_denominator(self):
        for lengths in ([74] * 185, [74.0] * 185 + [193], [74] * 186,
                        [74] * 184 + [0, 267], [74] * 184 + [-1, 268]):
            with self.subTest(lengths=len(lengths), last=lengths[-1]):
                with self.assertRaisesRegex(ValueError, "positive suffix lengths"):
                    analyze.validate({**self.data, "suffix_tokens": lengths})

    def test_rejects_missing_or_extra_arms(self):
        for change in ("missing", "extra"):
            with self.subTest(change=change):
                data = deepcopy(self.data)
                if change == "missing":
                    del data["nats"]["exact_seed44"]
                else:
                    data["nats"]["other"] = data["nats"][analyze.TREATMENT]
                with self.assertRaisesRegex(ValueError, "all six control fits"):
                    analyze.validate(data)

    def test_rejects_invalid_loss_vectors(self):
        for tail in ([], [float("nan")], [float("inf")], [-1], [True]):
            with self.subTest(tail=tail):
                data = deepcopy(self.data)
                data["nats"]["exact_seed44"] = [2] * 185 + tail
                with self.assertRaisesRegex(ValueError, "nonnegative losses for exact_seed44"):
                    analyze.validate(data)

    def test_rejects_receipt_digest_mismatch(self):
        with patch.object(analyze.subprocess, "check_output", return_value=b"{}"):
            with self.assertRaisesRegex(ValueError, "receipt digest"):
                analyze.read_receipt("lexical_losses.json")


class EstimandTests(unittest.TestCase):
    def test_unequal_weights_retain_positive_negative_and_tied_problems(self):
        result = analyze.panel([1, -2, 0], [6, 1, 2], range(3))
        self.assertEqual(result, {
            "problems": 3, "suffix_tokens": 9, "equal_problem": -1 / 3,
            "suffix_token_weighted": 4 / 9, "wins": 1, "ties": 1, "losses": 1,
        })

    def test_pairs_each_seed_with_one_shared_treatment(self):
        treatment = list(range(1, 13))
        losses = {analyze.TREATMENT: treatment}
        for label, prefix in analyze.CONTROLS.items():
            offsets = (-1, 0, 1) if label == "20bin" else (0, 1, 2)
            for seed, offset in zip(analyze.SEEDS, offsets, strict=True):
                losses[f"{prefix}_seed{seed}"] = [v + offset for v in treatment]
        report, gains = analyze.reconstruct(losses, list(range(1, 13)))
        self.assertEqual(gains, {"20bin": [0] * 12, "exact": [1] * 12})
        self.assertEqual(report["comparisons"]["20bin"]["ties"], 12)
        self.assertEqual(report["comparisons"]["exact"]["wins"], 12)

    def test_omits_one_problem_from_both_arms_and_both_denominators(self):
        estimates = analyze.omit_problems([1, -2, 0], [6, 1, 2])
        self.assertEqual(estimates["equal_problem"], [-1, 0.5])
        self.assertEqual(estimates["suffix_token_weighted"], [-2 / 3, 0.75])

    def test_omits_one_seed_before_averaging_problems(self):
        estimates = analyze.omit_seeds({42: [1, 5], 43: [2, 2], 44: [3, -1]}, [1, 3])
        self.assertEqual(estimates["by_omitted_seed"][42], {
            "equal_problem": 1.5, "suffix_token_weighted": 1.0,
        })
        self.assertEqual(estimates["range"], {
            "equal_problem": [1.5, 2.5], "suffix_token_weighted": [1.0, 3.0],
        })

    def test_fixed_quartiles_keep_equal_lengths_together(self):
        lengths = [10, 1, 6, 5, 1, 10, 3, 3]
        cuts, groups = analyze.fixed_quartiles(lengths)
        self.assertEqual(cuts, [1, 3, 6])
        self.assertEqual(groups, [[1, 4], [6, 7], [2, 3], [0, 5]])
        self.assertEqual(sorted(i for group in groups for i in group), list(range(len(lengths))))
        self.assertEqual(analyze.fixed_quartiles([4] * 8), ([4, 4, 4], [list(range(8)), [], [], []]))

    def test_longest_tail_includes_all_cutoff_ties_in_signed_share(self):
        lengths = [1] * 10 + [10, 10]
        gains = [1] * 10 + [2, -1]
        row = analyze.tail_sensitivity(gains, lengths, 1)["longest_1"]
        self.assertEqual(row["problems"], 2)
        self.assertEqual(row["suffix_tokens"], 20)
        self.assertEqual(row["signed_nats_share"], 0.5)
        self.assertEqual(row["remaining_panel"]["suffix_token_weighted"], 1)
        no_net = analyze.tail_sensitivity([0] * 12, lengths, 1)
        self.assertIsNone(no_net["longest_1"]["signed_nats_share"])


class BootstrapTests(unittest.TestCase):
    def test_shared_problem_indices_and_recomputed_suffix_denominator(self):
        with patch.object(analyze, "Random") as random:
            random.return_value.random.side_effect = [0.1, 0.1, 0.1, 0.9]
            intervals = analyze.paired_bootstrap([0, 10], [2, 12], [1, 9], draws=2)
        self.assertEqual(intervals["20bin"]["equal_problem"], [0.125, 4.875])
        self.assertTrue(isclose(intervals["20bin"]["suffix_token_weighted"][1], 8.775))
        self.assertEqual(intervals["20bin_minus_exact"]["equal_problem"], [-2, -2])
        self.assertEqual(intervals["20bin_minus_exact"]["suffix_token_weighted"], [-2, -2])
        self.assertTrue(isclose(intervals["20bin"]["weighted_minus_equal"][1], 3.9))

    def test_constant_gains_and_equal_weights_have_zero_resampling_variation(self):
        a = analyze.paired_bootstrap([2, 2, 2], [1, 1, 1], [5, 5, 5], draws=100)
        self.assertEqual(a["20bin"], {
            "equal_problem": [2, 2],
            "suffix_token_weighted": [2, 2],
            "weighted_minus_equal": [0, 0],
        })
        self.assertEqual(a, analyze.paired_bootstrap([2, 2, 2], [1, 1, 1], [5, 5, 5], draws=100))

    def test_interpolates_both_percentiles(self):
        self.assertEqual(analyze.percentile_interval([10, 0]), [0.25, 9.75])


class PublishedReceiptTests(unittest.TestCase):
    def test_reconstructs_both_published_contrasts_and_partitions_every_problem(self):
        lengths, losses = analyze.validate(analyze.read_receipt("lexical_losses.json"))
        report, _ = analyze.reconstruct(losses, lengths)
        analyze.check_published(report, analyze.read_receipt("lexical_report.json"))
        self.assertEqual(report["loss_values"], 1302)
        for row in report["comparisons"].values():
            quartiles = row["quartiles"]
            for key in ("problems", "suffix_tokens", "wins", "ties", "losses"):
                self.assertEqual(sum(q[key] for q in quartiles), row[key])
            pooled = sum(q["suffix_token_weighted"] * q["suffix_tokens"] for q in quartiles)
            self.assertAlmostEqual(pooled / 13883, row["suffix_token_weighted"], places=14)
