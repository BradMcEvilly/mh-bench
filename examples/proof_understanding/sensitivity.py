"""Secondary diagnostics for complete audit exposure. Check exposure logs separately."""

import csv, sys, json
import numpy as np
from .study import B, PAIRS, analyze, interval, schedule, check


def diagnostics(rows, seed, blocks=B, reps=10000):
    summary = analyze(rows, seed, blocks)
    plan = {(p["block"], str(p["slot"])): p for p in schedule(seed, blocks)}
    lookup = {(r["block"], r["slot"], int(r["period"]) - 1): r for r in rows}
    cells = {}
    arms = {k: [] for k in "FRA"}
    for (block, slot), p in plan.items():
        cells.setdefault((block[0], p["order"], p["styles"]), set()).add(block)
        values = []
        for j in range(4):
            r = lookup[block, slot, j]
            true = p["truth"][j] == "1"
            yes = r["answer"] == "yes"
            timeout = r["answer"] == "timeout"
            correct = (yes == true) and not timeout
            values.append(
                [
                    int(r["transfer"]),
                    int(r["missing"]),
                    int(r["reconstruct"]),
                    int(p["order"][j]),
                    int(p["styles"][j] == "a"),
                    int(block[0]),
                    float(r["seconds"]) if correct else 60.0,
                    2 * (yes and not true),
                    2 * (yes and true),
                    int(timeout),
                ]
            )
        arms[p["arm"]].append(values)
    x = {a: np.array(v) for a, v in arms.items()}
    block_ids = sorted(set(b for b, s in plan))
    groups = np.array(
        [[block_ids.index(b) for b in sorted(bs)] for bs in cells.values()]
    )
    check(
        groups.shape == (16, blocks // 16) and blocks >= 32, "incomplete design cells"
    )
    out = {}

    def estimate(d, alpha=0.05):
        r = interval(d, alpha)
        return [r["delta"], r["lo"], r["hi"]]

    for pair in PAIRS:
        a, b = (x[k] for k in pair)
        diff = a[:, :, 0] - b[:, :, 0]
        d = diff.mean(axis=1)
        se = float(np.sqrt(np.var(d[groups], axis=1, ddof=1).mean() / blocks))
        results = {
            "cell_se": se,
            "period1": estimate(diff[:, 0]),
            "transfer_minus_reconstruction": estimate(
                d - (a[:, :, 2] - b[:, :, 2]).mean(axis=1)
            ),
            "low_missing": interval(d - b[:, :, 1].mean(axis=1), 0.05 / 3),
            "high_missing": interval(d + a[:, :, 1].mean(axis=1), 0.05 / 3),
        }
        for i in range(1, 5):
            m = a[:, :, 3] == i
            results["only_f" + str(i)] = estimate(diff[m])
            results["drop_f" + str(i)] = estimate(
                diff[~m].reshape(blocks, 3).mean(axis=1)
            )
        for i in [0, 1]:
            results["stratum" + str(i)] = estimate(d[a[:, 0, 5] == i])
            results["style_" + ("a" if i else "b")] = estimate(
                diff[a[:, :, 4] == i].reshape(blocks, 2).mean(axis=1)
            )
        out[pair] = results
    if not summary["audit_complete"]:
        out["audit"] = None
        return out
    rng = np.random.Generator(np.random.PCG64(seed + 1))
    matrix = np.stack([x[k][:, :, 6:].mean(axis=1) for k in "FRA"], axis=1)
    sim = []
    for start in range(0, reps, 100):
        size = min(100, reps - start)
        idx = np.concatenate(
            [rng.choice(g, (size, len(g)), replace=True) for g in groups], axis=1
        )
        sim.append(matrix[idx].mean(axis=1))
    boot = np.concatenate(sim)
    out["audit"] = {}
    for key in ["F", "R", "A", *PAIRS]:
        v = boot[:, "FRA".index(key[0]), :]
        point = matrix[:, "FRA".index(key[0]), :].mean(axis=0)
        if len(key) == 2:
            v = v - boot[:, "FRA".index(key[1]), :]
            point = point - matrix[:, "FRA".index(key[1]), :].mean(axis=0)
        out["audit"][key] = {
            label: [float(point[i]), *np.quantile(v[:, i], [0.025, 0.975]).tolist()]
            for i, label in enumerate(
                ["capped_seconds", "false_accept", "true_accept", "timeout"]
            )
        }
    return out


if __name__ == "__main__":
    with open(sys.argv[2], encoding="utf8", newline="") as f:
        print(
            json.dumps(
                diagnostics(list(csv.DictReader(f)), int(sys.argv[1])),
                indent=2,
                allow_nan=False,
            )
        )
