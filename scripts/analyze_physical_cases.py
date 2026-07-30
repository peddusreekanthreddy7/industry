from pathlib import Path
import json, pandas as pd
root=Path(__file__).resolve().parents[1]; r=json.loads((root/'results/reference-runs/vicena-compute/receipt.json').read_text()); rows=[]
nom=r['cases'][0]; base_current=(nom['ia_rms_A']+nom['ib_rms_A']+nom['ic_rms_A'])/3
for c in r['cases']:
 mean=(c['ia_rms_A']+c['ib_rms_A']+c['ic_rms_A'])/3
 rows.append({'case':c['case'],'mean_phase_current_A':mean,'current_change_fraction':mean/base_current-1,'current_imbalance':c['current_imbalance'],'analytics_alert':bool(abs(mean/base_current-1)>0.10 or c['current_imbalance']>0.02),'interpretation':'electrical anomaly candidate' if (abs(mean/base_current-1)>0.10 or c['current_imbalance']>0.02) else 'within nominal electrical envelope'})
out=pd.DataFrame(rows); out.to_csv(root/'results/reference-runs/vicena-compute/analytics_response.csv',index=False); print(out.to_string(index=False))
