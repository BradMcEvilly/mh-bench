"""Design assumptions only. No participant data. Independent of the scoring code."""

import json

import numpy as np
from scipy.stats import betabinom, binom, norm, t


def required_blocks(sd):
    """Invert the specified six-tail approximation on complete layout cycles."""
    if not np.isfinite(sd) or not 0 < sd <= 1:
        raise ValueError("Expected a possible SD for a difference in [-1,1].")
    for n in range(16, 4097, 16):
        if 0.10 * np.sqrt(n) / sd >= t.isf(0.05 / 6, n - 1) + norm.isf(0.20 / 6):
            return n
    raise ValueError("Expand planning grid.")


def score_cdf(p, rho):
    # A fresh propensity per reader gives exchangeable Bernoulli items.
    if rho == 0:
        return binom.cdf(np.arange(4), 4, p)
    k = 1 / rho - 1
    return betabinom.cdf(np.arange(4), 4, p * k, (1 - p) * k)


def simulate(rho, gain=0.0, n=304, reps=20000, seed=20261230):
    """Independent triplets. Same A observation enters both A contrasts."""
    rng = np.random.default_rng(seed)
    critical = t.isf(0.05 / 6, n - 1)
    cdfs = [score_cdf(p, rho) for p in (0.5 + gain, 0.5, 0.5)]
    targets = np.array([gain, 0.0, gain])
    counts = np.zeros(3, dtype=int)
    for start in range(0, reps, 250):
        size = (min(250, reps - start), n)
        a, r, f = [np.searchsorted(c, rng.random(size)) / 4 for c in cdfs]
        d = np.stack((a - r, r - f, a - f), axis=2)
        delta = d.mean(axis=1)
        half = critical * d.std(axis=1, ddof=1) / np.sqrt(n)
        covered = (np.abs(delta - targets) <= half).all(axis=1)
        equivalent = (np.abs(delta) + half < 0.10).all(axis=1)
        benefit = ((delta - half)[:, [0, 2]] > 0.10).all(axis=1)
        counts += [covered.sum(), equivalent.sum(), benefit.sum()]
    return dict(
        rho=rho,
        gain=gain,
        blocks=n,
        replicates=reps,
        seed=seed,
        simultaneous_coverage=counts[0] / reps,
        all_equivalent=counts[1] / reps,
        both_gains=counts[2] / reps,
    )


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "assumptions_only": True,
                "blocks": {str(sd): required_blocks(sd) for sd in (0.32, 0.40, 0.50)},
                "scenarios": [
                    simulate(rho, gain)
                    for rho in (0, 7 / 75, 1 / 3, 0.75)
                    for gain in (0, 0.10, 0.20)
                ]
                + [simulate(7 / 75, n=288), simulate(1 / 3, n=464)],
            },
            indent=2,
        )
    )
