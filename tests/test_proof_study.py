"""Deterministic software checks only. No participant data."""

import unittest
from collections import Counter
from examples.proof_understanding.study import schedule, corpus, analyze, interval, B


class Checks(unittest.TestCase):
    def test_assets(self):
        self.assertEqual(len(corpus()[1]), 8)

    def test_plan(self):
        plan = list(schedule(13))
        self.assertEqual(len(plan), B * 3)
        for arm in "FRA":
            entries = [p for p in plan if p["arm"] == arm]
            for k in range(4):
                self.assertEqual(
                    len(Counter((p["order"][k], p["styles"][k]) for p in entries)), 8
                )
                self.assertEqual(
                    set(
                        Counter(
                            (p["order"][k], p["styles"][k]) for p in entries
                        ).values()
                    ),
                    {B // 8},
                )
            self.assertEqual(
                set(
                    Counter(
                        (i, j) for p in entries for i, j in zip(p["order"], p["truth"])
                    ).values()
                ),
                {B // 2},
            )

    def test_degenerate(self):
        self.assertEqual(interval([0, 0], 0.05)["decision"], "degenerate")

    def test_pipeline(self):
        rows = []
        for p in schedule(1, 16):
            for i, f in enumerate(p["order"]):
                rows.append(
                    dict(
                        audit_truth=p["truth"][i],
                        confidence="",
                        pid=p["block"] + str(p["slot"]),
                        block=p["block"],
                        slot=str(p["slot"]),
                        arm=p["arm"],
                        period=i + 1,
                        family="f" + f,
                        style=p["styles"][i],
                        transfer=0,
                        boundary=0,
                        reconstruct=0,
                        answer="timeout",
                        seconds=60,
                        missing=0,
                    )
                )
        o = analyze(rows[::-1], 1, 16)
        self.assertEqual(len(o["secondary"]), 9)
        self.assertEqual(o["primary"]["AR"]["decision"], "degenerate")
        self.assertEqual(o["arms"]["R"]["accuracy_gated_rmst"], 60)
        with self.assertRaises(ValueError):
            analyze(rows[:-1], 1, 16)
        with self.assertRaises(ValueError):
            analyze(rows + rows[:1], 1, 16)
        rows[0]["arm"] = "bad"
        with self.assertRaises(ValueError):
            analyze(rows, 1, 16)

    def test_alignment(self):
        rows = []
        for p in schedule(3, 16):
            for i, f in enumerate(p["order"]):
                rows.append(
                    dict(
                        audit_truth=p["truth"][i],
                        confidence="",
                        pid=p["block"] + str(p["slot"]),
                        block=p["block"],
                        slot=str(p["slot"]),
                        arm=p["arm"],
                        period=i + 1,
                        family="f" + f,
                        style=p["styles"][i],
                        transfer=int(p["arm"] == "A" and int(p["block"][-1]) % 2 == 0),
                        boundary=0,
                        reconstruct=0,
                        answer="yes" if p["truth"][i] == "1" else "no",
                        seconds=12,
                        missing=0,
                    )
                )
        out = analyze(rows[::-1], 3, 16)
        self.assertEqual(out["primary"]["AR"]["delta"], 0.5)
        self.assertEqual(out["primary"]["AR"]["decision"], "benefit")
        self.assertEqual(out["arms"]["R"]["audit"], 1)
        self.assertEqual(out["arms"]["A"]["accuracy_gated_rmst"], 12)
        self.assertEqual(out["arms"]["A"]["overreliance_rate"], 0)

    def test_diagnostics(self):
        from examples.proof_understanding.sensitivity import diagnostics

        rows = []
        for p in schedule(4, 32):
            for i, f in enumerate(p["order"]):
                rows.append(
                    dict(
                        audit_truth=p["truth"][i],
                        confidence="",
                        pid=p["block"] + str(p["slot"]),
                        block=p["block"],
                        slot=str(p["slot"]),
                        arm=p["arm"],
                        period=i + 1,
                        family="f" + f,
                        style=p["styles"][i],
                        transfer=int(p["arm"] == "A" and f == "1"),
                        boundary=0,
                        reconstruct=0,
                        answer="yes",
                        seconds=10,
                        missing=int(p["arm"] == "R" and f == "1"),
                    )
                )
        out = diagnostics(rows[::-1], 4, 32, 20)
        self.assertEqual(out["AR"]["low_missing"]["delta"], 0.0)
        self.assertEqual(out["AR"]["drop_f1"][0], 0.0)
        self.assertEqual(out["AR"]["only_f1"][0], 1.0)
        self.assertEqual(out["audit"]["A"]["capped_seconds"], [35.0] * 3)
        self.assertEqual(out["audit"]["AR"]["false_accept"], [0.0] * 3)


class AuditChecks(unittest.TestCase):
    @staticmethod
    def records():
        for p in schedule(17, 32):
            for i, f in enumerate(p["order"]):
                yield dict(
                    pid=p["block"] + str(p["slot"]),
                    block=p["block"],
                    slot=str(p["slot"]),
                    arm=p["arm"],
                    period=i + 1,
                    family="f" + f,
                    style=p["styles"][i],
                    transfer=1,
                    boundary=0,
                    reconstruct=0,
                    answer="no",
                    seconds=45,
                    missing=0,
                    audit_truth=p["truth"][i],
                    confidence="75",
                )

    def test_exposure_and_loss(self):
        rows = list(self.records())
        rows[0].update(audit_truth="", answer="", seconds="")
        out = analyze(rows, 17, 32)
        self.assertFalse(out["audit_complete"])
        self.assertEqual(out["arms"]["A"]["brier"], 0.0625)
        self.assertNotIn("speed_eligible", out["arms"]["F"])
        self.assertTrue(out["secondary"]["RF_audit"]["withheld"])
        self.assertEqual(len(out["secondary"]), 9)
        for r in rows:
            if r["arm"] == "F":
                r.update(transfer=0, missing=1, confidence="")
        self.assertTrue(analyze(rows, 17, 32)["primary"]["AF"]["fragile"])

    def test_wrong_stimulus_and_bad_confidence(self):
        for field, value in (
            ("confidence", "nan"),
            ("confidence", "110"),
            ("transfer", 0.5),
            ("audit_truth", "bad"),
            ("seconds", "inf"),
            ("pid", ""),
        ):
            rows = list(self.records())
            rows[0][field] = value
            with self.assertRaises(ValueError):
                analyze(rows, 17, 32)

    def test_reference_calculations(self):
        import numpy as np
        from scipy import stats
        from examples.proof_understanding.design_check import required_blocks

        self.assertEqual(
            [required_blocks(s) for s in (0.32, 0.4, 0.5)], [192, 288, 464]
        )
        self.assertEqual(interval([0.1] * 20, 0.05)["decision"], "degenerate")
        rows = list(self.records())
        rng = np.random.default_rng(88)
        for row in rows:
            row.update(
                transfer=int(rng.random() < 0.6),
                boundary=int(rng.random() < 0.45),
                reconstruct=int(rng.random() < (0.7 if row["arm"] == "R" else 0.3)),
            )
        result = analyze(rows[::-1], 17, 32)

        def arm(a):
            return (
                np.array([r["transfer"] for r in rows if r["arm"] == a])
                .reshape(-1, 4)
                .mean(1)
            )

        low, high = stats.ttest_rel(arm("A"), arm("R")).confidence_interval(
            1 - 0.05 / 3
        )
        np.testing.assert_allclose(
            [result["primary"]["AR"][k] for k in ("lo", "hi")], [low, high]
        )
        # false_discovery_control was introduced after the project's SciPy minimum.
        if hasattr(stats, "false_discovery_control"):
            sec = list(result["secondary"].values())
            adjusted = stats.false_discovery_control([r["p"] for r in sec], method="by")
            np.testing.assert_array_equal(
                [r["BY_rejected"] for r in sec], adjusted <= 0.05
            )

    def test_randomization_and_first_order_balance(self):
        counts = Counter()
        for p in schedule(40):
            counts.update(zip(p["order"], p["order"][1:]))
        self.assertEqual(len(counts), 12)
        self.assertEqual(len(set(counts.values())), 1)
        self.assertEqual(len(list(schedule(40, 16))), 48)

    def test_demo_freeze_refused(self):
        from examples.proof_understanding.freeze import check_private

        bank, _ = corpus()
        with self.assertRaisesRegex(ValueError, "public demo"):
            check_private([{"transfer": "  " + bank[0]["transfer"].upper()}])

    def test_plan_replay_and_tamper(self):
        import csv
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from examples.proof_understanding.freeze import validate_schedule

        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "seed.txt").write_text("77")
            allocation = list(schedule(77))
            with (folder / "allocation.csv").open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(allocation[0]))
                writer.writeheader()
                writer.writerows(allocation)
            validate_schedule(folder)
            (folder / "seed.txt").write_text("78")
            with self.assertRaisesRegex(ValueError, "allocation"):
                validate_schedule(folder)
