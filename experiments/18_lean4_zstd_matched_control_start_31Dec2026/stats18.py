"""Inference on paired problem means in frozen test-file order."""
import numpy as np


def paired(d):
    d = np.asarray(d, dtype=np.float64)
    if d.shape != (186,) or not np.isfinite(d).all():
        raise ValueError("need all 186 finite problem differences")
    b = np.random.default_rng(20261231)
    r = np.random.default_rng(20261230)
    boot = np.empty(50000)
    delta = float(d.mean())
    extreme = 0
    for i in range(0, len(boot), 1000):
        shape = (1000, len(d))
        boot[i:i+1000] = d[b.integers(0, len(d), size=shape)].mean(1)
        signs = 2 * r.integers(0, 2, size=shape) - 1
        extreme += int((np.abs((signs * d).mean(1)) >= abs(delta) - 1e-12).sum())
    return dict(delta=delta, ci95=np.percentile(boot, [2.5, 97.5]).tolist(),
                p=(extreme + 1) / (len(boot) + 1))


def lexical_report(losses):
    """Two comparisons. Rows correspond to one treatment then two triples."""
    x = np.asarray(losses, dtype=np.float64)
    if x.shape != (7, 186) or not np.isfinite(x).all() or (x < 0).any():
        raise ValueError("incomplete lexical family")
    comparisons = {}
    for label, first in [('20bin', 1), ('exact', 4)]:
        control = x[first:first+3]
        diff = control - x[0]
        d = diff.mean(0)
        comparisons[label] = dict(**paired(d), seed_deltas=diff.mean(1).tolist(),
                                  control=float(control.mean()), wins=int((d > 0).sum()),
                                  ties=int((d == 0).sum()), losses=int((d < 0).sum()))
    adjusted = 0.
    for mult, c in zip((2, 1), sorted(comparisons.values(), key=lambda z: z["p"])):
        adjusted = min(1., max(adjusted, mult * c['p']))
        c.update(holm=adjusted, supported=bool(adjusted < .05 and c['ci95'][0] > 0
                                              and c['delta'] > 0 and min(c['seed_deltas']) > 0))
    return dict(zstd=float(x[0].mean()), comparisons=comparisons)
