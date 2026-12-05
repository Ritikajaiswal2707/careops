"""Simulated A/B readout for the CareOps outreach experiment (see ../EXPERIMENT_DESIGN.md).

THIS IS A SIMULATION. No real intervention happened. The August flagged group
(real rows of the synthetic dataset, top 20% by model risk) gets a randomly
assigned arm, and treated appointments get a *hypothetical* relative reduction
in disruption. The point is to show the analysis pipeline a real experiment
would use: randomization by patient, intention-to-treat readout, confidence
intervals that respect clustering, a prespecified decision rule, and an honest
check of power with the data volume one month provides.

Run:  python model/ab_test_readout.py
"""
from __future__ import annotations

import math
import numpy as np
from statistics import NormalDist

from disruption_model import test_df, y_test, y_proba

TOP_K_PCT = 0.20
TRUE_RELATIVE_REDUCTION = 0.20   # hypothetical effect injected into the simulation
ALPHA = 0.05
SEED = 7
N_SIMS = 2000
Z = NormalDist().inv_cdf(1 - ALPHA / 2)

# ---- the flagged group (same definition as EXPERIMENT_DESIGN.md) ----------
n = len(y_test)
order = y_proba.argsort()[::-1]
flagged = order[: int(round(n * TOP_K_PCT))]
patients = test_df["patient_id"].values[flagged]
baseline_outcome = y_test.values[flagged].astype(int)   # 1 = disruption without intervention
base_rate = baseline_outcome.mean()
pids, pidx = np.unique(patients, return_inverse=True)   # patient-level randomization units


def simulate(rng, effect):
    """Assign arms per PATIENT, then let treated disruptions flip to success with prob=effect."""
    arm_by_patient = rng.integers(0, 2, size=len(pids))
    arm = arm_by_patient[pidx]
    outcome = baseline_outcome.copy()
    saved = (arm == 1) & (outcome == 1) & (rng.random(len(outcome)) < effect)
    outcome[saved] = 0
    return arm, outcome


def readout(arm, outcome):
    """ITT readout: risk difference with patient-clustered (cluster-robust) CI."""
    t, c = outcome[arm == 1], outcome[arm == 0]
    p1, p0 = t.mean(), c.mean()
    rd = p1 - p0
    # cluster-robust variance of a difference in means via patient-level sums
    def cluster_var(mask, p):
        idx = pidx[mask]; y = outcome[mask]
        k = np.unique(idx).size
        sums = np.bincount(idx, weights=(y - p), minlength=len(pids))[np.unique(idx)]
        return k / (k - 1) * np.sum(sums ** 2) / (mask.sum() ** 2)
    se = math.sqrt(cluster_var(arm == 1, p1) + cluster_var(arm == 0, p0))
    lo, hi = rd - Z * se, rd + Z * se
    rrr = -rd / p0 if p0 else float("nan")
    return dict(n_treat=int((arm == 1).sum()), n_ctrl=int((arm == 0).sum()),
                rate_treat=p1, rate_ctrl=p0, risk_diff=rd, ci=(lo, hi),
                rel_reduction=rrr, significant=(hi < 0 or lo > 0), harmful=(lo > 0))


def decision(r):
    """Prespecified rule (frozen before looking at results)."""
    if r["harmful"]:
        return "STOP: treatment is worse than control"
    if r["ci"][1] < 0:
        return "SHIP (pending guardrails): disruption fell and the CI excludes zero"
    if r["risk_diff"] < 0:
        return "EXTEND: direction is favourable but the CI includes zero, so the test is underpowered; keep running"
    return "NO EVIDENCE: no favourable direction; do not scale"


def main():
    rng = np.random.default_rng(SEED)
    print(f"Flagged group: {len(flagged)} appointments, {len(pids)} patients, baseline disruption {base_rate:.1%}")
    print(f"Hypothetical true effect: {TRUE_RELATIVE_REDUCTION:.0%} relative reduction (assumption, not a model estimate)\n")

    arm, y = simulate(rng, TRUE_RELATIVE_REDUCTION)
    r = readout(arm, y)
    print("== One simulated month (single readout) ==")
    print(f"Treatment n={r['n_treat']}, rate {r['rate_treat']:.1%} | Control n={r['n_ctrl']}, rate {r['rate_ctrl']:.1%}")
    print(f"Risk difference {r['risk_diff']*100:+.1f} pts, 95% CI [{r['ci'][0]*100:+.1f}, {r['ci'][1]*100:+.1f}] (clustered by patient)")
    print(f"Relative reduction {r['rel_reduction']:.0%}")
    print("Decision:", decision(r), "\n")

    print(f"== Sanity check: {N_SIMS} A/A tests (no real effect) ==")
    fp = sum(readout(*simulate(rng, 0.0))["significant"] for _ in range(N_SIMS)) / N_SIMS
    print(f"False-positive rate {fp:.1%} (should sit near {ALPHA:.0%})\n")

    print(f"== Power with ONE month of data ({N_SIMS} simulated experiments per row) ==")
    print("true relative reduction | share of experiments that detect it")
    for eff in (0.10, 0.20, 0.30, 0.40):
        sig = sum(
            readout(*simulate(rng, eff))["ci"][1] < 0 for _ in range(N_SIMS)
        ) / N_SIMS
        print(f"{eff:>22.0%} | {sig:>6.1%}")
    print("\nReading: a single month of flagged visits is too small to confirm a modest effect; plan 2+ months")
    print("(see EXPERIMENT_DESIGN.md sample-size table) or accept that a null result is inconclusive, not proof of no effect.")


if __name__ == "__main__":
    main()
