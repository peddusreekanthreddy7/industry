from __future__ import annotations
from pathlib import Path
import pandas as pd, yaml

def load_config(path):
    with open(path,encoding="utf-8") as f: return yaml.safe_load(f)

def load_mapped(config, base=None):
    base=Path(base or "."); p=base/config["data"]["path"]
    df=pd.read_csv(p) if config["data"].get("format",p.suffix.lstrip("."))=="csv" else pd.read_parquet(p)
    rename={v["source"]:k for k,v in config["data"]["columns"].items()}
    rename[config["data"]["timestamp_column"]]="timestamp"; rename[config["data"]["asset_id_column"]]="asset_id"
    if config["data"].get("label_column"): rename[config["data"]["label_column"]]="label"
    missing=set(rename)-set(df.columns)
    if missing: raise ValueError(f"Missing mapped source columns: {sorted(missing)}")
    out=df.rename(columns=rename); out["timestamp"]=pd.to_datetime(out["timestamp"],utc=True)
    return out
