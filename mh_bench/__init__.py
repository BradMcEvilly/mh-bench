"""mh-bench v2.0: Machine Hermeneutics Institutional Verification Suite."""

from .spherical_pi import (
    resolve_effective_gain,
    compute_gain_weighted_basis,
    SphericalPiWrapper,
    rmsnorm,
    to_bf16,
)
from .stats_fdr import (
    benjamini_yekutieli_fdr,
    cascaded_ppv,
    estimate_cross_stage_fp_conditional,
)
from .rmst_tthue import (
    kaplan_meier_rmst,
    accuracy_gated_rmst,
    paired_crossover_test,
)
from .escrow import (
    create_preregistration_manifest,
    verify_escrow_manifest,
)

__version__ = "2.0.0"
