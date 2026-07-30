from __future__ import annotations
import numpy as np, pandas as pd
from scipy.stats import kurtosis, skew
SIGNALS=["vibration","temperature","current","speed","load"]

def _slope(x):
    return float(np.polyfit(np.arange(len(x)),x,1)[0]) if len(x)>1 else 0.0

def extract(df, window_size=64, step_size=32):
    rows=[]
    for asset,g in df.sort_values("timestamp").groupby("asset_id"):
        g=g.reset_index(drop=True)
        for start in range(0,len(g)-window_size+1,step_size):
            w=g.iloc[start:start+window_size]; r={"asset_id":asset,"window_start":w.timestamp.iloc[0],"window_end":w.timestamp.iloc[-1]}
            for s in SIGNALS:
                x=w[s].interpolate(limit_direction="both").to_numpy(float); r.update({f"{s}_mean":x.mean(),f"{s}_std":x.std(),f"{s}_rms":np.sqrt(np.mean(x*x)),f"{s}_peak_to_peak":np.ptp(x),f"{s}_skew":skew(x,bias=False),f"{s}_kurtosis":kurtosis(x,bias=False),f"{s}_slope":_slope(x)})
            r["label"]=w["label"].iloc[-1] if "label" in w else "unknown"; rows.append(r)
    return pd.DataFrame(rows).replace([np.inf,-np.inf],np.nan).fillna(0)
