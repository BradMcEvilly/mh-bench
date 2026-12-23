"""Phase 1 / Consensus Test U-01: Live PyTorch & Hugging Face Forward-Hook Adapter.

Attaches Theorem 4.1 FP64-wrapped Gain-Weighted Spherical Pi_M interventions directly to
live Hugging Face RMSNorm modules (Gemma-2/3, Llama-3, Qwen, Mistral), prevents premature
BF16 downcasting prior to normalization, records downstream layer l+1..l+m bleed envelopes,
and exports SHA-256 escrowed telemetry JSON.
"""

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple, Union
import json
import numpy as np

from .spherical_pi import SphericalPiWrapper, rmsnorm
from .escrow import create_preregistration_manifest


def detect_rmsnorm_arch(norm_module: Any) -> str:
    """Auto-detect RMSNorm gain convention from module class name.

    Hugging Face Gemma2RMSNorm / Gemma3RMSNorm initialize `weight` to zeros and
    apply `output * (1.0 + weight.float())`, whereas Llama/Qwen/Mistral use `weight` directly.
    """
    cls_name = type(norm_module).__name__.lower()
    if "gemma2" in cls_name or "gemma3" in cls_name or "gemma" in cls_name:
        return "gemma2"
    if any(k in cls_name for k in ("llama", "qwen", "mistral", "rms")):
        return "standard"
    raise ValueError(f"Cannot infer RMSNorm gain convention for module class {type(norm_module).__name__!r}")


def _to_numpy_fp64(tensor: Any) -> np.ndarray:
    """Convert a PyTorch Tensor (including BFloat16) or NumPy array safely to FP64 NumPy."""
    if hasattr(tensor, "detach"):
        import torch
        return tensor.detach().to(device="cpu", dtype=torch.float64).numpy()
    return np.asarray(tensor, dtype=np.float64)


def _from_numpy_like(arr: np.ndarray, ref_tensor: Any) -> Any:
    """Convert FP64 NumPy array back to the dtype/device of ref_tensor (PyTorch or NumPy)."""
    if hasattr(ref_tensor, "detach"):
        import torch
        return torch.from_numpy(arr).to(device=ref_tensor.device, dtype=ref_tensor.dtype)
    return arr.astype(ref_tensor.dtype)


@dataclass
class LayerBleedRecord:
    layer_offset: int
    layer_index: int
    max_abs_drift: float
    mean_l2_bleed: float
    mean_rel_bleed: float


class SphericalPiHookController:
    """Manages Theorem 4.1 FP64-wrapped intervention + U-01 downstream bleed capture.

    Works natively with PyTorch/Hugging Face `nn.Module` layers implementing
    `register_forward_hook`, as well as lightweight NumPy mock layers for CI testing.
    """

    def __init__(
        self,
        target_layer_idx: int,
        norm_modules: Dict[int, Any],
        W_P: np.ndarray,
        theta: float = np.pi / 4.0,
        seed: int = 20261222,
        arch_override: Optional[str] = None,
        eps: float = 1e-6,
    ):
        if target_layer_idx not in norm_modules:
            raise KeyError(f"target_layer_idx={target_layer_idx} missing from norm_modules.")
        self.target_layer_idx = target_layer_idx
        self.norm_modules = norm_modules
        self.theta = float(theta)
        self.eps = float(eps)

        target_mod = norm_modules[target_layer_idx]
        self.arch = arch_override or detect_rmsnorm_arch(target_mod)
        raw_weight = _to_numpy_fp64(target_mod.weight)
        self.wrapper = SphericalPiWrapper(W_P, raw_weight, arch=self.arch, eps=self.eps)

        rng = np.random.default_rng(seed)
        self.u1, self.u2 = self.wrapper.sample_nullspace_plane(rng)

        self._handles: List[Any] = []
        self._mode: str = "clean"
        self._clean_post_norm: Dict[int, np.ndarray] = {}
        self._intervened_post_norm: Dict[int, np.ndarray] = {}

    def _make_target_hook(self) -> Callable:
        def hook_fn(module: Any, inputs: Tuple[Any, ...], output: Any) -> Any:
            h_in = inputs[0]
            h64 = _to_numpy_fp64(h_in)
            orig_shape = h64.shape
            h2d = h64.reshape(-1, orig_shape[-1])

            if self._mode == "clean":
                # Compute exact FP64 post-norm readout for clean baseline comparison
                y_clean = rmsnorm(h2d, self.wrapper.gamma_eff, eps=self.eps)
                self._clean_post_norm[self.target_layer_idx] = y_clean @ self.wrapper.W_P
                return output

            # Intervened mode: execute Theorem 4.1 FP64 projection BEFORE RMSNorm
            h_rot_2d = self.wrapper.intervene(h2d, self.u1, self.u2, theta=self.theta)
            y_rot_2d = rmsnorm(h_rot_2d, self.wrapper.gamma_eff, eps=self.eps)
            self._intervened_post_norm[self.target_layer_idx] = y_rot_2d @ self.wrapper.W_P
            y_rot = y_rot_2d.reshape(orig_shape)
            return _from_numpy_like(y_rot, output)

        return hook_fn

    def _make_observer_hook(self, layer_idx: int) -> Callable:
        def hook_fn(module: Any, inputs: Tuple[Any, ...], output: Any) -> Any:
            y64 = _to_numpy_fp64(output)
            y2d = y64.reshape(-1, y64.shape[-1])
            proj = y2d @ self.wrapper.W_P
            if self._mode == "clean":
                self._clean_post_norm[layer_idx] = proj
            else:
                self._intervened_post_norm[layer_idx] = proj
            return output

        return hook_fn

    def attach(self) -> None:
        self.detach()
        for idx, mod in sorted(self.norm_modules.items()):
            fn = self._make_target_hook() if idx == self.target_layer_idx else self._make_observer_hook(idx)
            self._handles.append(mod.register_forward_hook(fn))

    def detach(self) -> None:
        for h in self._handles:
            h.remove()
        self._handles.clear()

    def set_mode(self, mode: str) -> None:
        if mode not in {"clean", "intervene"}:
            raise ValueError(f"Mode must be 'clean' or 'intervene', got {mode!r}")
        self._mode = mode

    def compute_u01_bleed_envelope(self) -> List[LayerBleedRecord]:
        """Compute immediate layer-l drift and downstream layers l+1..l+m bleed."""
        records: List[LayerBleedRecord] = []
        for idx in sorted(self.norm_modules.keys()):
            if idx not in self._clean_post_norm or idx not in self._intervened_post_norm:
                raise RuntimeError(f"Missing clean or intervened activations for layer {idx}.")
            yc = self._clean_post_norm[idx]
            yi = self._intervened_post_norm[idx]
            diff = yi - yc
            max_abs = float(np.max(np.abs(diff)))
            l2_diff = np.linalg.norm(diff, axis=-1)
            l2_base = np.maximum(np.linalg.norm(yc, axis=-1), 1e-12)
            records.append(
                LayerBleedRecord(
                    layer_offset=idx - self.target_layer_idx,
                    layer_index=idx,
                    max_abs_drift=max_abs,
                    mean_l2_bleed=float(np.mean(l2_diff)),
                    mean_rel_bleed=float(np.mean(l2_diff / l2_base)),
                )
            )
        return records

    def export_escrowed_telemetry(
        self,
        model_id: str,
        telemetry_path: Union[str, Path],
        manifest_path: Union[str, Path],
    ) -> Dict[str, object]:
        """Write U-01 bleed telemetry JSON and pin it with a SHA-256 escrow manifest."""
        records = [asdict(r) for r in self.compute_u01_bleed_envelope()]
        payload = {
            "consensus_test": "U-01",
            "model_id": model_id,
            "arch": self.arch,
            "target_layer_idx": self.target_layer_idx,
            "theta_rad": self.theta,
            "condition_number": self.wrapper.diag.condition_number,
            "bleed_envelope": records,
        }
        t_path = Path(telemetry_path)
        t_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        manifest = create_preregistration_manifest(
            config={"consensus_test": "U-01", "model_id": model_id, "arch": self.arch},
            artifact_paths=[t_path],
            output_path=manifest_path,
        )
        return {"telemetry": payload, "manifest": manifest}
