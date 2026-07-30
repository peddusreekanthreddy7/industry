from pathlib import Path
import json, pandas as pd, matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from industrial_maintenance_twin.pipeline import run
out=Path('outputs/onepager'); out.mkdir(parents=True,exist_ok=True); m=run('configs/reference.yaml',out); s=pd.read_csv(out/'scored_windows.csv')
fig=plt.figure(figsize=(11.69,8.27),facecolor='#f4f7fb'); gs=fig.add_gridspec(4,4,height_ratios=[.7,1.1,2.2,.8],hspace=.55,wspace=.35)
ax=fig.add_subplot(gs[0,:]); ax.set_facecolor('#122033'); ax.axis('off'); ax.text(.02,.62,'INDUSTRIAL PREDICTIVE MAINTENANCE TWIN',color='white',fontsize=20,weight='bold'); ax.text(.02,.18,'Vendor-neutral, calibratable rotating-equipment R&D reference | Open source MIT | vicena.ai',color='#b9d6ff',fontsize=10)
cards=['Signal quality\nCSV and Parquet mappings','Regime normalization\nSpeed and load residuals','Anomaly and health\nPhysical plus statistical','Qualified prognosis\nSynthetic RUL example only']
for i,t in enumerate(cards):
 a=fig.add_subplot(gs[1,i]); a.set_facecolor('white'); a.set_xticks([]); a.set_yticks([]); [sp.set_color('#d5deea') for sp in a.spines.values()]; a.text(.06,.58,t.split('\n')[0],weight='bold',fontsize=10); a.text(.06,.28,t.split('\n')[1],fontsize=8,color='#40536b')
a=fig.add_subplot(gs[2,:2]);
for asset,g in s.groupby('asset_id'): a.plot(pd.to_datetime(g.window_end),g.health_index,label=asset,linewidth=1)
a.set_title('Synthetic health indicators'); a.set_ylabel('Health index'); a.tick_params(axis='x',rotation=25,labelsize=7); a.legend(ncol=2,fontsize=6)
b=fig.add_subplot(gs[2,2:]); colors=s.split.map({'train':'#4c78a8','calibration':'#f2cf5b','validation_time':'#f58518','test_asset':'#e45756'}); b.scatter(s.anomaly_score,s.health_index,c=colors,s=15,alpha=.75); b.set_title('Anomaly score versus health'); b.set_xlabel('Anomaly score'); b.set_ylabel('Health index')
c=fig.add_subplot(gs[3,:]); c.set_facecolor('#122033'); c.axis('off'); txt=f"VERIFIED SYNTHETIC EXAMPLE   {m['n_assets']} assets   {m['n_rows']} rows   {m['n_windows']} windows   false alarm {m['false_alarm_rate']:.3f}   missed detection {m['missed_detection_rate']:.3f}   Validation Level 0"; c.text(.02,.62,txt,color='white',fontsize=9,weight='bold'); c.text(.02,.18,'Workflow: map data  >  validate quality  >  split assets and time  >  calibrate and score  >  report uncertainty and limits',color='#b9d6ff',fontsize=8)
fig.suptitle('Reference model for research workflows, not a universal failure predictor',y=.985,fontsize=11)
Path('assets').mkdir(exist_ok=True); fig.savefig('assets/industrial-predictive-maintenance-twin-onepager.png',dpi=180,bbox_inches='tight'); fig.savefig('Industrial_Predictive_Maintenance_Twin_OnePager.pdf',bbox_inches='tight'); print(json.dumps(m,indent=2)); plt.close(fig)
