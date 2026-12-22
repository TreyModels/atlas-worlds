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
for line in open(__import__('sys').argv[1]):
 if not line.startswith('{ "type": "Feature"'):continue
 f=json.loads(line.rstrip(',\n'));a=f['properties']
 for y,n,r in [(117,'Roman Empire',0),(117,'Han Dynasty',1),(1701,'Qing Dynasty',1),(1701,'Tsardom of Russia',0)]:
  if a['Name']==n and a['FromYear']<=y<=a['ToYear']:
   print(n,y,transform(p,s.make_valid(shape(f['geometry']))).intersection(regions[r]).area/1e6)
