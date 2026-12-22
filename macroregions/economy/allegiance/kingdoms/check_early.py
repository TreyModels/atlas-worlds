from shapely.geometry import box,shape
from shapely.ops import transform
import shapely as s,json
from pyproj import Transformer
p=Transformer.from_crs(4326,6933,always_xy=True).transform
cs=json.load(open('macroregions/countries.geojson'))['features']
eu=s.union_all([s.make_valid(shape(f['geometry'])) for f in cs if f['properties']['CONTINENT']=='Europe'])
tr=next(shape(f['geometry']) for f in cs if f['properties']['ADMIN']=='Turkey')
eu=eu.union(min(tr.geoms,key=lambda g:g.centroid.x)).intersection(box(-12,34,42,72))
asia=box(98,20,146,52)
land=s.union_all([s.make_valid(shape(f['geometry'])) for f in json.load(open('research/frontier-atlas/model/data/ne_110m_land.geojson'))['features']])
regions=[transform(p,eu.intersection(land)),transform(p,asia.intersection(land))]
from pathlib import Path
import csv,numpy as np,sys
root=Path(__file__).resolve().parent
history={}
for line in open(sys.argv[1]):
 if not line.startswith('{ "type": "Feature"'):continue
 f=json.loads(line.rstrip(',\n'));a=f['properties']
 if a['Name'] not in ('Qin','Roman Republic'):continue
 reg=int(a['Name']=='Qin')
 if not -310<=a['ToYear'] or a['FromYear']>-218:continue
 area=transform(p,s.make_valid(shape(f['geometry']))).intersection(regions[reg]).area/1e6
 for y in range(max(-300,a['FromYear']),min(-219,a['ToYear'])+1):
    history[a['Name'],y]=area
with (root/'early-benchmarks.csv').open('w') as out:
 w=csv.writer(out);w.writerow(['polity','historical_BCE','simulation_BCE','arm','historical_km2','median_km2','min_km2','max_km2','shortfall_km2','seeds_reaching'])
 for reg,name in [('Europe','Roman Republic'),('East Asia','Qin')]:
  for arm in ['local','units','sea','both']:
   with (root/f'polities-{reg}-{arm}.csv').open() as data:
    v={(int(r['elapsed']),int(r['seed'])):float(r['area_km2']) for r in csv.DictReader(data) if r['polity']==name}
   for y in range(-300,-219):
    h=history[name,y]; t=5*round((300+y)/5)
    sims=[v.get((t,i),0) for i in range(1,25)]
    w.writerow([name,-y,300-t,arm,h,np.median(sims),min(sims),max(sims),h-np.median(sims),sum(a>=h for a in sims)])
