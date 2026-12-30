"""Offline helpers. Never expose the allocation table or answer key to a participant."""

from pathlib import Path
import csv, json, re, sys, hashlib, subprocess
import numpy as np
from scipy.stats import t
from mh_bench.stats_fdr import benjamini_yekutieli_fdr
from mh_bench.rmst_tthue import accuracy_gated_rmst

ROOT = Path(__file__).resolve().parent
PROOFS = ROOT / "Proofs.lean"
SHA = "22fba7313ad6312fb701e61898b86f2b39ba5fa5abc0f3f767597a9ce1747bba"
ORDERS = ("1243", "2314", "3421", "4132")
PAIRS = ("AR", "RF", "AF")
FIELDS = ("transfer", "boundary", "reconstruct", "audit")
B = 304


def check(ok, message):
    if not ok:
        raise ValueError(message)


def corpus():
    check(
        hashlib.sha256(PROOFS.read_bytes()).hexdigest() == SHA, "unreviewed proof file"
    )
    code = PROOFS.read_text(encoding="utf8")
    bank = json.loads((ROOT / "items.json").read_text(encoding="utf8"))
    check([x["id"] for x in bank] == ["f1", "f2", "f3", "f4"], "bank")
    chunks = {s.split()[1]: s for s in code.split("\n\n") if s.startswith("theorem ")}
    for item in bank:
        i = item["id"]
        left, right = [chunks[i + z].split(":=", 1)[0].split(" ", 2)[2] for z in "ab"]
        check(left == right, "different statement")
        lengths = [len(item[x].split()) for x in "RA"]
        check(max(lengths) / min(lengths) <= 1.05 and len(item["key"]) == 2, "matching")
    return bank, chunks


def verify():
    corpus()
    version = subprocess.check_output(["lean", "--version"], text=True)
    check(re.search(r"\bversion 4\.37\.1\b", version), "version mismatch")
    p = subprocess.run(
        ["lean", str(PROOFS)], text=True, capture_output=True, timeout=120
    )
    msg = p.stdout + "\n" + p.stderr
    print(version, msg)
    check(
        p.returncode == 0 and not re.search("warning|error", msg, re.I),
        "Lean diagnostics",
    )
    hits = re.findall(r"'(f[1-4][ab])' does not depend on any axioms", msg)
    check(
        sorted(hits) == [f"f{i}{z}" for i in range(1, 5) for z in "ab"],
        "axiom report mismatch",
    )


def schedule(seed, blocks=B):
    check(blocks % 16 == 0 and blocks > 0, "need complete cycles")
    rng = np.random.Generator(np.random.PCG64(seed))
    for level in [0, 1]:
        for cycle in range(blocks // 16):
            for offset, j in enumerate(rng.permutation(8)):
                order = ORDERS[j // 2]
                styles = ("abab", "baba")[j % 2]
                truth = ("1100", "0011")[((j // 2) + j % 2 + cycle) % 2]
                block = f"{level}-{8*cycle+offset:03d}"
                for slot, arm in enumerate(rng.permutation(list("FRA"))):
                    yield dict(
                        block=block,
                        slot=slot,
                        arm=str(arm),
                        order=order,
                        styles=styles,
                        truth=truth,
                    )


def interval(values, alpha):
    x = np.asarray(values, dtype=float)
    check(
        0 < alpha < 1 and x.ndim == 1 and len(x) >= 2 and np.all(np.isfinite(x)),
        "bad differences",
    )
    mean = float(x.mean())
    se = float(x.std(ddof=1) / np.sqrt(len(x)))
    if se == 0 or np.ptp(x) == 0:
        return dict(delta=mean, lo=None, hi=None, p=1.0, decision="degenerate")
    radius = float(t.ppf(1 - alpha / 2, len(x) - 1) * se)
    lo, hi = mean - radius, mean + radius
    rule = (
        "benefit"
        if lo > 0.1
        else (
            "harm"
            if hi < -0.1
            else "equivalent" if lo > -0.1 and hi < 0.1 else "inconclusive"
        )
    )
    return dict(
        delta=mean,
        lo=lo,
        hi=hi,
        p=float(2 * t.sf(abs(mean / se), len(x) - 1)),
        decision=rule,
    )


def analyze(rows, seed, blocks=B):
    rows = list(rows)
    plan = {(p["block"], str(p["slot"])): p for p in schedule(seed, blocks)}
    data = {}
    audit_complete = True
    confidence = {a: [] for a in "FRA"}
    ids = {}
    for r in rows:
        key = r["block"], r["slot"]
        check(key in plan, "unknown slot")
        p = plan[key]
        subject = r["pid"].strip()
        check(subject and subject == ids.setdefault(key, subject), "pid mismatch")
        pos = int(r["period"]) - 1
        check(
            0 <= pos < 4
            and r["family"] == "f" + p["order"][pos]
            and r["style"] == p["styles"][pos]
            and r["arm"] == p["arm"],
            "allocation mismatch",
        )
        idx = (key, pos)
        check(idx not in data, "duplicate")
        check(
            all(str(r[k]) in ("0", "1") for k in (*FIELDS[:3], "missing")),
            "nonbinary score",
        )
        missing = int(r["missing"])
        scores = [int(r[k]) for k in FIELDS[:3]]
        check(not missing or scores[0] == 0, "missing transfer must be coded zero")
        if r["confidence"] != "":
            prob = float(r["confidence"]) / 100
            check(not missing and 0 <= prob <= 1, "invalid confidence")
            confidence[p["arm"]].append((prob, scores[0]))
        # Blank truth = no verified exposure. Keep the primary outcome.
        if r["audit_truth"] == "":
            check(r["answer"] == r["seconds"] == "", "unexposed audit has a response")
            audit_complete = False
            elapsed = 60.0
        else:
            check(r["audit_truth"] == p["truth"][pos], "wrong audit stimulus")
            check(r["answer"] in ("yes", "no", "timeout"), "invalid answer")
            elapsed = float(r["seconds"])
            check(
                0 <= elapsed <= 60 and (r["answer"] != "timeout" or elapsed == 60),
                "audit time",
            )
        planted = p["truth"][pos] == "0"
        correct = r["answer"] == ("no" if planted else "yes")
        data[idx] = [
            *scores,
            int(correct),
            elapsed,
            int(planted),
            int(r["answer"] == "yes"),
            missing,
        ]
    check(
        len(data) == blocks * 12 and len(set(ids.values())) == len(plan),
        "incomplete or reused participant",
    )
    by = {a: [] for a in "FRA"}
    for key, p in plan.items():
        by[p["arm"]].append([data[key, pos] for pos in range(4)])
    x = {a: np.asarray(arr, float) for a, arr in by.items()}
    means = {a: arr.mean(axis=1) for a, arr in x.items()}
    output = dict(
        blocks=blocks, arms={}, primary={}, secondary={}, audit_complete=audit_complete
    )
    for a, arr in x.items():
        flat = arr.reshape(-1, 8)
        check(flat[:, 5].sum() == 2 * blocks, "planted denominator")
        conf = confidence[a]
        summary = dict(zip(FIELDS[:3], means[a].mean(axis=0)[:3].tolist()))
        summary.update(
            missing_transfer=float(flat[:, 7].mean()),
            confidence_n=len(conf),
            mean_confidence=float(np.mean([p for p, y in conf])) if conf else None,
            brier=float(np.mean([(p - y) ** 2 for p, y in conf])) if conf else None,
        )
        output["arms"][a] = summary
        if audit_complete:
            gate = accuracy_gated_rmst(
                flat[:, 4], flat[:, 3], flat[:, 5], flat[:, 6], tau=60
            )
            summary.update(
                audit=float(flat[:, 3].mean()),
                true_accept=float(flat[flat[:, 5] == 0, 6].mean()),
                timeout=float(
                    np.mean(
                        [row["answer"] == "timeout" for row in rows if row["arm"] == a]
                    )
                ),
                **{
                    k: float(gate[k])
                    for k in (
                        "overreliance_rate",
                        "censoring_rate",
                        "accuracy_gated_rmst",
                    )
                },
            )
            summary["speed_eligible"] = bool(
                gate["passes_overreliance_gate"]
                and summary["true_accept"] >= 0.8
                and summary["timeout"] <= 0.1
            )
    loss = [v["missing_transfer"] for v in output["arms"].values()]
    output["loss_flag"] = max(loss) > 0.05 or max(loss) - min(loss) > 0.03 + 1e-12
    for pair in PAIRS:
        a, b = pair
        d = means[a] - means[b]
        result = interval(d[:, 0], 0.05 / 3)
        result.pop("p")
        result["missing_extreme_point_bounds"] = [
            float((d[:, 0] - means[b][:, 7]).mean()),
            float((d[:, 0] + means[a][:, 7]).mean()),
        ]
        extreme = [
            interval(d[:, 0] - means[b][:, 7], 0.05 / 3),
            interval(d[:, 0] + means[a][:, 7], 0.05 / 3),
        ]
        result["fragile"] = output["loss_flag"] or any(
            v["decision"] != result["decision"] for v in extreme
        )
        output["primary"][pair] = result
        for j in range(1, 4):
            if j == 3 and not audit_complete:
                output["secondary"][pair + "_audit"] = dict(
                    delta=None, p=1.0, withheld=True
                )
                continue
            tmp = interval(d[:, j], 0.05)
            output["secondary"][pair + "_" + FIELDS[j]] = dict(
                delta=tmp["delta"],
                p=tmp["p"],
                degenerate=tmp["decision"] == "degenerate",
            )
    sec = output["secondary"]
    ps = np.array([v["p"] for v in sec.values()])
    check(np.isfinite(ps).all() and np.all((ps >= 0) & (ps <= 1)), "bad p values")
    adj = benjamini_yekutieli_fdr(ps, q=0.05)
    for value, reject in zip(sec.values(), adj["rejected"]):
        value["BY_rejected"] = bool(reject)
    output["BY_H9"] = float(adj["harmonic_penalty"])
    return output


if __name__ == "__main__":
    mode = sys.argv[1]
    corpus()
    if mode == "verify":
        verify()
    elif mode in ("plan", "pilot-plan"):
        plan = list(schedule(int(sys.argv[2]), 16 if mode == "pilot-plan" else B))
        out = csv.DictWriter(sys.stdout, fieldnames=list(plan[0]))
        out.writeheader()
        out.writerows(plan)
    elif mode == "analyze":
        with open(sys.argv[3], encoding="utf8", newline="") as f:
            print(
                json.dumps(
                    analyze(csv.DictReader(f), int(sys.argv[2])),
                    indent=2,
                    allow_nan=False,
                )
            )
    else:
        raise SystemExit(
            "choose verify | pilot-plan SEED | plan SEED | analyze SEED FILE"
        )
