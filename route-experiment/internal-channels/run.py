"""Run from the experiment folder with the pinned hydraulic model on PYTHONPATH."""
import csv
import sys
from itertools import product
from pathlib import Path
import numpy as np
from channel_model import Geography, scenarios, starts, layers, compile_network, simulate, write
from cascade_geography import SpatialDefense, physical_graph

region = sys.argv[1]
start = int(sys.argv[2])
seeds = list(range(start,start+24))
geo = Geography.load(region)
world = scenarios(seeds, 2000)
initial = starts(geo,seeds,7)
regional = layers(geo)
network = compile_network(regional[2])
paths, anchors = physical_graph(geo,1)
scale = 2000/np.median(paths[:,anchors][np.triu_indices(len(anchors),1)])
with (Path(__file__).resolve().parent.parent/f'{region}.csv').open() as handle:
    previous = {(r['profile'],int(r['internal']),int(r['seed'])):r for r in csv.DictReader(handle) if r['external']=='0'}
rows = []
for profile,admin,territory in product(('concentrated','distributed'),(0,1),(0,1)):
    def solver(equal):
        return SpatialDefense(geo,paths*(scale if equal else 1),anchors,'terrain',profile,'severe',world[0]['frontier'])
    native = solver(False)
    spatial = solver(admin)
    spatial.incoming = native.incoming
    spatial.territorial_distance = solver(territory).distance
    result,_,_ = simulate(geo,regional,network,initial,world,1,1,1,spatial)
    for i,seed in enumerate(seeds):
        values = {key:vals[i] for key,vals in result.items()}
        if start==1007 and admin==territory:
            baseline = previous[profile,admin,seed]
            assert all(str(v)==baseline[k] for k,v in values.items())
        rows.append(dict(region=region,profile=profile,admin=admin,territory=territory,seed=seed,**values))
write(Path(f'{region}-{start}.csv'),rows)
