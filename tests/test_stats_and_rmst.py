"""Chapter 3 & Lab 3 Automated Gate (pytest & unittest compatible)."""

import unittest
import numpy as np
from mh_bench.stats_fdr import (
    benjamini_yekutieli_fdr,
    cascaded_ppv,
    estimate_cross_stage_fp_conditional,
)
from mh_bench.rmst_tthue import accuracy_gated_rmst, paired_crossover_test


class TestStatsAndRMST(unittest.TestCase):
    def test_by_fdr_harmonic_penalty(self):
        p_vals = np.concatenate([np.full(10, 1e-6), np.linspace(0.1, 0.99, 990)])
        res = benjamini_yekutieli_fdr(p_vals, q=0.05)
        self.assertAlmostEqual(res["harmonic_penalty"], 7.48547, places=3)
        self.assertEqual(res["num_rejected"], 10)

    def test_correlated_ppv_collapse(self):
        ppv_ind = cascaded_ppv(pi=0.01, tpr1=0.90, fpr1=0.05, tpr2=0.90, p_fp2_given_fp1=0.05)
        ppv_mod = cascaded_ppv(pi=0.01, tpr1=0.90, fpr1=0.05, tpr2=0.90, p_fp2_given_fp1=0.30)
        ppv_sev = cascaded_ppv(pi=0.01, tpr1=0.90, fpr1=0.05, tpr2=0.90, p_fp2_given_fp1=0.60)
        self.assertAlmostEqual(ppv_ind, 0.766, places=2)
        self.assertAlmostEqual(ppv_mod, 0.353, places=2)
        self.assertAlmostEqual(ppv_sev, 0.214, places=2)

    def test_cross_stage_covariance_gate_catches_shared_blindspot(self):
        s1 = np.zeros(1000, dtype=bool); s1[:50] = True
        s2 = np.zeros(1000, dtype=bool); s2[:30] = True
        diag = estimate_cross_stage_fp_conditional(s1, s2)
        self.assertAlmostEqual(diag["p_fp2_given_fp1"], 0.60, places=6)
        self.assertFalse(diag["passes_u07_cascade_gate"])

    def test_accuracy_gated_rmst_catches_arm_b_overreliance(self):
        n = 40
        times = np.full(n, 20.0)
        planted = np.zeros(n, dtype=bool); planted[:20] = True
        accepted = np.ones(n, dtype=bool); accepted[12:20] = False  # 12/20 = 60% OR
        correct = ~(planted & accepted)
        arm_b = accuracy_gated_rmst(times, correct, planted, accepted, tau=60.0, max_overreliance=0.20)
        self.assertFalse(arm_b["passes_overreliance_gate"])
        self.assertAlmostEqual(arm_b["overreliance_rate"], 0.60, places=6)
        self.assertGreater(arm_b["accuracy_gated_rmst"], 20.0)

    def test_paired_crossover_inference(self):
        rng = np.random.default_rng(42)
        ctrl = rng.normal(39.0, 8.0, size=48)
        trt = ctrl - rng.normal(10.8, 6.0, size=48)
        res = paired_crossover_test(ctrl, trt)
        self.assertEqual(res["n_experts"], 48)
        self.assertEqual(res["df"], 47)
        self.assertGreater(res["delta_rmst"], 5.0)
        self.assertLess(res["p_value"], 1e-4)


if __name__ == "__main__":
    unittest.main()
