"""Create a private release manifest from the root of a clean source checkout."""

import csv
import hashlib
from pathlib import Path
import subprocess
import sys

from mh_bench import escrow, rmst_tthue, stats_fdr
from .study import B, ROOT, check, corpus, schedule, verify

BASE = ROOT.parents[1]
SOURCES = (
    "SPEC.md",
    "AUDIT.md",
    "Proofs.lean",
    "lean-toolchain",
    "study.py",
    "items.json",
    "freeze.py",
    "sensitivity.py",
    "scores-template.csv",
    "design_check.py",
    "__init__.py",
)
PRIVATE = (
    "lean-check.txt",
    "allocation.csv",
    "seed.txt",
    "review.json",
    "environment.txt",
    "pilot-decision.md",
    "ui-bundle.zip",
)
# The published fixture cannot be used as a confidential assessment.
DEMO_TRANSFERS = {
    "97405a56c0923f9f807aa8f2e3f754e1cc9548bf8d2396ca8b778cbf4771784f",
    "aa419cbd0a2c2d56ddf02ae6c30ee79039a89fd4f2cf83fa3adc2fcb25dcd08c",
    "de90bf246cd009e0b9edbdb9f29b906c402589c70d1011c277874dd008a95db6",
    "cc59f46d2ee76dc566c1de4b9966c46d4f349f43d7afcbacd83eae04463617a5",
}


def check_private(bank):
    for item in bank:
        prompt = " ".join(item["transfer"].casefold().split()).encode()
        check(
            hashlib.sha256(prompt).hexdigest() not in DEMO_TRANSFERS,
            "public demo items cannot be registered for confirmation",
        )


def validate_schedule(folder):
    seed = int((folder / "seed.txt").read_text())
    with (folder / "allocation.csv").open(newline="", encoding="utf8") as f:
        saved = list(csv.DictReader(f))
    expected = [{k: str(v) for k, v in row.items()} for row in schedule(seed)]
    check(saved == expected, "allocation does not match seed and protocol")


def main(args):
    check(Path.cwd() == BASE, "run from repository root")
    folder = Path("examples/proof_understanding/private")
    dest = folder / "manifest.json"
    mode, *rest = args
    if mode == "verify" and len(rest) == 1:
        receipt = escrow.verify_escrow_manifest(dest)
        check(
            receipt["valid"] and receipt["manifest_digest_sha256"] == rest[0],
            "escrow or independent digest mismatch",
        )
        print("Digest and listed artifacts match")
        return
    check(mode == "create" and not rest, "choose create or verify EXTERNAL_DIGEST")
    check(not dest.exists(), "use a fresh directory")
    bank, _ = corpus()
    check_private(bank)
    check(
        not subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=no"]
        ),
        "commit reviewed changes to a private checkout before freezing",
    )
    validate_schedule(folder)
    verify()
    paths = [ROOT.relative_to(BASE) / x for x in SOURCES] + [
        folder / x for x in PRIVATE
    ]
    paths += [Path("pyproject.toml"), Path("tests/test_proof_study.py")]
    paths += [
        Path(m.__file__).resolve().relative_to(BASE)
        for m in (escrow, rmst_tthue, stats_fdr)
    ]
    config = dict(
        blocks=B,
        margin=0.10,
        alpha=0.05,
        by_q=0.05,
        tau=60,
        ref=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    )
    print(
        escrow.create_preregistration_manifest(config, paths, dest)[
            "manifest_digest_sha256"
        ]
    )


if __name__ == "__main__":
    main(sys.argv[1:])
