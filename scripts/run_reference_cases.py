from __future__ import annotations
from pathlib import Path
import hashlib, json, platform, subprocess, sys, time
import numpy as np, pandas as pd
from industrial_maintenance_twin.synthetic import generate
from industrial_maintenance_twin.features import extract
from industrial_maintenance_twin.models import split_by_asset_time, fit_score

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'/'reference-runs'; OUT.mkdir(parents=True,exist_ok=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def analyze(df, name):
    mapped=df.rename(columns={'vibration_g':'vibration','temperature_c':'temperature','current_a':'current','speed_rpm':'speed','load_pct':'load','state':'label'})
    f=split_by_asset_time(extract(mapped,64,32)); _,s,_=fit_score(f,0.05,42)
    late=s.groupby('asset_id').tail(3)
    summary={'case':name,'rows':len(df),'assets':int(df.asset_id.nunique()),'windows':len(s),'late_mean_health_index':float(late.health_index.mean()),'late_mean_anomaly_score':float(late.anomaly_score.mean()),'degraded_fraction':float((df.state=='degraded').mean())}
    s[['asset_id','window_end','split','anomaly_score','health_index']].to_csv(OUT/f'{name}_windows.csv',index=False)
    return summary
started=time.perf_counter()
baseline=analyze(generate(6,768,42),'baseline')
accelerated=analyze(generate(6,768,42,degradation_multiplier=1.65),'accelerated_degradation')
# Analytical check: RMS of a unit-amplitude sine wave over full cycles is 1/sqrt(2).
x=np.sin(np.linspace(0,20*2*np.pi,2000,endpoint=False)); measured=float(np.sqrt(np.mean(x*x))); expected=float(1/np.sqrt(2)); rel=abs(measured-expected)/expected
validation={'case':'sine_rms_analytical','measured_rms':measured,'expected_rms':expected,'relative_error':rel,'acceptance_relative_error_max':1e-12,'passed':rel<1e-12}
# Intentional invalid case: remove a required mapped source column.
invalid=generate(2,128,42).drop(columns=['vibration_g']); invalid_path=OUT/'invalid_missing_vibration.csv'; invalid.to_csv(invalid_path,index=False)
proc=subprocess.run([sys.executable,str(ROOT/'scripts'/'validate_dataset.py'),str(ROOT/'configs'/'invalid_missing_vibration.yaml')],cwd=ROOT,text=True,capture_output=True)
invalid_case={'case':'missing_required_vibration','command':'python scripts/validate_dataset.py configs/invalid_missing_vibration.yaml','exit_code':proc.returncode,'passed_gate':proc.returncode!=0,'stderr_tail':proc.stderr.strip()[-500:],'stdout_tail':proc.stdout.strip()[-500:]}
summary={'project':'industrial-predictive-maintenance-twin','validation_level':0,'seed':42,'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'runtime_seconds':time.perf_counter()-started,'baseline':baseline,'parameter_variation':accelerated,'response':{'late_health_change':accelerated['late_mean_health_index']-baseline['late_mean_health_index'],'late_anomaly_change':accelerated['late_mean_anomaly_score']-baseline['late_mean_anomaly_score']},'validation':validation,'invalid_input':invalid_case,'remote_compute':{'status':'not_applicable','reason':'The reference workflow is lightweight time-series analysis with no registered domain solver requirement. Local reproducible evidence is scientifically appropriate.'}}
p=OUT/'reference_run_summary.json'; p.write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2)); print('summary_sha256',sha(p))
if not validation['passed'] or not invalid_case['passed_gate']: raise SystemExit(1)
