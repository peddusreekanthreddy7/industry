import argparse,json
from industrial_maintenance_twin.pipeline import run
p=argparse.ArgumentParser(); p.add_argument("config"); p.add_argument("--output",default="outputs/reference"); a=p.parse_args(); print(json.dumps(run(a.config,a.output),indent=2))
