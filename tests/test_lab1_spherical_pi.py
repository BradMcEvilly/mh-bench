"""Lab 1 Automated Gate (pytest & unittest compatible): Theorem 4.1 Spherical Pi_M."""

import unittest
import numpy as np
from mh_bench.spherical_pi import (
    SphericalPiWrapper,
    resolve_effective_gain,
    rmsnorm,
    to_bf16,
)


def _synthetic_layer(seed: int = 20261222, d: int = 1024, k: int = 16, n: int = 64):
    rng = np.random.default_rng(seed)
    gamma = np.exp(rng.uniform(np.log(1e-3), np.log(80.0), size=d))
    gamma[:4] = rng.uniform(50.0, 80.0, size=4)
    W_P, _ = np.linalg.qr(rng.standard_normal((d, k)))
    H = rng.standard_normal((n, d))
    H[:, :4] = rng.uniform(50.0, 200.0, size=(n, 4))
    return rng, H, W_P, gamma


class TestLab1SphericalPi(unittest.TestCase):
    def test_gemma_offset_resolution(self):
        w = np.zeros(8)
        g_gemma = resolve_effective_gain(w, arch="gemma2")
        self.assertTrue(np.allclose(g_gemma, np.ones(8)))

    def test_goodhart_small_angle_blocked(self):
        rng, H, W_P, gamma = _synthetic_layer()
        wrapper = SphericalPiWrapper(W_P, gamma, arch="standard")
        u1, u2 = wrapper.sample_nullspace_plane(rng)
        with self.assertRaisesRegex(ValueError, "minimum"):
            wrapper.intervene(H, u1, u2, theta=1e-4, enforce_min_angle=True)

    def test_fp64_and_fp32_wrapper_pass_gate_g01(self):
        rng, H, W_P, gamma = _synthetic_layer()
        wrapper = SphericalPiWrapper(W_P, gamma, arch="standard")
        u1, u2 = wrapper.sample_nullspace_plane(rng)
        H_rot = wrapper.intervene(H, u1, u2, theta=np.pi / 6.0)

        res64 = wrapper.evaluate_drift(H, H_rot, norm_dtype=np.float64)
        res32 = wrapper.evaluate_drift(H, H_rot, norm_dtype=np.float32)

        self.assertLessEqual(res64["max_rel_drift"], 1e-12)
        self.assertLessEqual(res32["max_rel_drift"], 1e-5)

    def test_premature_bf16_degrades_relative_drift(self):
        rng, H, W_P, gamma = _synthetic_layer()
        wrapper = SphericalPiWrapper(W_P, gamma, arch="standard")
        u1, u2 = wrapper.sample_nullspace_plane(rng)
        H_rot = wrapper.intervene(H, u1, u2, theta=np.pi / 6.0)

        y_base = rmsnorm(H.astype(np.float32), gamma.astype(np.float32)) @ W_P.astype(np.float32)
        y_bf16 = rmsnorm(to_bf16(H_rot), gamma.astype(np.float32)) @ W_P.astype(np.float32)
        rel_bf16 = float(
            np.max(np.linalg.norm(y_bf16 - y_base, axis=-1) / np.linalg.norm(y_base, axis=-1))
        )
        self.assertGreater(rel_bf16, 1e-4)

    def test_layernorm_mean_invariance(self):
        rng, H, W_P, gamma = _synthetic_layer()
        wrapper = SphericalPiWrapper(W_P, gamma, arch="standard", layer_norm=True)
        u1, u2 = wrapper.sample_nullspace_plane(rng)
        H_rot = wrapper.intervene(H, u1, u2, theta=np.pi / 4.0)
        self.assertTrue(np.allclose(H_rot.mean(axis=-1), H.mean(axis=-1), atol=1e-12))


if __name__ == "__main__":
    unittest.main()
