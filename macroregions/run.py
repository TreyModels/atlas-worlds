"""Regional footprint experiment. Input: unpacked Cliopatria v0.0.1 GeoJSON."""
import csv, json, sys
from pathlib import Path
from collections import Counter
import numpy as np
import shapely as s
from shapely.geometry import shape,box
from shapely.ops import transform
from pyproj import Transformer
import matplotlib.pyplot as plt

OUT=Path(__file__).resolve().parent
land_file=OUT.parent/'research/frontier-atlas/model/data/ne_110m_land.geojson'
WINDOWS={'Europe':(-12,34,42,72),'East Asia':(98,20,146,52)}
# A surrounding belt permits spillovers, including expansion on Mediterranean shores.
DOMAINS={'Europe':(-15,26,49,73),'East Asia':(92,16,150,57)}
RENAMES={'Cassander':'Macedon (Cassander)','Lysimachus':'Kingdom of Lysimachus',
         'Ptolemy':'Ptolemaic Kingdom','Seleucus I Nicator':'Seleucid Empire'}
EXCLUDE={'Greek City-States','Etruscans','Antigonus'}
# Collectives left unassigned. Antigonus I died in 301 BCE.
def polys(path):
    for line in open(path):
        if line.startswith('{ "type": "Feature"'):
            f=json.loads(line.rstrip(',\n'))
            p=f['properties']
            if p['FromYear']<=-300<=p['ToYear'] and p['Type'] in ('POLITY','LEADER') and not p['Name'].startswith('(') and p['Name'] not in EXCLUDE:
                yield RENAMES.get(p['Name'],p['Name']),s.make_valid(shape(f['geometry'])),p['Area']

def writer(name,header):
    handle=(OUT/name).open('w',newline='')
    w=csv.writer(handle);w.writerow(header)
    return handle,w

def setup(region, *, records=None, with_points=False):
    core=box(*WINDOWS[region]); domain=box(*DOMAINS[region])
    if region=='Europe':
        countries=json.loads((OUT/'countries.geojson').read_text())['features']
        europe=s.union_all([s.make_valid(shape(f['geometry'])) for f in countries if f['properties']['CONTINENT']=='Europe'])
        # European Thrace (modern Turkey) is on the European side of the straits.
        turkey=next(s.make_valid(shape(f['geometry'])) for f in countries if f['properties']['ADMIN']=='Turkey')
        thrace=min(turkey.geoms,key=lambda g:g.centroid.x)
        core=core.intersection(europe.union(thrace))
    project=Transformer.from_crs(4326,6933,always_xy=True).transform
    domain=transform(project,domain);core=transform(project,core)
    land=s.union_all([s.make_valid(shape(f['geometry'])).intersection(box(*DOMAINS[region])) for f in json.loads(land_file.read_text())['features']])
    land=transform(project,land)
    step=np.sqrt(1000)*1000
    xmin,ymin,xmax,ymax=domain.bounds
    gx,gy=np.meshgrid(np.arange(xmin,xmax,step),np.arange(ymin,ymax,step))
    cells=s.box(gx,gy,gx+step,gy+step)
    pieces=s.intersection(cells,land)
    area=s.area(pieces)/1e6
    valid=area>1
    row,col=np.where(valid); pieces=pieces[valid]
    area=area[valid]; inside=s.area(s.intersection(pieces,core))/1e6
    points=s.point_on_surface(pieces)
    grid=np.full(valid.shape,-1);grid[row,col]=np.arange(len(area))
    adj=[]
    for dr,dc in [(1,0),(-1,0),(0,1),(0,-1)]:
        r=row+dr;c=col+dc
        ok=(r>=0)&(c>=0)&(r<grid.shape[0])&(c<grid.shape[1])
        ids=np.arange(len(area));ids[ok]=np.where(grid[r[ok],c[ok]]>=0,grid[r[ok],c[ok]],ids[ok])
        adj.append(ids)
    start=np.zeros(len(area),int);names={0:'unassigned'}
    # Give smaller mapped entities precedence on overlapping cell centers.
    for name,geom,total in sorted(features if records is None else records,key=lambda t:-t[2]):
        local=geom.intersection(box(*DOMAINS[region]))
        if local.is_empty:continue
        mask=s.intersects(transform(project,local),points)
        if mask.any():
            ident=len(names);names[ident]=name;start[mask]=ident
    result = area,inside,np.array(adj),start,names,row,col
    if with_points:
        inverse=Transformer.from_crs(6933,4326,always_xy=True)
        return (*result, *inverse.transform(s.get_x(points),s.get_y(points)))
    return result

def simulate(region,seed,settings):
    area,inside,adj,start,names,row,col=settings
    rng=np.random.default_rng(seed);owner=start.copy();nextid=max(names)+1
    for t in range(0,2001,5):
        # Astronomical -299 is civil 300 BCE; 2,000 elapsed years ends in 1701 CE.
        y=t-299
        regional=np.bincount(owner,weights=inside,minlength=nextid)
        domain=np.bincount(owner,weights=area,minlength=nextid)
        ids=np.flatnonzero(regional[1:]>0)+1
        assert np.isclose(regional.sum(),inside.sum())
        if t%25==0:
            for i in ids:
                details.writerow([region,seed,t,y,names.get(i,f'Local polity {i}'),round(regional[i]),round(domain[i])])
        summary.writerow([region,seed,t,y,len(ids),round(max(regional[ids],default=0)),round(sum(regional[ids])),round(regional[0])])
        if t==0 and seed==1:
            for i in ids: roster.writerow([region,names[i],round(regional[i]),round(domain[i])])
        if t==2000:break
        # Local stochastic competition. Each cell samples one neighbor per five years.
        neighbor=adj[rng.integers(4,size=len(owner)),np.arange(len(owner))]
        rival=owner[neighbor]
        # Diminishing size advantage; local cohesion protects surrounded cells.
        cohesion=(owner[adj]==owner).mean(axis=0)
        share=(domain[rival]+1000)**.30/((domain[rival]+1000)**.30+(domain[owner]+1000)**.30)
        p=.35*share*(1-.55*cohesion)
        p=np.where(owner==0,.30,p)
        changes=(rival>0)&(rival!=owner)&(rng.random(len(owner))<p)
        new=owner.copy();new[changes]=rival[changes]
        # A regional secession cuts off one side of a large polity around a local center.
        for i in np.flatnonzero(domain[1:]>60000)+1:
            if rng.random()>=.004:continue
            members=np.flatnonzero(new==i)
            if len(members)<4:continue
            a,b=rng.choice(members,2,replace=False)
            distance_a=(row[members]-row[a])**2+(col[members]-col[a])**2
            distance_b=(row[members]-row[b])**2+(col[members]-col[b])**2
            new[members[distance_a<distance_b]]=nextid;nextid+=1
        births=np.flatnonzero((new==0)&(rng.random(len(owner))<.000015))
        for idx in births:new[idx]=nextid;nextid+=1
        owner=new

if __name__ == '__main__':
    features=list(polys(sys.argv[1]))
    hs,summary=writer('trajectories.csv',['region','seed','elapsed','astronomical_year','states','largest_km2','assigned_km2','unassigned_km2'])
    hd,details=writer('polities.csv',['region','seed','elapsed','astronomical_year','polity','inside_km2','simulation_domain_km2'])
    hr,roster=writer('starting-polities.csv',['region','polity','inside_km2','simulation_domain_km2'])
    fig,axes=plt.subplots(1,2,figsize=(13,6),layout='constrained')
    for ax,region in zip(axes,WINDOWS):
        settings=setup(region)
        area,inside,adj,start,names,row,col=settings
        mask=inside>0
        colors=plt.cm.tab20((start*7)%20);colors[start==0]=[.85,.85,.83,1]
        ax.scatter(col[mask],row[mask],color=colors[mask],s=5,marker='s',linewidth=0)
        for i in np.unique(start[mask]):
            if not i:continue
            k=(start==i)&mask
            if inside[k].sum()>85000 or names[i]=='Roman Republic':
                ax.text(np.median(col[k]),np.median(row[k]),names[i],fontsize=7,ha='center')
        ax.set_aspect('equal');ax.set_title(region);ax.axis('off')
        for seed in range(1,25):simulate(region,seed,settings)
    fig.suptitle('Starting map · circa 300 BCE\nGray land has no individually assigned polity in this reconstruction')
    fig.savefig(OUT/'start.png',dpi=165)
    for h in [hs,hd,hr]:h.close()
