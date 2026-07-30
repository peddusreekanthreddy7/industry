# Agent Instructions

This repository is a vendor-neutral Level 0 executable reference digital twin for rotating equipment condition monitoring.

## Required order
1. Read this file, `AGENT_PLAYBOOK.md`, and `.agents/skills/industrial-predictive-maintenance-twin/SKILL.md`.
2. Run `python -m pytest -q` and the documented baseline before changing scientific behavior.
3. Preserve original user data. Add new mappings under `configs/` and new work under `projects/` or `case_studies/`.
4. Never infer missing units, sampling rates, labels, maintenance history, sensor placement, acquisition settings, or failure ground truth.
5. Fit preprocessing, operating-regime normalization, thresholds, and models on training or calibration partitions only. Never fit on held-out assets or future time periods.
6. Report anomaly detection, diagnosis, prognosis, and maintenance decision support as distinct tasks.
7. Do not describe the illustrative RUL extrapolation as a universal predictor.
8. State validation level, assumptions, uncertainty, false alarms, missed detections, and out-of-distribution conditions.
9. Never use the em dash character in repository text.

## Completion gates
Changes must preserve deterministic synthetic generation, schema validation, leakage tests, output contracts, README truthfulness, and MIT licensing.
