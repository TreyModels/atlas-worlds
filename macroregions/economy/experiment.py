"""Matched area versus economic capacity on the original regional grid."""
import argparse
import csv
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run import polys,setup
from agriculture import potential

ROOT=Path(__file__).resolve().parent
ARMS={'area':1.,'economy':1.,'economy_low':.75,'economy_high':1.25}
def regional_inputs(region,source):
    from population import initial_density
    records=list(polys(source))
    area,inside,adj,start,names,row,col,lon,lat=setup(region,records=records,with_points=True)
    farm=potential(lon,lat)
    people=area*initial_density(lon,lat)
    assert np.isfinite(people).all() and np.all(people>=0) and people.sum()>0
    np.savez_compressed(ROOT/f'{region}-cells.npz',area=area,inside=inside,adj=adj,start=start,
                        row=row,col=col,lon=lon,lat=lat,farm=farm,people=people,
                        ids=list(names),names=list(names.values()))
def outputs(name,header):
    f=name.open('w',newline='');w=csv.writer(f);w.writerow(header.split(','));return f,w
def simulate(region,seed,arm,grid,reg,details):
    area,inside,adj,start,row,col,farm,initial=(grid[k] for k in ('area','inside','adj','start','row','col','farm','people'))
    names=dict(zip(grid['ids'],grid['names']))
    idx=np.arange(len(area));fraction=inside/area
    owner=start.copy();nextid=max(names)+1
    people=initial.copy()*ARMS[arm]
    authority=np.where(owner>0,1.,0.)
    ceiling=area*(5+120*farm)
    # Shared unit of account for the small-state offset: area-equivalent of receipts.
    initial_surplus=np.maximum(0,np.minimum(ceiling,initial*(1+.8*farm))-initial)
    reference=.18*initial_surplus.sum()/area.sum()
    streak=np.zeros(nextid,int); longest=0
    for t in range(0,2001,5):
        food=np.minimum(ceiling,people*(1+.8*farm))
        surplus=np.maximum(0,food-people)
        receipts=.18*authority*surplus
        def total(value):return np.bincount(owner,weights=value,minlength=nextid)
        regional=total(inside);domain=total(area); revenue=total(receipts)
        ids=np.flatnonzero(regional[1:]>0)+1
        pop_region=total(people*fraction);tax_region=total(receipts*fraction)
        biggest=ids[np.argmax(regional[ids])]
        if len(streak)<nextid:streak=np.pad(streak,(0,nextid-len(streak)))
        if t:
            # Consecutive five-year intervals above threshold at both ends for the same owner.
            prior_over=np.pad(prior_over,(0,nextid-len(prior_over)))
            streak=np.where(prior_over & (regional>=1e6),streak+5,0)
            streak[0]=0
            longest=max(longest,streak.max())
        prior_over=regional>=1e6
        elapsed=[region,seed,arm,t]
        reg.writerow([*elapsed,len(ids),regional[biggest],regional[ids].sum(),regional[0],pop_region.sum(),
                      pop_region[ids].sum(),tax_region[ids].sum(),pop_region[biggest],tax_region[biggest],longest])
        if t%25==0:
            for i in ids:
                details.writerow([*elapsed,names.get(i,f'Local polity {i}'),regional[i],pop_region[i],tax_region[i]])
        if t==2000:break
        # Independent step streams prevent a split in one arm from shifting future cell draws.
        rng=np.random.default_rng([seed,t])
        neighbor=adj[rng.integers(4,size=len(area)),idx]
        trial=rng.random(len(area));birth_draw=rng.random(len(area))
        rival=owner[neighbor]
        cohesion=(owner[adj]==owner).mean(axis=0)
        resource=domain if arm=='area' else revenue/reference
        strength=(resource+1000)**.30
        share=strength[rival]/(strength[rival]+strength[owner])
        probability=np.where(owner==0,.30,.35*share*(1-.55*cohesion))
        new=owner.copy()
        changes=(rival>0)&(owner!=rival)&(trial<probability)
        new[changes]=rival[changes]
        # First row k of this step's independent ruler draws always serves ID k.
        lotteries=np.random.default_rng([seed,t,1]).random((nextid,3))
        for i in np.flatnonzero((domain>60000)&(lotteries[:,0]<.004)):
            if not i:continue
            members=np.flatnonzero(new==i)
            if len(members)<4:continue
            n=len(members)
            a=int(lotteries[i,1]*n); b=int(lotteries[i,2]*(n-1))
            a,b=members[a],members[b+(b>=a)]
            da=(row[members]-row[a])**2+(col[members]-col[a])**2
            db=(row[members]-row[b])**2+(col[members]-col[b])**2
            new[members[da<db]]=nextid;nextid+=1
        for i in np.flatnonzero((new==0)&(birth_draw<.000015)):
            new[i]=nextid;nextid+=1
        authority=np.where(new==0,0,np.where(new!=owner,.25,1-(1-authority)*np.exp(-5/40)))
        # 0.2% maximum annual population growth; subsistence shortfalls reduce growth.
        abundance=np.divide(food-people,people,out=np.zeros_like(food),where=people>0)
        growth=np.clip(.005*abundance,-.02,.002)
        people*=np.exp(5*growth)
        owner=new

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('region',choices=['Europe','East Asia'])
    parser.add_argument('--source');parser.add_argument('--arm',choices=ARMS)
    args=parser.parse_args()
    if args.source:regional_inputs(args.region,args.source)
    if args.arm:
        grid=dict(np.load(ROOT/f'{args.region}-cells.npz'))
        f,r=outputs(ROOT/f'regional-{args.region}-{args.arm}.csv','region,seed,arm,elapsed,states,largest_km2,assigned_km2,unassigned_km2,population,governed_population,revenue,largest_people,largest_revenue,longest_million_km2_spell')
        g,p=outputs(ROOT/f'polities-{args.region}-{args.arm}.csv','region,seed,arm,elapsed,polity,area_km2,people,revenue')
        for seed in range(1,25):simulate(args.region,seed,args.arm,grid,r,p)
        f.close();g.close()
