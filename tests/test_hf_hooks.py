"""Phase 1 / Consensus Test U-01 Automated Gate: Live Hook Adapter & Bleed Capture."""

import tempfile
import unittest
from pathlib import Path
import numpy as np

from mh_bench.hf_hooks import detect_rmsnorm_arch, SphericalPiHookController
from mh_bench.escrow import verify_escrow_manifest


class _HookHandle:
    def __init__(self, hooks_list, fn):
        self._hooks_list = hooks_list
        self._fn = fn
    def remove(self):
        if self._fn in self._hooks_list:
            self._hooks_list.remove(self._fn)


class _MockNormBase:
    def __init__(self, weight: np.ndarray, offset: float = 0.0, eps: float = 1e-6):
        self.weight = weight
        self.offset = offset
        self.eps = eps
        self._hooks = []
    def register_forward_hook(self, fn):
        self._hooks.append(fn)
        return _HookHandle(self._hooks, fn)
    def __call__(self, x: np.ndarray) -> np.ndarray:
        rms = np.sqrt(np.mean(x.astype(np.float64) ** 2, axis=-1, keepdims=True) + self.eps)
        out = ((x.astype(np.float64) / rms) * (self.offset + self.weight.astype(np.float64))).astype(x.dtype)
        for fn in self._hooks:
            res = fn(self, (x,), out)
            if res is not None:
                out = res
        return out


class Gemma2RMSNorm(_MockNormBase):
    def __init__(self, weight: np.ndarray):
        super().__init__(weight=weight, offset=1.0)


class LlamaRMSNorm(_MockNormBase):
    def __init__(self, weight: np.ndarray):
        super().__init__(weight=weight, offset=0.0)


class TestHFHooksU01(unittest.TestCase):
    def test_arch_auto_detection(self):
        self.assertEqual(detect_rmsnorm_arch(Gemma2RMSNorm(np.zeros(8))), "gemma2")
        self.assertEqual(detect_rmsnorm_arch(LlamaRMSNorm(np.ones(8))), "standard")

    def test_u01_gemma2_hook_zero_layer_l_drift_and_downstream_bleed_escrow(self):
        rng = np.random.default_rng(20261223)
        d, k, d_ff = 256, 8, 128
        W_P, _ = np.linalg.qr(rng.standard_normal((d, k)))

        # 4-layer mock Gemma-2 stack (layers 0..3) with zero-centered weights
        norms = {i: Gemma2RMSNorm(rng.normal(0.0, 0.25, size=d).astype(np.float32)) for i in range(4)}
        mlps = [
            (
                rng.standard_normal((d, d_ff)) / np.sqrt(d),
                rng.standard_normal((d, d_ff)) / np.sqrt(d),
                rng.standard_normal((d_ff, d)) / np.sqrt(d_ff),
            )
            for _ in range(4)
        ]

        def forward_stack(x0):
            h = x0.copy()
            for i in range(4):
                xn = norms[i](h)
                Wg, Wu, Wd = mlps[i]
                g_act = xn @ Wg
                silu = g_act / (1.0 + np.exp(-np.clip(g_act, -40, 40)))
                h = h + 0.25 * ((silu * (xn @ Wu)) @ Wd).astype(h.dtype)
            return h

        ctrl = SphericalPiHookController(target_layer_idx=0, norm_modules=norms, W_P=W_P, theta=np.pi / 4.0)
        ctrl.attach()
        x_in = rng.standard_normal((16, 4, d)).astype(np.float32)

        ctrl.set_mode("clean")
        forward_stack(x_in)

        ctrl.set_mode("intervene")
        forward_stack(x_in)
        ctrl.detach()

        env = ctrl.compute_u01_bleed_envelope()
        self.assertEqual(len(env), 4)
        # Layer 0 immediate post-norm drift must be ~0 (FP64 exact)
        self.assertLessEqual(env[0].mean_rel_bleed, 1e-12)
        # Downstream layers l+1..l+3 must register nonzero SwiGLU re-coupling bleed
        self.assertGreater(env[1].mean_rel_bleed, 1e-4)

        with tempfile.TemporaryDirectory() as tmp:
            t_path = Path(tmp) / "u01_telemetry.json"
            m_path = Path(tmp) / "u01_escrow.json"
            ctrl.export_escrowed_telemetry("mock-gemma-2-9b", t_path, m_path)
            self.assertTrue(verify_escrow_manifest(m_path)["valid"])




class TestHFHooksRealPyTorch(unittest.TestCase):
    def test_real_torch_nn_module_bfloat16_hook(self):
        import torch
        import torch.nn as nn

        class TorchGemma2RMSNorm(nn.Module):
            def __init__(self, dim: int, eps: float = 1e-6):
                super().__init__()
                self.eps = eps
                self.weight = nn.Parameter(torch.zeros(dim))

            def forward(self, x: torch.Tensor) -> torch.Tensor:
                x_f = x.float()
                rms = torch.sqrt(x_f.pow(2).mean(dim=-1, keepdim=True) + self.eps)
                out = (x_f / rms) * (1.0 + self.weight.float())
                return out.to(x.dtype)

        torch.manual_seed(20261223)
        d, k = 128, 8
        norm0 = TorchGemma2RMSNorm(d).to(torch.bfloat16)
        norm1 = TorchGemma2RMSNorm(d).to(torch.bfloat16)
        with torch.no_grad():
            norm0.weight.copy_(torch.randn(d) * 0.2)
            norm1.weight.copy_(torch.randn(d) * 0.2)
        lin = nn.Linear(d, d, bias=False).to(torch.bfloat16)

        rng = np.random.default_rng(20261223)
        W_P, _ = np.linalg.qr(rng.standard_normal((d, k)))

        ctrl = SphericalPiHookController(
            target_layer_idx=0,
            norm_modules={0: norm0, 1: norm1},
            W_P=W_P,
            theta=np.pi / 4.0,
        )
        ctrl.attach()
        x = torch.randn(4, 3, d, dtype=torch.bfloat16)

        with torch.no_grad():
            ctrl.set_mode("clean")
            y0_c = norm0(x)
            _ = norm1(x + 0.25 * lin(y0_c))

            ctrl.set_mode("intervene")
            y0_i = norm0(x)
            _ = norm1(x + 0.25 * lin(y0_i))
        ctrl.detach()

        self.assertEqual(y0_i.dtype, torch.bfloat16)
        env = ctrl.compute_u01_bleed_envelope()
        # Immediate layer-0 FP64 readout drift is identically ~0
        self.assertLessEqual(env[0].mean_rel_bleed, 1e-12)
        # Downstream layer-1 registers nonzero re-coupling
        self.assertGreater(env[1].mean_rel_bleed, 1e-4)


if __name__ == "__main__":
    unittest.main()
