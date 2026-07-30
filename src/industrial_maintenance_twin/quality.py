from __future__ import annotations
import pandas as pd
REQUIRED=["timestamp","asset_id","vibration","temperature","current","speed","load"]

def assess(df: pd.DataFrame, cfg: dict) -> dict:
    missing_cols=sorted(set(REQUIRED)-set(df.columns)); q=cfg["quality"]
    missing=float(df[REQUIRED].isna().mean().max()) if not missing_cols else 1.0
    duplicates=float(df.duplicated(["asset_id","timestamp"]).mean()) if not missing_cols else 1.0
    monotonic=all(g.timestamp.is_monotonic_increasing for _,g in df.sort_values(["asset_id","timestamp"]).groupby("asset_id")) if not missing_cols else False
    counts=df.groupby("asset_id").size().to_dict() if "asset_id" in df else {}
    errors=[]
    if missing_cols: errors.append(f"missing columns: {missing_cols}")
    if missing>q["max_missing_fraction"]: errors.append("missing fraction exceeds limit")
    if duplicates>q["max_duplicate_fraction"]: errors.append("duplicate fraction exceeds limit")
    if counts and min(counts.values())<q["minimum_rows_per_asset"]: errors.append("insufficient rows for at least one asset")
    return {"passed":not errors,"errors":errors,"max_missing_fraction":missing,"duplicate_fraction":duplicates,"timestamps_monotonic_after_sort":monotonic,"rows_per_asset":counts}
