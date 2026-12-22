"""Run from the experiment folder with the pinned hydraulic model on PYTHONPATH."""
import csv
import sys
from itertools import product
from pathlib import Path
import numpy as np
from counted_cascade import Geography, scenarios, starts, layers, compile_network, simulate, write
from cascade_geography import SpatialDefense, physical_graph

region = sys.argv[1]
seeds = list(range(1007,1031))
geo = Geography.load(region)
world = scenarios(seeds, 2000)
initial = starts(geo,seeds,7)
regional = layers(geo)
network = compile_network(regional[2])
paths, anchors = physical_graph(geo,1)
scale = 2000/np.median(paths[:,anchors][np.triu_indices(len(anchors),1)])
archive = Path(sys.modules['cascade_geography'].__file__).parent/'geography-stress-results'/f'{region}.csv'
with archive.open() as handle:
    baseline = {(r['profile'],r['case'],int(r['seed'])):r for r in csv.DictReader(handle)}
rows = []
for profile,internal,external in product(('concentrated','distributed'),(0,1),(0,1)):
    def solver(equal):
        return SpatialDefense(geo,paths*(scale if equal else 1),anchors,'terrain',profile,'severe',world[0]['frontier'])
    spatial = solver(internal)
    if internal != external:
        spatial.incoming = solver(external).incoming
    result,_,_ = simulate(geo,regional,network,initial,world,1,1,1,spatial)
    for i,seed in enumerate(seeds):
        values = {key:vals[i] for key,vals in result.items()}
        if internal == external:
            case = 'equal_route_scale' if internal else 'reference'
            archived = baseline[profile,case,seed]
            for key,value in values.items():
                if key != 'unified_years':
                    assert str(value)==archived[key], (region,profile,seed,key,value,archived[key])
        rows.append(dict(region=region,profile=profile,internal=internal,external=external,seed=seed,**values))
    print(region,profile,internal,external,flush=True)
write(Path(f'{region}.csv'),rows)
