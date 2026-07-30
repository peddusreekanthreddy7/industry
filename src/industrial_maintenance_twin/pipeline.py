from __future__ import annotations
from pathlib import Path
import json, numpy as np
from .io import load_config, load_mapped
from .quality import assess
from .features import extract
from .models import split_by_asset_time, fit_score, qualified_rul_example

def run(config_path, output_dir="outputs/reference"):
    config_path=Path(config_path); root=config_path.parent.parent; cfg=load_config(config_path); out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    df=load_mapped(cfg,root); quality=assess(df,cfg)
    if not quality["passed"]: raise ValueError(quality)
    f=extract(df,cfg["features"]["window_size"],cfg["features"]["step_size"]); f=split_by_asset_time(f,cfg["model"]["train_fraction"],cfg["model"]["calibration_fraction"]); _,s,cols=fit_score(f,cfg["model"]["contamination"],cfg["seed"]); rul=qualified_rul_example(s)
    test=s[s.split.isin(["validation_time","test_asset"])]
    truth=test.label.eq("degraded"); pred=test.anomaly_flag
    rng=np.random.default_rng(cfg["seed"]); boots=[]
    for _ in range(cfg["reporting"]["bootstrap_samples"]):
        ix=rng.integers(0,len(test),len(test)); tb=truth.iloc[ix].to_numpy(); pb=pred.iloc[ix].to_numpy()
        boots.append(((pb & ~tb).sum()/max((~tb).sum(),1),(~pb & tb).sum()/max(tb.sum(),1)))
    ci=np.quantile(np.asarray(boots),[.025,.975],axis=0)
    metrics={"n_rows":len(df),"n_assets":df.asset_id.nunique(),"n_windows":len(s),"false_alarm_rate":float((pred & ~truth).sum()/max((~truth).sum(),1)),"missed_detection_rate":float((~pred & truth).sum()/max(truth.sum(),1)),"ood_assets":sorted(s.loc[s.split.eq("test_asset"),"asset_id"].unique()),"false_alarm_rate_95pct_bootstrap_ci":[float(ci[0,0]),float(ci[1,0])],"missed_detection_rate_95pct_bootstrap_ci":[float(ci[0,1]),float(ci[1,1])],"uncertainty_note":"Bootstrap intervals quantify sampling variability in this synthetic held-out example, not real-world epistemic uncertainty.","validation_level":0,"diagnostic_boundary":"Anomaly scores do not identify a root cause."}
    s.to_csv(out/"scored_windows.csv",index=False); rul.to_csv(out/"qualified_rul_example.csv",index=False); (out/"quality_report.json").write_text(json.dumps(quality,indent=2,default=str)); (out/"metrics.json").write_text(json.dumps(metrics,indent=2)); return metrics
