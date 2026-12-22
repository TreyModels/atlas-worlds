"""Run from the experiment folder with the pinned hydraulic model on PYTHONPATH."""
import csv
import sys
from itertools import product
from pathlib import Path
import numpy as np
from stage_model import Geography, scenarios, starts, layers, compile_network, simulate, write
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
prior = Path(__file__).resolve().parent.parent/'territorial-rules'/f'{region}-{start}.csv'
with prior.open() as handle:
    previous = {(r['profile'],int(r['challenger']),int(r['seed'])):r for r in csv.DictReader(handle) if r['defender']==r['absorption']=='0'}
rows = []
for profile in ('concentrated','distributed'):
    def solver(factor):
        return SpatialDefense(geo,paths*factor,anchors,'terrain',profile,'severe',world[0]['frontier'])
    distances = [solver(factor).distance for factor in (1,scale)]
    for attempt,win,other in product((0,1),repeat=3):
        spatial = solver(1)
        spatial.challenger_distance = distances[other]
        spatial.attempt_distance = distances[attempt]
        spatial.win_distance = distances[win]
        spatial.defender_distance = distances[0]
        spatial.absorption_distance = distances[0]
        result,_,_ = simulate(geo,regional,network,initial,world,1,1,1,spatial)
        for i,seed in enumerate(seeds):
            values = {key:vals[i] for key,vals in result.items()}
            if attempt==win==other:
                baseline = previous[profile,attempt,seed]
                assert all(str(v)==baseline[k] for k,v in values.items() if k not in ('attempts','wins','available'))
            rows.append(dict(region=region,profile=profile,attempt=attempt,win=win,
                             other=other,seed=seed,**values))
write(Path(f'{region}-{start}.csv'),rows)
