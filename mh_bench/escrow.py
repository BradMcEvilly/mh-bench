"""Chapter 13: Cryptographic Artifact Pinning & Third-Party Preregistration Escrow."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Union


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def create_preregistration_manifest(
    config: Dict[str, object],
    artifact_paths: List[Union[str, Path]],
    output_path: Union[str, Path],
) -> Dict[str, object]:
    """Create a canonical SHA-256 preregistration escrow manifest prior to Tier 2 execution."""
    artifacts: Dict[str, str] = {}
    for p_raw in artifact_paths:
        p = Path(p_raw)
        if not p.is_file():
            raise FileNotFoundError(f"Cannot pin missing artifact: {p}")
        artifacts[str(p)] = _sha256_file(p)

    payload = {
        "schema_version": "mh-bench-escrow-2.0",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "config": config,
        "artifacts_sha256": artifacts,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload["manifest_digest_sha256"] = hashlib.sha256(canonical).hexdigest()

    out = Path(output_path)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return payload


def verify_escrow_manifest(manifest_path: Union[str, Path]) -> Dict[str, object]:
    """Verify manifest integrity and detect Checkpoint Bait-and-Switch or harness edits."""
    mp = Path(manifest_path)
    data = json.loads(mp.read_text(encoding="utf-8"))
    recorded_digest = data.pop("manifest_digest_sha256", None)
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    recomputed_digest = hashlib.sha256(canonical).hexdigest()

    mismatches: List[str] = []
    if recorded_digest != recomputed_digest:
        mismatches.append("manifest_digest_sha256")

    for p_str, expected_hash in data.get("artifacts_sha256", {}).items():
        p = Path(p_str)
        if not p.is_file():
            mismatches.append(f"missing:{p_str}")
        elif _sha256_file(p) != expected_hash:
            mismatches.append(f"modified:{p_str}")

    return {
        "valid": len(mismatches) == 0,
        "mismatches": mismatches,
        "manifest_digest_sha256": recomputed_digest,
    }
