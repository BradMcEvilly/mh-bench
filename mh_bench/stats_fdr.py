"""Chapter 3: Statistical Multiplicity (BY-FDR) & Correlated-Stage Bayesian PPV."""

from typing import Dict
import numpy as np


def benjamini_yekutieli_fdr(p_values: np.ndarray, q: float = 0.05) -> Dict[str, object]:
    """Exact Benjamini-Yekutieli FDR control under arbitrary feature dependence."""
    p = np.asarray(p_values, dtype=np.float64)
    m = p.size
    if m == 0:
        raise ValueError("p_values must be non-empty.")

    harmonic_m = float(np.sum(1.0 / np.arange(1, m + 1, dtype=np.float64)))
    order = np.argsort(p)
    p_sorted = p[order]
    ranks = np.arange(1, m + 1, dtype=np.float64)
    thresholds = (ranks / (m * harmonic_m)) * q

    passed = np.where(p_sorted <= thresholds)[0]
    rejected = np.zeros(m, dtype=bool)
    if passed.size > 0:
        k_max = int(passed[-1])
        rejected[order[: k_max + 1]] = True

    return {
        "rejected": rejected,
        "num_rejected": int(np.sum(rejected)),
        "harmonic_penalty": harmonic_m,
        "m": m,
        "q": q,
    }


def cascaded_ppv(
    pi: float,
    tpr1: float,
    fpr1: float,
    tpr2: float,
    p_fp2_given_fp1: float,
) -> float:
    """Compute two-stage cascaded PPV explicitly accounting for cross-stage FP correlation."""
    tp = pi * tpr1 * tpr2
    fp = (1.0 - pi) * fpr1 * p_fp2_given_fp1
    denom = tp + fp
    return float(tp / denom) if denom > 0 else 0.0


def estimate_cross_stage_fp_conditional(
    stage1_fp_mask: np.ndarray,
    stage2_fp_mask: np.ndarray,
) -> Dict[str, float]:
    """Empirically estimate P(FP_2 | FP_1) and covariance on negative-control prompts."""
    s1 = np.asarray(stage1_fp_mask, dtype=bool)
    s2 = np.asarray(stage2_fp_mask, dtype=bool)
    if s1.shape != s2.shape or s1.size == 0:
        raise ValueError("Stage masks must have identical non-empty shape.")

    fpr1 = float(np.mean(s1))
    fpr2 = float(np.mean(s2))
    n_s1 = int(np.sum(s1))
    p_fp2_given_fp1 = float(np.sum(s1 & s2) / n_s1) if n_s1 > 0 else 0.0
    cov = float(np.mean(s1 & s2) - fpr1 * fpr2)
    independence_ratio = (p_fp2_given_fp1 / fpr2) if fpr2 > 0 else float("inf")

    return {
        "fpr1": fpr1,
        "fpr2": fpr2,
        "p_fp2_given_fp1": p_fp2_given_fp1,
        "fp_covariance": cov,
        "independence_ratio": independence_ratio,
        "passes_u07_cascade_gate": bool(independence_ratio <= 1.5),
    }
