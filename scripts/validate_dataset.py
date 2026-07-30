import sys,json
from pathlib import Path
from industrial_maintenance_twin.io import load_config,load_mapped
from industrial_maintenance_twin.quality import assess
c=load_config(sys.argv[1]); print(json.dumps(assess(load_mapped(c,Path(sys.argv[1]).parent.parent),c),indent=2,default=str))
