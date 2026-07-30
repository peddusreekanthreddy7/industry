from __future__ import annotations
import numpy as np
import pandas as pd

def generate(n_assets: int=6, n_points: int=768, seed: int=42, degradation_multiplier: float=1.0) -> pd.DataFrame:
    rng=np.random.default_rng(seed); rows=[]
    start=pd.Timestamp("2025-01-01", tz="UTC")
    for a in range(n_assets):
        asset=f"asset_{a+1:02d}"; phase=rng.uniform(0,2*np.pi)
        for i in range(n_points):
            t=i/60; load=np.clip(55+22*np.sin(i/95+phase)+rng.normal(0,3),10,100)
            speed=900+7.5*load+rng.normal(0,12)
            degradation=(max(0,(i-0.68*n_points)/(0.32*n_points))*degradation_multiplier) if a>=n_assets//2 else 0
            vib=0.10+0.0015*load+0.00005*speed+0.22*degradation**1.7+rng.normal(0,0.018)
            temp=35+0.19*load+0.012*(speed-900)+13*degradation+rng.normal(0,0.8)
            current=2.5+0.105*load+0.002*(speed-900)+2.2*degradation+rng.normal(0,0.25)
            state="degraded" if degradation>0.45 else "normal"
            rows.append([start+pd.Timedelta(i, unit="min"),asset,max(vib,0),temp,current,speed,load,state,degradation])
    return pd.DataFrame(rows,columns=["timestamp","asset_id","vibration_g","temperature_c","current_a","speed_rpm","load_pct","state","synthetic_degradation"])
