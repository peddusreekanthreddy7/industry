import hashlib, json
from pathlib import Path
import numpy as np, pandas as pd, yaml
from industrial_maintenance_twin.synthetic import generate
from industrial_maintenance_twin.features import extract
from industrial_maintenance_twin.models import split_by_asset_time, fit_score
from industrial_maintenance_twin.quality import assess

def mapped(n_assets=6,n_points=256):
 d=generate(n_assets,n_points,42).rename(columns={'vibration_g':'vibration','temperature_c':'temperature','current_a':'current','speed_rpm':'speed','load_pct':'load','state':'label'}); return d

def cfg(): return {'quality':{'max_missing_fraction':.1,'max_duplicate_fraction':.01,'minimum_rows_per_asset':100}}

def test_units_are_explicit():
 c=yaml.safe_load(Path('configs/reference.yaml').read_text()); assert all(v.get('unit') for v in c['data']['columns'].values())

def test_missing_data_rejected():
 d=mapped(); d.loc[:200,'vibration']=np.nan; assert not assess(d,cfg())['passed']

def test_asset_and_time_leakage_barrier():
 f=split_by_asset_time(extract(mapped(),64,32)); assert set(f[f.split=='test_asset'].asset_id).isdisjoint(set(f[f.split=='train'].asset_id))
 for _,g in f[f.split!='test_asset'].groupby('asset_id'):
  if {'train','validation_time'} <= set(g.split): assert g[g.split=='train'].window_end.max() < g[g.split=='validation_time'].window_end.min()

def test_deterministic_generation():
 a=generate(3,128,7).to_csv(index=False).encode(); b=generate(3,128,7).to_csv(index=False).encode(); assert hashlib.sha256(a).hexdigest()==hashlib.sha256(b).hexdigest()

def test_output_contract():
 f=split_by_asset_time(extract(mapped(),64,32)); _,s,_=fit_score(f); required={'anomaly_score','anomaly_flag','physical_health_index','statistical_health_index','health_index','split','vibration_rms_regime_residual'}; assert required <= set(s.columns); assert s.health_index.between(0,1).all()

def test_compute_physical_case_contract():
    r=json.loads(Path('results/reference-runs/vicena-compute/receipt.json').read_text())
    assert r['provider']=='ngspice' and len(r['cases'])==3
    nominal,fault,load=r['cases']
    assert fault['current_imbalance'] > 0.02
    assert load['ia_rms_A'] > 1.2*nominal['ia_rms_A']
