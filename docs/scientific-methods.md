# Scientific Methods and Boundaries
The baseline computes windowed mean, standard deviation, RMS, peak-to-peak, skewness, kurtosis, and linear trend for vibration, temperature, current, speed, and load. Operating-regime normalization uses training-only linear residualization against speed and load. Isolation Forest provides unsupervised anomaly scores. A combined health indicator blends a vibration RMS physical baseline with the anomaly score. Linear health-index extrapolation is included only as an explicitly qualified prognosis example.

Anomaly detection asks whether behavior differs from the learned normal envelope. Diagnosis asks why, and is not implemented. Prognosis estimates future evolution and requires run-to-event evidence for validation. Maintenance decision support additionally needs costs, risk tolerance, inspection capacity, safety constraints, and human review.

The bundled data and metrics are synthetic. This is Validation Level 0, suitable for architecture and feasibility work, not production maintenance scheduling.
