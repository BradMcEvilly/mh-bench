"""Chapter 6 & Lab 3: Accuracy-Gated RMST-TTHUE, Overreliance Ceiling & Paired Crossover."""

from typing import Dict, Tuple
import numpy as np
from scipy import stats


def kaplan_meier_rmst(times: np.ndarray, events: np.ndarray, tau: float) -> Tuple[float, float]:
    """Compute nonparametric Kaplan-Meier RMST up to horizon tau and Greenwood variance."""
    t_raw = np.asarray(times, dtype=np.float64)
    e_raw = np.asarray(events, dtype=int)
    order = np.argsort(t_raw)
    t, e = t_raw[order], e_raw[order]

    uniq = np.unique(t[(e == 1) & (t <= tau)])
    S = 1.0
    prev_t = 0.0
    rmst = 0.0
    surv_vals = [1.0]
    time_pts = [0.0]
    at_risk_list, d_list = [], []

    for ut in uniq:
        at_risk = int(np.sum(t >= ut))
        d_ev = int(np.sum((t == ut) & (e == 1)))
        rmst += S * (ut - prev_t)
        S *= 1.0 - d_ev / at_risk
        prev_t = float(ut)
        surv_vals.append(S)
        time_pts.append(prev_t)
        at_risk_list.append(at_risk)
        d_list.append(d_ev)

    rmst += S * (tau - prev_t)
    var = 0.0
    K = len(uniq)
    if K > 0:
        seg_areas = [surv_vals[i] * (time_pts[i + 1] - time_pts[i]) for i in range(K)]
        seg_areas.append(surv_vals[K] * (tau - time_pts[K]))
        cum_area = np.cumsum(seg_areas[::-1])[::-1]
        for j in range(K):
            nj, dj = at_risk_list[j], d_list[j]
            if nj > dj:
                var += (cum_area[j + 1] ** 2) * dj / (nj * (nj - dj))
    return float(rmst), float(var)


def accuracy_gated_rmst(
    times: np.ndarray,
    correct_flags: np.ndarray,
    is_planted_error: np.ndarray,
    human_accepted: np.ndarray,
    tau: float = 60.0,
    max_overreliance: float = 0.20,
) -> Dict[str, object]:
    """Evaluate Accuracy-Gated RMST-TTHUE with mandatory Overreliance ceiling.

    Incorrect classifications (including fast acceptance of a planted-error artifact)
    are right-censored at tau so fluency-driven overreliance cannot game verification speed.
    """
    t = np.asarray(times, dtype=np.float64)
    correct = np.asarray(correct_flags, dtype=bool)
    planted = np.asarray(is_planted_error, dtype=bool)
    accepted = np.asarray(human_accepted, dtype=bool)

    gated_events = (t <= tau) & correct
    gated_times = np.where(gated_events, t, tau)
    rmst, var = kaplan_meier_rmst(gated_times, gated_events.astype(int), tau=tau)

    n_planted = int(np.sum(planted))
    overreliance_rate = float(np.sum(planted & accepted) / n_planted) if n_planted > 0 else 0.0
    censoring_rate = float(1.0 - np.mean(gated_events))

    return {
        "accuracy_gated_rmst": rmst,
        "rmst_se": float(np.sqrt(max(var, 0.0))),
        "censoring_rate": censoring_rate,
        "overreliance_rate": overreliance_rate,
        "passes_overreliance_gate": bool(overreliance_rate <= max_overreliance),
    }


def paired_crossover_test(
    control_times: np.ndarray,
    treated_times: np.ndarray,
    alpha: float = 0.05,
) -> Dict[str, float]:
    """Two-sided paired t test of control minus treatment, one pair per reader.

    This tests the mean difference without modeling sequence or carryover.
    Identical pairs get a conservative no-evidence convention (t=0, p=1).
    The zero-width interval in that case only describes the observed data.
    A nonzero constant shift has no estimable t statistic and raises ValueError.
    """
    c = np.asarray(control_times, dtype=np.float64)
    tr = np.asarray(treated_times, dtype=np.float64)
    if c.ndim != 1 or c.shape != tr.shape or c.size < 2:
        raise ValueError("Expected matching one-dimensional samples of length >= 2.")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be strictly between 0 and 1.")
    if not (np.isfinite(c).all() and np.isfinite(tr).all()):
        raise ValueError("Paired observations must be finite.")

    n = c.size
    df = n - 1
    with np.errstate(over="ignore", invalid="ignore"):
        diffs = c - tr
        mean_delta = float(np.mean(diffs))
        se = float(np.std(diffs, ddof=1) / np.sqrt(n))
    if not np.isfinite([mean_delta, se]).all():
        raise ValueError("Nonfinite paired statistics. Rescale the data.")
    if not np.any(diffs):
        t_stat, p_val = 0.0, 1.0
    else:
        # A decimal shift can acquire spurious variation during subtraction.
        noise = 2 * np.finfo(float).eps * np.maximum(np.abs(c), np.abs(tr))
        if se == 0 or np.max(diffs - noise) <= np.min(diffs + noise):
            raise ValueError("Nonzero paired differences have no resolvable variation.")
        t_stat = mean_delta / se
        p_val = float(2.0 * stats.t.sf(abs(t_stat), df=df))
    t_crit = float(stats.t.isf(alpha / 2.0, df=df))
    if not np.isfinite(t_crit):
        raise ValueError("alpha too small for a finite critical value.")
    return {
        "n_experts": n,
        "df": df,
        "delta_rmst": mean_delta,
        "se": se,
        "t_stat": float(t_stat),
        "p_value": p_val,
        "ci_low": mean_delta - t_crit * se,
        "ci_high": mean_delta + t_crit * se,
    }
