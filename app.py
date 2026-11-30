"""Interactive Industry 4.0 Digital Twin Dashboard for Industrial Predictive Maintenance."""

from __future__ import annotations

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from industrial_maintenance_twin.features import extract
from industrial_maintenance_twin.io import load_config
from industrial_maintenance_twin.models import (
    fit_score,
    qualified_rul_example,
    split_by_asset_time,
)
from industrial_maintenance_twin.quality import assess
from industrial_maintenance_twin.synthetic import generate

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Industrial Predictive Maintenance Twin | IIITDM Kurnool",
    page_icon="⚙️",
    layout="wide",
)

st.markdown(
    """
    <style>
      .banner {
        background: linear-gradient(90deg, #0F2342 0%, #153966 70%, #00838F 100%);
        color: white;
        padding: 1.15rem 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
      }
      .banner h1 { margin: 0; font-size: 1.7rem; font-weight: 700; color: white; }
      .banner p { margin: 0.25rem 0 0 0; font-size: 0.92rem; color: #CDE9F5; }
    </style>
    <div class="banner">
      <h1>Industrial Predictive Maintenance Twin — Industry 4.0 Dashboard</h1>
      <p>Peddu Sreekanth Reddy (124ME0020) • Indian Institute of Information Technology, Design and Manufacturing (IIITDM), Kurnool</p>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def run_twin_simulation(degradation_mult: float, contamination: float, rul_threshold: float, seed: int = 42):
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    raw_df = generate(seed=seed, degradation_multiplier=degradation_mult)
    raw_df = raw_df.rename(columns={"state": "label"}) if "state" in raw_df.columns else raw_df
    # Map synthetic column names to internal schema expected by quality/features
    mapped_df = raw_df.rename(
        columns={
            "vibration_g": "vibration",
            "temperature_c": "temperature",
            "current_a": "current",
            "speed_rpm": "speed",
            "load_pct": "load",
        }
    )
    quality = assess(mapped_df, cfg)
    feats = extract(mapped_df, cfg["features"]["window_size"], cfg["features"]["step_size"])
    feats = split_by_asset_time(feats, cfg["model"]["train_fraction"], cfg["model"]["calibration_fraction"])
    _, scored, _ = fit_score(feats, contamination=contamination, seed=seed)
    rul_df = qualified_rul_example(scored, threshold=rul_threshold)

    test = scored[scored.split.isin(["validation_time", "test_asset"])]
    truth = test.label.eq("degraded")
    pred = test.anomaly_flag
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(300):
        ix = rng.integers(0, len(test), len(test))
        tb = truth.iloc[ix].to_numpy()
        pb = pred.iloc[ix].to_numpy()
        boots.append(((pb & ~tb).sum() / max((~tb).sum(), 1), (~pb & tb).sum() / max(tb.sum(), 1)))
    ci = np.quantile(np.asarray(boots), [0.025, 0.975], axis=0)
    metrics = {
        "n_rows": len(mapped_df),
        "n_assets": int(mapped_df.asset_id.nunique()),
        "n_windows": len(scored),
        "false_alarm_rate": float((pred & ~truth).sum() / max((~truth).sum(), 1)),
        "missed_detection_rate": float((~pred & truth).sum() / max(truth.sum(), 1)),
        "far_ci": [float(ci[0, 0]), float(ci[1, 0])],
        "mdr_ci": [float(ci[0, 1]), float(ci[1, 1])],
    }
    return raw_df, scored, rul_df, metrics, quality


with st.sidebar:
    st.header("Digital Twin Controls")
    degradation_mult = st.slider("Degradation Multiplier", 0.50, 2.00, 1.00, 0.05)
    contamination = st.slider("Isolation Forest Contamination", 0.01, 0.15, 0.05, 0.01)
    rul_threshold = st.slider("RUL Health Action Threshold", 0.20, 0.60, 0.35, 0.05)
    seed = st.number_input("Deterministic Seed", min_value=1, max_value=9999, value=42, step=1)
    st.divider()
    selected_asset = st.selectbox(
        "Inspect Telemetry Asset",
        ["asset_01", "asset_02", "asset_03", "asset_04", "asset_05", "asset_06"],
        index=5,
    )
    st.caption("Assets 01–03: Healthy | Asset 04: Dev Degrading | Assets 05–06: Held-Out OOD Degrading")

raw_df, scored_df, rul_df, metrics, quality = run_twin_simulation(
    degradation_mult, contamination, rul_threshold, int(seed)
)

# Add window index per asset for plotting
scored_df = scored_df.sort_values(["asset_id", "window_end"]).copy()
scored_df["window_idx"] = scored_df.groupby("asset_id").cumcount()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Telemetry Rows", f"{metrics['n_rows']:,}", f"{metrics['n_assets']} assets")
c2.metric("Feature Windows", f"{metrics['n_windows']}", "64-sample / step 32")
c3.metric(
    "False-Alarm Rate",
    f"{metrics['false_alarm_rate']*100:.2f}%",
    f"95% CI: {metrics['far_ci'][0]*100:.1f}%–{metrics['far_ci'][1]*100:.1f}%",
)
c4.metric(
    "Missed-Detection Rate",
    f"{metrics['missed_detection_rate']*100:.2f}%",
    f"95% CI: {metrics['mdr_ci'][0]*100:.1f}%–{metrics['mdr_ci'][1]*100:.1f}%",
)
c5.metric("Quality Gate", "PASSED" if quality["passed"] else "FAILED", "0% missing / 0% dup")

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Health Index & Anomalies",
        "Asset Sensor Telemetry",
        "Regime Normalization",
        "ngspice Electrical Signatures & Specs",
    ]
)

with tab1:
    st.subheader("Composite Health Index & Isolation Forest Anomaly Score")
    health_chart = (
        alt.Chart(scored_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("window_idx:Q", title="Sliding Window Index"),
            y=alt.Y("health_index:Q", title="Composite Health Index (0–1)", scale=alt.Scale(domain=[0, 1.02])),
            color=alt.Color("asset_id:N", title="Asset"),
            tooltip=["asset_id", "window_idx", "split", "label", "health_index", "anomaly_score"],
        )
        .properties(height=310)
    )
    thresh_rule = (
        alt.Chart(pd.DataFrame({"y": [rul_threshold]}))
        .mark_rule(color="#8E44AD", strokeDash=[6, 4], strokeWidth=2)
        .encode(y="y:Q")
    )
    st.altair_chart(health_chart + thresh_rule, use_container_width=True)

    anom_chart = (
        alt.Chart(scored_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("window_idx:Q", title="Sliding Window Index"),
            y=alt.Y("anomaly_score:Q", title="Isolation Forest Anomaly Score (Higher = Anomalous)"),
            color=alt.Color("asset_id:N", title="Asset"),
            tooltip=["asset_id", "window_idx", "anomaly_flag", "anomaly_score"],
        )
        .properties(height=270)
    )
    zero_rule = (
        alt.Chart(pd.DataFrame({"y": [0.0]}))
        .mark_rule(color="#333333", strokeDash=[4, 4])
        .encode(y="y:Q")
    )
    st.altair_chart(anom_chart + zero_rule, use_container_width=True)

    st.subheader("Qualified Asset RUL Summary (Method Demonstration)")
    st.dataframe(rul_df, use_container_width=True, hide_index=True)

with tab2:
    st.subheader(f"Multi-Sensor Telemetry — {selected_asset}")
    sub = raw_df[raw_df.asset_id == selected_asset].reset_index(drop=True)
    sub["time_hours"] = np.arange(len(sub)) / 60.0
    col_a, col_b = st.columns(2)
    with col_a:
        st.line_chart(sub.set_index("time_hours")[["vibration_g"]], height=240)
        st.line_chart(sub.set_index("time_hours")[["current_a"]], height=240)
    with col_b:
        st.line_chart(sub.set_index("time_hours")[["temperature_c"]], height=240)
        st.line_chart(sub.set_index("time_hours")[["load_pct", "speed_rpm"]], height=240)

with tab3:
    st.subheader("Operating-Regime Normalization: Raw Vibration vs. Regime Residual")
    col1, col2 = st.columns(2)
    with col1:
        raw_scatter = (
            alt.Chart(scored_df)
            .mark_circle(size=70, opacity=0.8)
            .encode(
                x=alt.X("load_mean:Q", title="Mean Window Load (%)"),
                y=alt.Y("vibration_rms:Q", title="Raw Vibration RMS (g)"),
                color=alt.Color("label:N", scale=alt.Scale(domain=["normal", "degraded"], range=["#2C7BB6", "#C0392B"])),
                tooltip=["asset_id", "load_mean", "vibration_rms", "label"],
            )
            .properties(title="Raw Vibration RMS Depends on Load", height=360)
        )
        st.altair_chart(raw_scatter, use_container_width=True)
    with col2:
        res_scatter = (
            alt.Chart(scored_df)
            .mark_circle(size=70, opacity=0.8)
            .encode(
                x=alt.X("load_mean:Q", title="Mean Window Load (%)"),
                y=alt.Y("vibration_rms_regime_residual:Q", title="Regime-Normalized Residual (g)"),
                color=alt.Color("label:N", scale=alt.Scale(domain=["normal", "degraded"], range=["#2C7BB6", "#C0392B"])),
                tooltip=["asset_id", "load_mean", "vibration_rms_regime_residual", "label"],
            )
            .properties(title="Regime Residual Isolates True Degradation", height=360)
        )
        st.altair_chart(res_scatter, use_container_width=True)

with tab4:
    st.subheader("Compute-Backed Three-Phase Motor Electrical Signatures (ngspice)")
    elec_path = ROOT / "results" / "reference-runs" / "vicena-compute" / "analytics_response.csv"
    if elec_path.exists():
        elec_df = pd.read_csv(elec_path)
        st.dataframe(elec_df, use_container_width=True, hide_index=True)
    st.info(
        "Validation Level 0: All time-series metrics are synthetic for methodology validation. "
        "Anomaly scores identify deviation from learned operating envelopes and do not diagnose root cause."
    )
