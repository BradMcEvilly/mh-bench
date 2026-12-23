[![DOI](https://zenodo.org/badge/github/1508887107.svg)](https://doi.org/10.5281/zenodo.25574278)

- **Software DOI (`mh-bench v2.0.0`):** `10.5281/zenodo.25574278` (https://doi.org/10.5281/zenodo.25574278)
- **White Paper DOI (`v2.0-rc3`):** `10.5281/zenodo.25574365` (https://doi.org/10.5281/zenodo.25574365)

# mh-bench v2.0 — Machine Hermeneutics Verification Suite

Official deterministic reference implementation and automated `pytest` autograder companion to *Machine Hermeneutics, Second Edition* and the *Machine Hermeneutics Laboratory Manual*.

## Core Modules
- `mh_bench.spherical_pi`: Theorem 4.1 FP64-wrapped gain-weighted Spherical $\Pi_M$ projection with architecture-resolved effective gains (explicitly handling Gemma-2/3 `1 + w` RMSNorm offsets), LayerNorm mean-invariance, mandatory minimum rotation angle enforcement ($\theta \ge \pi/8$), and multi-layer SwiGLU bleed tracking.
- `mh_bench.stats_fdr`: Benjamini–Yekutieli (BY) FDR under superposition with harmonic penalty $H_m$ reporting, Empirical Bayes local-FDR sensitivity checks, and Correlated-Stage Bayesian PPV calculus.
- `mh_bench.rmst_tthue`: Nonparametric Kaplan–Meier RMST with Greenwood variance, Accuracy-Gated RMST-TTHUE with mandatory Overreliance Rate ceiling ($\text{OR} \le 20\%$), and Paired Within-Subject Crossover inference.
- `mh_bench.escrow`: SHA-256 cryptographic artifact pinning and preregistration escrow verification to prevent Checkpoint Bait-and-Switch.

## Quick Start
```bash
pip install -e ".[dev]"
pytest
```
