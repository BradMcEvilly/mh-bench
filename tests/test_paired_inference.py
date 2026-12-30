import unittest

import numpy as np
from scipy import stats

from mh_bench import paired_crossover_test


class TestPairedInference(unittest.TestCase):
    def test_equal_observations(self):
        r = paired_crossover_test([1, 2], [1, 2])
        for key in ("delta_rmst", "se", "t_stat", "ci_low", "ci_high"):
            self.assertEqual(r[key], 0)
        self.assertEqual(r["p_value"], 1)

    def test_constant_shift_is_undefined(self):
        for a, b in [([1, 2], [2, 3]), ([2, 3], [1, 2]), ([1, 2, 3], [0.9, 1.9, 2.9])]:
            with self.assertRaisesRegex(ValueError, "variation"):
                paired_crossover_test(a, b)

    def test_invalid_samples(self):
        for a, b in [
            ([], []),
            ([1], [2]),
            ([1, 2], [1]),
            ([[1, 2]], [[1, 2]]),
            ([1, np.inf], [1, 2]),
            ([1, 2], [1, np.nan]),
            ([1e308, 1], [-1e308, 1]),
        ]:
            with self.assertRaises(ValueError):
                paired_crossover_test(a, b)
        for alpha in (0, 1, -0.01, np.nan, np.inf):
            with self.assertRaises(ValueError):
                paired_crossover_test([1, 2], [2, 1], alpha)

    def test_scipy_agreement(self):
        for a, b in [
            ([1, 2], [2, 1]),
            ([7, 9, 6, 10], [4, 5, 8, 2]),
            ([1, 3, 2], [4, 6, 7]),
        ]:
            ref = stats.ttest_rel(a, b)
            ci = ref.confidence_interval(0.90)
            r = paired_crossover_test(a, b, alpha=0.1)
            np.testing.assert_allclose(
                [r["t_stat"], r["p_value"], r["ci_low"], r["ci_high"]],
                [ref.statistic, ref.pvalue, ci.low, ci.high],
                atol=1e-12,
            )
