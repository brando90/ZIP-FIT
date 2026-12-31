"""Small exact oracles for the matched sampling, counts and paired tests."""
from collections import Counter
import math
from pathlib import Path
import sys
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lexical import events, fit_score
from prepare import exact, distance
from stats18 import lexical_report, paired
from replay_counts import direct


def test_suffix_and_four_token_boundary():
    assert list(events([0, 1, 2, 3, 4], [5, 6])) == [((1, 2, 3, 4), 5), ((2, 3, 4, 5), 6)]
    assert list(events([], [1])) == [((), 1)]


def test_normalized_backoff_and_document_reset():
    # Three ones in six positions, one following zero out of two.
    docs = [[0, 1, 1, 1], [0, 2]]
    q = [list(events([0], [x])) for x in range(3)]
    probs = np.exp(-np.array(fit_score(docs, q, 3)))
    assert probs.sum() == pytest.approx(1)
    assert probs[1] == pytest.approx((1 + 5 * ((3 + 5/3) / 11)) / 7)
    assert fit_score([[1], [2]], [list(events([1], [2]))], 2) == pytest.approx([math.log(2)])


def test_all_orders_match_naive_enumeration():
    docs = [[3, 0, 1, 3, 2, 2], [2, 0, 1, 3, 2, 1], [1, 3, 0]]
    query = list(events([3, 0, 1, 3], [2, 1, 3, 0, 0]))
    expected = 0
    for h, token in query:
        p = .25
        for j in range(5):
            successors = [doc[i] for doc in docs for i in range(j, len(doc))
                          if tuple(doc[i-j:i]) == h[4-j:]]
            p = (successors.count(token) + 5 * p) / (len(successors) + 5)
        expected -= math.log(p)
    nll = direct(docs, [h+(x,) for h, x in query], 4)
    assert sum(nll) == pytest.approx(expected)
    assert fit_score(docs, [query], 4) == pytest.approx([expected / len(query)])


def test_control_joint_counts_and_distances():
    lens = np.array([2, 3, 3, 4, 4, 2, 2])
    src = ['a', 'b', 'b', 'b', 'a', 'a', 'b']
    ref = [2, 3, 4, 5]
    x = exact(ref, lens, src, 42)
    assert len(set(x)) == 4 and x == exact(ref, lens, src, 42)
    assert Counter((lens[i], src[i]) for i in ref) == Counter((lens[i], src[i]) for i in x)
    assert distance(lens[ref], lens[x], True) == distance(lens[ref], lens[x]) == 0
    assert distance([1, 3], [3], True) == .25


def test_paired_and_complete_family():
    with pytest.raises(ValueError):
        paired(np.ones(185))
    x = np.ones((7, 186))
    x[1:4] += 1
    with pytest.raises(ValueError):
        lexical_report(x[:6])
    r = lexical_report(x)["comparisons"]
    assert r["20bin"]["holm"] == 2 / 50001 and r["20bin"]["supported"]
    assert r["exact"]["holm"] == 1 and not r["exact"]["supported"]
    assert r["exact"]["ci95"] == [0, 0]
