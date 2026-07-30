from industrial_maintenance_twin.synthetic import generate
from pathlib import Path
p=Path("datasets/synthetic/rotating_equipment.csv"); p.parent.mkdir(parents=True,exist_ok=True); d=generate(); d.to_csv(p,index=False); print({"rows":len(d),"assets":d.asset_id.nunique(),"path":str(p)})
