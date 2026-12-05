"""Checks the simulated A/B readout: A/A tests behave, decision rule is as prespecified."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "model"))
import ab_test_readout as ab  # noqa: E402


def test_aa_false_positive_rate_near_alpha():
    rng = np.random.default_rng(1)
    n = 300
    fp = sum(ab.readout(*ab.simulate(rng, 0.0))["significant"] for _ in range(n)) / n
    assert 0.01 <= fp <= 0.10


def test_large_effect_is_detected_most_of_the_time():
    rng = np.random.default_rng(2)
    n = 100
    hits = sum(ab.readout(*ab.simulate(rng, 0.5))["ci"][1] < 0 for _ in range(n)) / n
    assert hits > 0.9


def test_decision_rule_branches():
    base = dict(ci=(-0.1, -0.01), risk_diff=-0.05, harmful=False)
    assert ab.decision(base).startswith("SHIP")
    assert ab.decision({**base, "ci": (-0.1, 0.02)}).startswith("EXTEND")
    assert ab.decision({**base, "risk_diff": 0.01, "ci": (-0.02, 0.04)}).startswith("NO EVIDENCE")
    assert ab.decision({**base, "harmful": True}).startswith("STOP")
