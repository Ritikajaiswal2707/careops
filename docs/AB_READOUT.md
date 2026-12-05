# Simulated A/B readout

**This is a simulation, not a result.** No real intervention happened. It shows the analysis a real run of [EXPERIMENT_DESIGN.md](../EXPERIMENT_DESIGN.md) would use. Run it with `python model/ab_test_readout.py` (about 2 seconds; tests in `tests/test_ab_readout.py`).

## What is simulated

- The 631 appointments in the August top-20% risk band (453 patients, 33.6% baseline disruption) are real rows of the synthetic dataset.
- Each **patient** is randomly assigned to treatment or control, so repeat visits cannot leak between arms.
- Treated disruptions are "saved" with a **hypothetical** 20% relative effect. That effect is an assumption chosen to test the pipeline, not an estimate from the model.

## One simulated month

| | Treatment | Control |
|---|---|---|
| Appointments | 336 | 295 |
| Disruption rate | 25.3% | 33.2% |

Risk difference **-7.9 points, 95% CI [-14.8, -1.0]**, with the interval clustered by patient. Prespecified decision rule: ship (pending guardrails) if the CI excludes zero in the favourable direction; extend if the direction is favourable but the CI includes zero; stop if treatment is worse; otherwise no evidence.

## Why one readout is not enough

| True relative reduction | Share of 2,000 simulated months that detect it |
|---:|---:|
| 10% | 16% |
| 20% | 49% |
| 30% | 82% |
| 40% | 98% |

With one month of flagged visits, a real 20% effect is detected only about half the time. The "ship" readout above is one lucky draw, not a guarantee. This matches the sample-size table in the design doc, which asks for about 2.2 months to reach 80% power at 20%. An A/A check (no effect) gives a 4.7% false-positive rate, close to the 5% target, so the intervals are calibrated.

## Decision rules and guardrails

A null result means "not demonstrated under this design", not "does not work". Before scaling, also check the guardrails from the design doc: coordinator minutes per flagged visit, complaints or opt-outs, and completion in the non-flagged 80%.
