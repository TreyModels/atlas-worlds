from pathlib import Path
import csv,sys,json
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
from scipy.sparse.csgraph import minimum_spanning_tree
from matplotlib.collections import PolyCollection
out=Path(__file__).resolve().parent
model=out.parent/'research/frontier-atlas/model'
sys.path.insert(0,str(model/'hydraulic'))
from polity_experiment import partition
land=json.loads((model/'data/ne_110m_land.geojson').read_text())
polygons=[]
for feature in land['features']:
    geometry=feature['geometry']
    pieces=geometry['coordinates'] if geometry['type']=='MultiPolygon' else [geometry['coordinates']]
    polygons.extend(p[0] for p in pieces)
fig,axes=plt.subplots(1,2,figsize=(12,6))
with (out/'clusters.csv').open('w') as file:
    writer=csv.writer(file)
    writer.writerow(['region','catchment','cluster','longitude','latitude'])
    for ax,(region,bounds) in zip(axes,[('china',(97,124,20,43)),('europe',(-26,43,33,73))]):
        data=np.genfromtxt(model/'hydraulic'/f'{region}-catchments.csv',names=True,delimiter=',')
        lon,lat=np.deg2rad([data['lon'],data['lat']])
        points=np.column_stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])
        tree=tuple(zip(*minimum_spanning_tree(cdist(points,points)).nonzero()))
        area=data['area_km2']
        production=(.15+data['farm_index'])*np.sqrt(area/np.median(area))
        weights=.5*(area/area.sum()+production/production.sum())
        groups=partition(set(range(len(data))),tree,weights,48)
        labels=np.zeros(len(data),int)
        for i,group in enumerate(groups,1): labels[list(group)]=i
        assert set(labels)==set(range(1,49))
        for row,label in zip(data,labels): writer.writerow([region,int(row['id']),label,row['lon'],row['lat']])
        ax.add_collection(PolyCollection(polygons,facecolors='#e8e3da',edgecolors='#afa99c',linewidths=.4))
        for i,g in enumerate(groups,1):
            ids=sorted(g)
            ax.scatter(data['lon'][ids],data['lat'][ids],s=10,color=plt.cm.tab20((i*7)%20))
        ax.axis(bounds); ax.set_aspect(1/np.cos(np.deg2rad(np.mean(bounds[2:])))); ax.set_title(f'{region.title()} · {len(data):,} catchments'); ax.axis('off')
fig.suptitle('48 local clusters per study window')
fig.text(.5,.06,'Each dot is a catchment center. Colors distinguish geographic groups, not historical states.',ha='center')
fig.savefig(out/'clusters.png',dpi=175,bbox_inches='tight')
