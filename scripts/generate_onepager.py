from pathlib import Path
import json, pandas as pd, matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'; R=ROOT/'results'/'reference-runs'
m=json.loads((ROOT/'outputs/reference/metrics.json').read_text()); runs=json.loads((R/'reference_run_summary.json').read_text()); compute=json.loads((R/'vicena-compute'/'receipt.json').read_text())
s=pd.read_csv(ROOT/'outputs/reference/scored_windows.csv')
GOLD='#F8C73A'; DARK='#10151C'; MID='#394452'; LIGHT='#F4F6F8'; BLUE='#3F7CAC'; GREEN='#2A9D8F'; RED='#E76F51'
fig=plt.figure(figsize=(11.69,8.27),facecolor='white'); ax=fig.add_axes([0,0,1,1]); ax.axis('off'); ax.set_xlim(0,1); ax.set_ylim(0,1)
ax.add_patch(FancyBboxPatch((0,.83),1,.17,boxstyle='square,pad=0',facecolor=DARK,edgecolor='none'))
la=fig.add_axes([.035,.852,.09,.12]); la.imshow(Image.open(A/'vicena-logo.png')); la.axis('off')
ax.text(.135,.935,'INDUSTRIAL PREDICTIVE MAINTENANCE TWIN',fontsize=20.5,fontweight='bold',color='white',va='center')
ax.text(.137,.885,'Compute-backed motor electrical signatures coupled to predictive-maintenance analytics',fontsize=10.2,color='#D9E0E8')
ax.text(.965,.93,'OPEN SOURCE',fontsize=9,fontweight='bold',ha='right',color=GOLD); ax.text(.965,.887,'MIT  •  Validation Level 0',fontsize=8.5,ha='right',color='white')
ax.text(.04,.785,'Turn multi-sensor time series into an inspectable condition-monitoring R&D workflow.',fontsize=15,fontweight='bold',color=DARK)
ax.text(.04,.748,'Map data, validate signal quality, normalize operating regimes, detect anomalies, trend degradation, and report uncertainty.',fontsize=9.6,color=MID)
cards=[('DATA READY','CSV • Parquet • schemas\nExplicit columns + units'),('SIGNAL FEATURES','RMS • spread • trends\nVibration + thermal + current'),('LEAKAGE CONTROL','Held-out assets + time\nTraining-only normalization'),('QUALIFIED OUTPUTS','Anomaly + health + RUL\nDistinct scientific boundaries')]
for (title,body),x in zip(cards,[.04,.275,.51,.745]):
 ax.add_patch(FancyBboxPatch((x,.615),.215,.105,boxstyle='round,pad=.009,rounding_size=.012',facecolor=LIGHT,edgecolor='#DCE2E8')); ax.add_patch(FancyBboxPatch((x,.700),.215,.020,boxstyle='round,pad=.001,rounding_size=.010',facecolor=GOLD,edgecolor='none')); ax.text(x+.012,.674,title,fontsize=8.7,fontweight='bold',color=DARK); ax.text(x+.012,.635,body,fontsize=8.1,color=MID,linespacing=1.35)
a=fig.add_axes([.055,.305,.30,.255]);
for asset,g in s.groupby('asset_id'): a.plot(pd.to_datetime(g.window_end),g.health_index,lw=1,label=asset)
a.set_title('Synthetic multi-asset health indicators',loc='left',fontsize=10,fontweight='bold'); a.set_ylabel('Health index'); a.tick_params(axis='x',rotation=22,labelsize=6); a.tick_params(axis='y',labelsize=7); a.legend(ncol=2,fontsize=5.8,frameon=False); a.grid(alpha=.2)
b=fig.add_axes([.405,.305,.30,.255]); names=['Nominal','R fault','High load']; vals=[sum(c[k] for k in ['ia_rms_A','ib_rms_A','ic_rms_A'])/3 for c in compute['cases']]; b.bar(names,vals,color=[BLUE,RED],width=.55); b.set_ylim(0,35); b.set_ylabel('Mean phase RMS current [A]'); b.set_title('Vicena Compute ngspice cases',loc='left',fontsize=10,fontweight='bold'); b.tick_params(labelsize=7); b.grid(axis='y',alpha=.2); [b.text(i,v+.001,f'{v:.4f}',ha='center',fontsize=7) for i,v in enumerate(vals)]
ax.add_patch(FancyBboxPatch((.755,.305),.205,.255,boxstyle='round,pad=.012,rounding_size=.012',facecolor=DARK,edgecolor='none'))
metrics=[(f"{m['n_rows']:,} rows",'Deterministic synthetic baseline'),(f"{m['n_windows']} windows",'Held-out asset and time evaluation'),(f"{m['false_alarm_rate']:.3f} false alarm",'Synthetic held-out point estimate'),(f"{m['missed_detection_rate']:.3f} missed",'Synthetic held-out point estimate'),('ngspice 45.2','3 completed remote jobs')]
y=.525
for value,label in metrics: ax.text(.775,y,value,fontsize=11.2,fontweight='bold',color=GOLD); ax.text(.775,y-.025,label,fontsize=6.9,color='white'); y-=.048
ax.text(.04,.245,'FIVE-STEP RESEARCH WORKFLOW',fontsize=10,fontweight='bold',color=DARK)
steps=[('MAP','signals + units'),('VALIDATE','quality + gates'),('CALIBRATE','regime baseline'),('EVALUATE','assets + future time'),('REPORT','uncertainty + limits')]; centers=np.linspace(.105,.895,5)
for i,((t,u),cx) in enumerate(zip(steps,centers)):
 ax.add_patch(FancyBboxPatch((cx-.075,.135),.15,.075,boxstyle='round,pad=.007,rounding_size=.012',facecolor=LIGHT,edgecolor='#D7DDE3')); ax.text(cx,.18,t,ha='center',fontsize=8.2,fontweight='bold'); ax.text(cx,.151,u,ha='center',fontsize=7,color=MID)
 if i<4: ax.add_patch(FancyArrowPatch((cx+.078,.172),(centers[i+1]-.078,.172),arrowstyle='-|>',mutation_scale=11,color=GOLD,lw=1.8))
ax.add_patch(FancyBboxPatch((0,0),1,.075,boxstyle='square,pad=0',facecolor=LIGHT,edgecolor='none')); ax.text(.04,.042,'github.com/vicena-labs/industrial-predictive-maintenance-twin',fontsize=9.2,fontweight='bold',va='center'); ax.text(.96,.042,'vicena.ai  •  Synthetic reference, validate measured fleets before decisions',fontsize=8.2,color=MID,ha='right',va='center')
pdf=ROOT/'Industrial_Predictive_Maintenance_Twin_OnePager.pdf'; png=A/'industrial-predictive-maintenance-twin-onepager.png'; fig.savefig(pdf,bbox_inches='tight',pad_inches=0); fig.savefig(png,dpi=160,bbox_inches='tight',pad_inches=0); (ROOT/'docs'/'assets').mkdir(parents=True,exist_ok=True); (ROOT/'docs'/'assets'/'industrial-predictive-maintenance-twin-onepager.png').write_bytes(png.read_bytes()); print({'pdf':str(pdf),'png':str(png),'metrics':m,'reference_response':runs['response']}); plt.close(fig)
