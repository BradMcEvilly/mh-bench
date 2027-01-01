[![mh-bench v2.0.0 software DOI](https://zenodo.org/badge/github/1508887107.svg)](https://github.com/BradMcEvilly/mh-bench/releases/tag/v2.0.0)

- **Software** [mh-bench v2.0.0](https://github.com/BradMcEvilly/mh-bench/releases/tag/v2.0.0) · DOI `10.5281/zenodo.25574278`
- **White paper** [Machine Hermeneutics v2.0-rc3 (PDF)](https://deepsweep.ai/research/machine-hermeneutics-v2.0-rc3.pdf) · DOI `10.5281/zenodo.25574365`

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

## Proof comprehension study

[Protocol and usage](examples/proof_understanding/SPEC.md) ·
[Adversarial audit and planning simulations](examples/proof_understanding/AUDIT.md)

This source-checkout example holds formal correctness fixed and varies the explanation
given to human readers. The public examples include answer keys. Use fresh, private
items and a separate pilot before collecting confirmatory data. No reader results
are included.

`paired_crossover_test` uses a two-sided paired t test. Identical inputs now
return a conservative t = 0 and p = 1. A nonzero constant shift, unresolvable
variation or invalid sample raises `ValueError`. The helper does not adjust for
sequence or period effects.
