# Agent Playbook

1. `python -m pip install -e .`
2. `python scripts/generate_synthetic.py`
3. `python scripts/validate_dataset.py configs/reference.yaml`
4. `python scripts/analyze_dataset.py configs/reference.yaml --output outputs/reference`
5. `python -m pytest -q`
6. Inspect `outputs/reference/metrics.json`, `quality_report.json`, `scored_windows.csv`, and `qualified_rul_example.csv`.
7. For uploaded data, copy `configs/reference.yaml`, map every column and unit explicitly, then validate before analysis.
8. Calibrate only with declared training and calibration splits. Evaluate later times and unseen assets separately.
9. Classify conclusions as detection, diagnosis, prognosis, or maintenance decision support.
10. Record limitations and validation level in every result summary.
