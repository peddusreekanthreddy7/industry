<p align="center"><a href="https://vicena.ai"><img src="assets/vicena-logo.png" alt="Vicena" width="180"></a></p>
<p align="center"><strong>Built with Vicena</strong><br>Vicena is a scientific research workspace that combines AI-assisted research, durable project files, Jupyter notebooks, reproducible computation, literature tools, and protected remote scientific compute in one environment.</p>

---

# Industrial Predictive Maintenance Twin

A vendor-neutral predictive-maintenance analytics baseline coupled to a compute-backed electrical simulation reference for motors and electrically driven rotating equipment. It runs immediately on deterministic synthetic vibration, temperature, current, speed, and load time series, while providing explicit CSV and Parquet mapping for measured datasets.

[Installation](#installation) | [60-second example](#60-second-example) | [Upload data](#upload-your-own-data) | [Notebooks](#notebooks) | [Scientific status](#scientific-status) | [Citation](#citation) | [AI agent](#use-this-repository-with-an-ai-agent) | [License](#license)

[![One-page overview](assets/industrial-predictive-maintenance-twin-onepager.png)](Industrial_Predictive_Maintenance_Twin_OnePager.pdf)

## What release 0.1.0 provides

- Three executed Vicena Compute ngspice motor electrical-signature cases: nominal, increased phase resistance, and higher electrical load.
- Deterministic multi-asset synthetic time series with configurable degradation.
- CSV and Parquet ingestion with explicit column and unit mapping.
- Missingness, duplicate timestamp, chronology, and per-asset coverage checks.
- Windowed RMS, spread, peak-to-peak, skewness, kurtosis, and trend features.
- Training-only operating-regime normalization against speed and load.
- Isolation Forest anomaly detection plus physical and statistical health indicators.
- Forward-time and held-out-asset partitions to prevent leakage.
- False-alarm, missed-detection, bootstrap interval, and out-of-distribution reporting.
- An explicitly qualified linear RUL example for method demonstration only.

## Scientific status

This is a **Validation Level 0 compute-backed electrical reference plus analytics baseline**. All bundled data and reported performance values are synthetic. It has not been calibrated or validated for a real machine fleet.

- **Anomaly detection:** implemented. It identifies deviation from a learned reference envelope.
- **Diagnosis:** not implemented. An anomaly score does not identify a root cause.
- **Prognosis:** an illustrative health-trend and RUL extrapolation is included, but requires run-to-event data and held-out validation before use.
- **Maintenance decision support:** not implemented as an autonomous policy. Real decisions require costs, risk tolerances, safety constraints, inspection capacity, maintenance history, and human review.

Do not use the example as a universal failure predictor or maintenance interval.

## Installation

Supported on standard Linux, macOS, and Windows Python environments with Python 3.10 or newer.

```bash
git clone https://github.com/vicena-labs/industrial-predictive-maintenance-twin.git
cd industrial-predictive-maintenance-twin
python -m pip install -e .
```

## 60-second example

```bash
python scripts/generate_synthetic.py
python scripts/validate_dataset.py configs/reference.yaml
python scripts/analyze_dataset.py configs/reference.yaml --output outputs/reference
```

Completed reference result: 4,608 rows from six synthetic assets and 138 feature windows. The held-out synthetic false-alarm rate was 0.0784 and missed-detection rate was 0.2667. See `RUNS.md` for bootstrap intervals, the parameter-response run, analytical RMS validation, and the intentional invalid-input case.

## 10-minute quickstart

```bash
python examples/quickstart.py
python -m pytest -q
python scripts/generate_onepager.py
```

Inspect `outputs/quickstart/`, the five notebooks, the PNG preview, and the downloadable PDF.

## Upload your own data

1. Preserve the original CSV or Parquet file.
2. Copy `configs/reference.yaml` to a new project configuration.
3. Set `data.path`, `data.format`, timestamp and asset columns, signal source columns, and every unit.
4. Validate before analysis.

```yaml
data:
  path: datasets/my_fleet.parquet
  format: parquet
  timestamp_column: event_time
  asset_id_column: machine_id
  columns:
    vibration: {source: vibration_rms_g, unit: g}
    temperature: {source: bearing_temp_c, unit: degC}
    current: {source: motor_current_a, unit: A}
    speed: {source: shaft_speed_rpm, unit: rpm}
    load: {source: load_percent, unit: percent}
```

The software does not guess missing units, labels, sensor placement, sampling rates, maintenance events, or failure ground truth.

## Expected outputs

- `quality_report.json`: completeness, duplicates, chronology, and coverage.
- `scored_windows.csv`: features, split, regime residuals, anomaly scores, flags, and health indicators.
- `metrics.json`: false-alarm and missed-detection rates with bootstrap intervals, OOD assets, and validation boundary.
- `qualified_rul_example.csv`: synthetic trend extrapolation with an explicit qualification.

## Notebooks

- `01_quickstart.ipynb`
- `02_data_quality.ipynb`
- `03_calibration.ipynb`
- `04_validation.ipynb`
- `05_optimization.ipynb`

The optimization notebook explores a detection threshold tradeoff only. It does not optimize a real maintenance policy.

## Extension contract

Add stable data mappings under `configs/`, project metadata under `projects/`, vendor-specific work under `case_studies/`, reusable models under `src/`, and tests for all scientific changes. Fit preprocessing and models on training data only. Evaluate later time periods and unseen assets separately. Record assumptions, uncertainty, operating range, and validation level.

## Compute-backed motor electrical cases

Managed ngspice 45.2 simulations produced a nominal mean phase current of about 24.665 A. Increasing phase-A resistance from 2 to 3 ohm raised current imbalance from 0.000057 to 0.05598. The higher-load effective impedance case increased mean current to about 30.831 A, approximately 25%. Both modeled changes triggered the downstream electrical analytics gate. See `workflows/ngspice/README.md` and `results/reference-runs/vicena-compute/`. These are generic RL electrical signatures, not bearing-fault physics or validated motor diagnosis.

## Executed simulation evidence

See [RUNS.md](RUNS.md) and `results/reference-runs/reference_run_summary.json`. The 1.65x degradation case reduced late mean health from 0.491303 to 0.485395. The analytical RMS check passed with relative error 1.57e-16. These are synthetic method checks, not field accuracy claims.

## Documentation

See [Getting started](docs/getting-started.md), [scientific methods](docs/scientific-methods.md), [API entry points](docs/api/README.md), [agent playbook](AGENT_PLAYBOOK.md), and [release checklist](RELEASE.md).

## Versioning and compatibility

The default branch documents version 0.1.0. Examples, notebooks, schemas, and documentation are maintained with the matching release tag. See `VERSION` and `CHANGELOG.md`.

## Citation

Use `CITATION.cff` for the software and cite the applicable algorithms and datasets for each adapted study. Method boundaries are recorded in `docs/scientific-methods.md`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Contributions must preserve deterministic execution, leakage barriers, schemas, scientific limitations, and tests.

## License

MIT. Bundled data are synthetic. User-uploaded and third-party datasets retain their original licenses and access restrictions.

## Use this repository with an AI agent

Short prompt:

```text
Clone https://github.com/vicena-labs/industrial-predictive-maintenance-twin.git. Read AGENTS.md, AGENT_PLAYBOOK.md, and the repository skill under .agents/skills/. Run the documented smoke test and baseline example without changing the model. Summarize what is implemented, what is synthetic, what has been validated, and what data are required to adapt the twin. Then ask me for the dataset or engineering objective before making scientific changes.
```

Detailed adaptation prompt:

```text
Clone https://github.com/vicena-labs/industrial-predictive-maintenance-twin.git and treat it as an existing scientific software project. Read AGENTS.md, AGENT_PLAYBOOK.md, the repository skill, the data contract, scientific methods, and validation guidance. Verify the environment, run the tests, and reproduce the baseline output first. Validate my uploaded data against the documented schemas without guessing missing units, labels, component properties, sensor placement, acquisition settings, maintenance history, or experimental conditions. Create a new project or case study rather than overwriting the reference example. Calibrate only on the declared training and calibration splits, evaluate later time periods and held-out assets, report uncertainty, false alarms, missed detections, OOD conditions, and limitations, and preserve reproducibility. Keep anomaly detection, diagnosis, prognosis, and maintenance decision support separate. Do not call the result a production digital twin unless the repository validation criteria are satisfied.
```

## Using this repository with Vicena

Open [Vicena.ai](https://vicena.ai), paste `https://github.com/vicena-labs/industrial-predictive-maintenance-twin.git`, and ask Vicena to clone it, read `AGENTS.md`, read the repository skill, run tests, and summarize the scientific validation boundary before adapting the project.
