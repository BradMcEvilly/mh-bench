"""Theorem 4.1: Precision-Safe Anisotropic Gain-Weighted Spherical Pi_M Projection.

Addresses Gate G-01 & Lab 1:
- Architecture-resolved effective RMSNorm gain (Gemma-2/3 `1.0 + weight` offset).
- Mandatory FP64 projection upcasting to prevent BF16 mantissa collapse.
- Mandatory minimum rotation angle (theta >= pi/8) to block vacuous Goodhart passes.
- Optional LayerNorm mean-invariance augmentation ([Gamma W_P, 1]).
"""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple
import numpy as np


def resolve_effective_gain(weight: np.ndarray, arch: str = "standard") -> np.ndarray:
    """Resolve effective RMSNorm gain vector gamma_eff in FP64.

    Args:
        weight: Raw RMSNorm weight parameter tensor (1D array of length d).
        arch: Architecture family. Use "gemma2" or "gemma3" for zero-initialized
              `output * (1.0 + weight)` implementations; "standard" for Llama/Qwen.
    """
    w64 = np.asarray(weight, dtype=np.float64)
    arch_norm = arch.strip().lower()
    if arch_norm in {"gemma2", "gemma3", "gemma2rmsnorm", "gemma3rmsnorm"}:
        return 1.0 + w64
    if arch_norm in {"standard", "llama", "qwen", "mistral"}:
        return w64
    raise ValueError(f"Unsupported RMSNorm architecture: {arch!r}")


def rmsnorm(x: np.ndarray, gamma_eff: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    """Apply RMSNorm with architecture-resolved effective gain gamma_eff."""
    rms = np.sqrt(np.mean(x ** 2, axis=-1, keepdims=True) + eps)
    return (x / rms) * gamma_eff


def to_bf16(x: np.ndarray) -> np.ndarray:
    """Exact IEEE BF16 round-to-nearest-even simulation via uint32 bit masking."""
    x32 = np.asarray(x, dtype=np.float32)
    u32 = x32.view(np.uint32)
    rounding_bias = ((u32 >> 16) & 1) + np.uint32(0x7FFF)
    bf = (u32 + rounding_bias) & np.uint32(0xFFFF0000)
    return bf.view(np.float32)


@dataclass
class BasisDiagnostics:
    Q_P: np.ndarray
    rank: int
    condition_number: float
    ill_conditioned: bool


def compute_gain_weighted_basis(
    W_P: np.ndarray,
    gamma_eff: np.ndarray,
    layer_norm: bool = False,
    svd_tol: float = 1e-12,
    cond_warn_threshold: float = 1e4,
) -> BasisDiagnostics:
    """Compute FP64 orthonormal basis Q_P for col(Gamma * W_P) (optionally + [1])."""
    W64 = np.asarray(W_P, dtype=np.float64)
    g64 = np.asarray(gamma_eff, dtype=np.float64)
    if W64.ndim != 2 or g64.ndim != 1 or W64.shape[0] != g64.shape[0]:
        raise ValueError("Shape mismatch between W_P (d, k) and gamma_eff (d,).")

    U_P = g64[:, None] * W64
    if layer_norm:
        ones = np.ones((W64.shape[0], 1), dtype=np.float64)
        U_P = np.hstack([U_P, ones])

    U, s, _ = np.linalg.svd(U_P, full_matrices=False)
    s_max = float(s[0]) if s.size > 0 else 0.0
    if s_max == 0.0:
        raise ValueError("Gain-weighted protected basis U_P is identically zero.")

    rank = int(np.sum(s > svd_tol * s_max))
    s_min_nz = float(s[rank - 1]) if rank > 0 else 0.0
    cond = (s_max / s_min_nz) if s_min_nz > 0 else float("inf")
    Q_P = U[:, :rank]
    return BasisDiagnostics(
        Q_P=Q_P,
        rank=rank,
        condition_number=cond,
        ill_conditioned=(cond >= cond_warn_threshold),
    )


class SphericalPiWrapper:
    """FP64 mixed-precision wrapper for Gain-Weighted Spherical Pi_M interventions."""

    MIN_CERTIFIED_ANGLE = np.pi / 8.0  # Blocks Goodhart small-angle gaming

    def __init__(
        self,
        W_P: np.ndarray,
        raw_norm_weight: np.ndarray,
        arch: str = "standard",
        layer_norm: bool = False,
        eps: float = 1e-6,
    ):
        self.W_P = np.asarray(W_P, dtype=np.float64)
        self.gamma_eff = resolve_effective_gain(raw_norm_weight, arch=arch)
        self.layer_norm = layer_norm
        self.eps = eps
        self.diag = compute_gain_weighted_basis(
            self.W_P, self.gamma_eff, layer_norm=layer_norm
        )
        self.Q_P = self.diag.Q_P
        self.d = self.W_P.shape[0]
        if self.diag.rank >= self.d - 1:
            raise ValueError("Null-space sphere collapsed: rank(U_P) >= d - 1.")

    def sample_nullspace_plane(self, rng: np.random.Generator) -> Tuple[np.ndarray, np.ndarray]:
        """Sample an orthonormal 2D plane (u1, u2) strictly inside ker(U_P^T)."""
        u1 = rng.standard_normal(self.d)
        u1 -= self.Q_P @ (self.Q_P.T @ u1)
        u1 /= np.linalg.norm(u1)

        u2 = rng.standard_normal(self.d)
        u2 -= self.Q_P @ (self.Q_P.T @ u2)
        u2 -= (u1 @ u2) * u1
        u2 /= np.linalg.norm(u2)
        return u1, u2

    def intervene(
        self,
        h: np.ndarray,
        u1: np.ndarray,
        u2: np.ndarray,
        theta: float,
        enforce_min_angle: bool = True,
    ) -> np.ndarray:
        """Apply norm-preserving FP64 spherical rotation inside ker(W_P^T Gamma)."""
        if enforce_min_angle and abs(theta) < self.MIN_CERTIFIED_ANGLE:
            raise ValueError(
                f"Rotation angle |theta|={abs(theta):.4f} rad violates Gate G-01 "
                f"minimum ({self.MIN_CERTIFIED_ANGLE:.4f} rad) against vacuous Goodhart tests."
            )
        h64 = np.asarray(h, dtype=np.float64)
        # Re-orthogonalize u1, u2 against Q_P in FP64 for numerical safety
        u1_c = u1 - self.Q_P @ (self.Q_P.T @ u1)
        u1_c /= np.linalg.norm(u1_c)
        u2_c = u2 - self.Q_P @ (self.Q_P.T @ u2)
        u2_c -= (u1_c @ u2_c) * u1_c
        u2_c /= np.linalg.norm(u2_c)

        c1 = h64 @ u1_c
        c2 = h64 @ u2_c
        c1_new = np.cos(theta) * c1 - np.sin(theta) * c2
        c2_new = np.sin(theta) * c1 + np.cos(theta) * c2
        return h64 + np.outer(c1_new - c1, u1_c) + np.outer(c2_new - c2, u2_c)

    def evaluate_drift(
        self,
        h: np.ndarray,
        h_rot: np.ndarray,
        norm_dtype: np.dtype = np.float64,
    ) -> Dict[str, float]:
        """Compute absolute and relative post-RMSNorm protected-subspace drift."""
        h_in = np.asarray(h, dtype=norm_dtype)
        h_rt = np.asarray(h_rot, dtype=norm_dtype)
        g_in = self.gamma_eff.astype(norm_dtype)
        W_in = self.W_P.astype(norm_dtype)

        y_base = rmsnorm(h_in, g_in, eps=self.eps) @ W_in
        y_rot = rmsnorm(h_rt, g_in, eps=self.eps) @ W_in
        diff = y_rot - y_base
        max_abs = float(np.max(np.abs(diff)))
        base_norms = np.linalg.norm(y_base, axis=-1)
        rel = float(np.max(np.linalg.norm(diff, axis=-1) / np.maximum(base_norms, 1e-12)))
        return {
            "max_abs_drift": max_abs,
            "max_rel_drift": rel,
            "condition_number": self.diag.condition_number,
        }
