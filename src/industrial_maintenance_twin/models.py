from __future__ import annotations
import numpy as np, pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
META={"asset_id","window_start","window_end","label","split"}

def split_by_asset_time(features, train_fraction=.6, calibration_fraction=.2):
    assets=sorted(features.asset_id.unique()); n=max(1,int(len(assets)*.67)); development_assets=set(assets[:n]); rows=[]
    for asset,g in features.sort_values("window_end").groupby("asset_id"):
        g=g.copy(); m=len(g)
        if asset not in development_assets: g["split"]="test_asset"
        else:
            a=max(1,int(m*train_fraction)); b=max(a+1,int(m*(train_fraction+calibration_fraction)))
            g["split"]="validation_time"; g.iloc[:a,g.columns.get_loc("split")]="train"; g.iloc[a:b,g.columns.get_loc("split")]="calibration"
        rows.append(g)
    return pd.concat(rows,ignore_index=True)

def add_regime_residuals(features):
    out=features.copy(); train=out[out.split=="train"]
    operating=["speed_mean","load_mean"]
    targets=["vibration_rms","temperature_mean","current_mean"]
    models={}
    for target in targets:
        reg=LinearRegression().fit(train[operating],train[target]); out[target+"_regime_residual"]=out[target]-reg.predict(out[operating]); models[target]=reg
    return out,models

def fit_score(features, contamination=.05, seed=42):
    out,regime_models=add_regime_residuals(features)
    cols=[c for c in out.select_dtypes(include=[np.number]).columns if c not in META]
    train=out[out.split=="train"]
    model=make_pipeline(StandardScaler(),IsolationForest(n_estimators=150,contamination=contamination,random_state=seed))
    model.fit(train[cols]); out["anomaly_score"]=-model.decision_function(out[cols]); out["anomaly_flag"]=model.predict(out[cols])==-1
    baseline=train["vibration_rms_regime_residual"].median(); scale=max(train["vibration_rms_regime_residual"].abs().quantile(.95),1e-6)
    out["physical_health_index"]=np.clip(1-(out.vibration_rms_regime_residual-baseline)/(3*scale),0,1)
    out["statistical_health_index"]=1/(1+np.exp(5*out.anomaly_score))
    out["health_index"]=np.clip(.55*out.physical_health_index+.45*out.statistical_health_index,0,1)
    return {"anomaly_model":model,"regime_models":regime_models},out,cols

def qualified_rul_example(scored, threshold=.35):
    rows=[]
    for asset,g in scored.sort_values("window_end").groupby("asset_id"):
        x=np.arange(len(g)).reshape(-1,1); y=g.health_index.to_numpy(); reg=LinearRegression().fit(x,y); slope=float(reg.coef_[0]); rul=(threshold-float(y[-1]))/slope if slope<0 else np.inf
        rows.append({"asset_id":asset,"health_index_last":float(y[-1]),"slope_per_window":slope,"illustrative_rul_windows":float(max(rul,0)) if np.isfinite(rul) else None,"qualification":"Synthetic linear extrapolation for method demonstration only. Not a universal failure predictor or maintenance interval."})
    return pd.DataFrame(rows)
