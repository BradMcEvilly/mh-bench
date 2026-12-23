"""Chapter 13 Automated Gate (pytest & unittest compatible): Cryptographic Escrow."""

import tempfile
import unittest
from pathlib import Path
from mh_bench.escrow import create_preregistration_manifest, verify_escrow_manifest


class TestEscrow(unittest.TestCase):
    def test_escrow_pinning_and_bait_and_switch_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            weights_stub = tmp_path / "model_weights.bin"
            harness_stub = tmp_path / "harness.yaml"
            manifest_path = tmp_path / "escrow_manifest.json"

            weights_stub.write_bytes(b"frozen-fp16-checkpoint-v2")
            harness_stub.write_text("harness: mini-swe-agent-v3.1.0\n", encoding="utf-8")

            create_preregistration_manifest(
                config={"tier": "2A", "max_h100_hours": 3000},
                artifact_paths=[weights_stub, harness_stub],
                output_path=manifest_path,
            )
            self.assertTrue(verify_escrow_manifest(manifest_path)["valid"])

            # Simulate post-certification Checkpoint Bait-and-Switch
            weights_stub.write_bytes(b"silently-quantized-int4-checkpoint")
            check = verify_escrow_manifest(manifest_path)
            self.assertFalse(check["valid"])
            self.assertTrue(any("modified:" in m for m in check["mismatches"]))


if __name__ == "__main__":
    unittest.main()
