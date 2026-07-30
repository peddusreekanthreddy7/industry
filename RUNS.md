# Executed Reference Runs

All evidence is synthetic and supports Validation Level 0 only. Commands were executed with Python 3.12.10, NumPy 2.5.1, pandas 2.3.3, scikit-learn, SciPy, and seed 42.

## Baseline

Command: `python scripts/generate_synthetic.py && python scripts/analyze_dataset.py configs/reference.yaml --output outputs/reference`

Result: 4,608 rows, 6 assets, 138 windows. Held-out synthetic false-alarm rate was 0.0784 with a 95% bootstrap interval of 0.0192 to 0.1810. Missed-detection rate was 0.2667 with a 95% bootstrap interval of 0.0625 to 0.5000. These are example estimates, not fleet performance claims.

## Parameter-response case

Command: `python scripts/run_reference_cases.py`

Changing the synthetic degradation multiplier from 1.00 to 1.65 changed late mean health index from 0.491303 to 0.485395 and late mean anomaly score from -0.011673 to -0.001113. This confirms a directional model response, not physical calibration.

## Analytical validation

The RMS feature was checked using a unit-amplitude sine wave over 20 full cycles. Computed RMS was 0.7071067811865476 versus the analytical value $1/\sqrt{2}=0.7071067811865475$, relative error 1.57e-16, acceptance limit 1e-12.

## Intentional invalid input

Command: `python scripts/validate_dataset.py configs/invalid_missing_vibration.yaml`

The command exited nonzero and reported `Missing mapped source columns: ['vibration_g']`, proving the required-column gate rejects malformed mappings.

## Artifacts and provenance

Compact evidence is under `results/reference-runs/`. The authoritative machine-readable summary is `reference_run_summary.json`. Large raw solver outputs are not applicable. Remote compute was not used because this lightweight time-series workflow has no scientifically relevant registered domain solver requirement.

## Limitations

Anomaly detection is not diagnosis. The health indicator is a synthetic composite. The RUL example is linear extrapolation for method demonstration only. Maintenance decisions require measured run-to-event data, costs, safety constraints, inspections, and human review.

## Vicena Compute ngspice physical cases

Three managed ngspice 45.2 jobs completed using workflow `vicena-compute.ngspice-simulate`.

- Nominal job `lcba705646571d570d3a9eea8b515e4bf9`: phase RMS currents 24.6632, 24.6665, and 24.6646 A; imbalance 0.0000573.
- Phase-A resistance fault job `lc2ef280ccfef71646e1a5bedde6d0831c`: phase-A RMS current fell to 23.357 A and imbalance rose to 0.05598. The analytics alert fired on imbalance.
- Higher electrical load job `lc29f97b37c3cb7a99fd724fa75059b358`: mean current rose from about 24.665 A to 30.831 A, approximately 25%, and the analytics alert fired on current shift.

Durable gateway results are under `/results/vicena-compute/<job-id>` and the compact receipt is committed under `results/reference-runs/vicena-compute/`. Rerunning unchanged inputs reuses stable idempotency keys rather than creating duplicates.

The circuit is a generic three-phase RL winding equivalent. It supports electrically driven equipment signature research but does not establish bearing-fault physics, motor torque dynamics, magnetic saturation, inverter behavior, or production fault diagnosis.
