from __future__ import annotations
import argparse, json
from pathlib import Path
from .synthetic import generate
from .pipeline import run
from .io import load_config,load_mapped
from .quality import assess

def main():
 p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
 g=sub.add_parser("generate"); g.add_argument("--output",default="datasets/synthetic/rotating_equipment.csv"); g.add_argument("--seed",type=int,default=42)
 v=sub.add_parser("validate"); v.add_argument("config")
 a=sub.add_parser("analyze"); a.add_argument("config"); a.add_argument("--output",default="outputs/reference")
 x=p.parse_args()
 if x.cmd=="generate": Path(x.output).parent.mkdir(parents=True,exist_ok=True); df=generate(seed=x.seed); df.to_csv(x.output,index=False); print(json.dumps({"rows":len(df),"assets":df.asset_id.nunique(),"output":x.output}))
 elif x.cmd=="validate": c=load_config(x.config); print(json.dumps(assess(load_mapped(c,Path(x.config).parent.parent),c),indent=2,default=str))
 else: print(json.dumps(run(x.config,x.output),indent=2))
