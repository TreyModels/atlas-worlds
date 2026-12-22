import argparse
import csv
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))



ROOT=Path(__file__).resolve().parent
ANNEX={'baseline':1.,'resist':1/3,'local':1/3,'easier':.5,'harder':.15}
def outputs(name,header):
    f=name.open('w',newline='');w=csv.writer(f);w.writerow(header.split(','));return f,w
def simulate(region,seed,arm,grid,reg,details):
    area,inside,adj,start,row,col,farm,initial=(grid[k] for k in ('area','inside','adj','start','row','col','farm','people'))
    names=dict(zip(grid['ids'],grid['names']))
    idx=np.arange(len(area));fraction=inside/area
    units=arm in ('units','both')
    maritime=arm in ('sea','both')
    net=dict(np.load(ROOT/f'{region}-network.npz'))
    unit,seats,nodes,offsets,neighbors=(net[k] for k in ('unit','seats','nodes','offsets','neighbors'))
    maritime_src=np.repeat(nodes,np.diff(offsets))
    delegated=sea_transfers=0
    owner=start.copy();nextid=max(names)+1
    people=initial.copy()
    partner=np.zeros(len(area),int);kind=np.zeros(len(area),int)
    authority=np.where(owner>0,1.,0.)
    ceiling=area*(5+120*farm)
    # Shared unit of account for the small-state offset: area-equivalent of receipts.
    initial_surplus=np.maximum(0,np.minimum(ceiling,initial*(1+.8*farm))-initial)
    reference=.18*initial_surplus.sum()/area.sum()
    streak=np.zeros(nextid,int); longest=0
    for t in range(0,451,5):
        food=np.minimum(ceiling,people*(1+.8*farm))
        surplus=np.maximum(0,food-people)
        receipts=.18*authority*surplus
        def total(value):return np.bincount(owner,weights=value,minlength=nextid)
        regional=total(inside);domain=total(area); revenue=total(receipts)
        # Agreements require a living neighboring partner. Communities keep their land.
        adjacent_partner=(owner[adj]==partner).any(axis=0)
        if maritime:
            linked=partner[maritime_src]==owner[neighbors]
            adjacent_partner[maritime_src[linked]]=True
        active=(partner>0)&(owner==0)&(people>0)&adjacent_partner
        partner[~active]=0;kind[~active]=0
        fees=surplus*np.select([kind==1,kind==2],[.05,.02],default=0.)
        revenue+=np.bincount(partner,weights=fees,minlength=nextid)
        assert not np.any(active & (owner!=0))
        ids=np.flatnonzero(regional[1:]>0)+1
        pop_region=total(people*fraction);tax_region=total(receipts*fraction)+np.bincount(partner,weights=fees*fraction,minlength=nextid)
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
                      pop_region[ids].sum(),tax_region[ids].sum(),pop_region[biggest],tax_region[biggest],longest,inside[(owner==0)&(people>0)].sum(),inside[kind==1].sum(),inside[kind==2].sum(),delegated,sea_transfers])
        if True:
            for i in ids:
                details.writerow([*elapsed,names.get(i,f'Local polity {i}'),regional[i],pop_region[i],tax_region[i]])
        if t==450:break
        # Independent step streams prevent a split in one arm from shifting future cell draws.
        rng=np.random.default_rng([seed,t])
        neighbor=adj[rng.integers(4,size=len(area)),idx]
        trial=rng.random(len(area));birth_draw=rng.random(len(area))
        if maritime:
            # Use an otherwise empty land-neighbor slot; preserve ordinary land contacts.
            sea_rng=np.random.default_rng([seed,t,3])
            slot=offsets[:-1]+(sea_rng.random(len(nodes))*np.diff(offsets)).astype(int)
            via=sea_rng.random(len(nodes))<1/3
            neighbor[nodes[via]]=neighbors[slot[via]]
        rival=owner[neighbor]
        cohesion=(owner[adj]==owner).mean(axis=0)
        resource=domain if arm=='area' else revenue/reference
        strength=(resource+1000)**.30
        share=strength[rival]/(strength[rival]+strength[owner])
        probability=np.where(owner==0,.30,.35*share*(1-.55*cohesion))
        new=owner.copy()
        changes=(rival>0)&(owner!=rival)&(trial<probability)
        if arm!='baseline':
            # Same initial contact draws as baseline; settlement decision uses its own stream.
            extra=np.random.default_rng([seed,t,2])
            end=extra.random(len(area))<.10
            partner[end]=0;kind[end]=0
            local_contact=changes&(owner==0)&(people>0)
            # Agreements restrain the contracting state only; other neighbors may still act.
            peace=local_contact&(partner==rival)
            local_contact &= ~peace
            changes[peace]=False
            outcome=extra.random(len(area))
            retained=local_contact&(outcome>=1/3)
            changes[retained]=False
            if arm!='resist':
                deal=retained&(partner==0)
                kind[deal]=np.where(outcome[deal]<(1+1/3)/2,1,2)
                partner[deal]=rival[deal]
        new[changes]=rival[changes]
        if maritime:
            sea_transfers+=changes[nodes[via]].sum()
        if units:
            # A seat that switches can deliver the portion of its unit still under
            # the same authority. A third party's land or protected local pact is excluded.
            seat=seats[unit].copy()
            # Small realms may adhere as a whole. Most populous cell serves as seat;
            # territories above the cutoff continue to switch in provincial groups.
            small=(owner>0)&(domain[owner]<=200000)
            order=np.argsort(-people,kind='stable')
            who,first=np.unique(owner[order],return_index=True)
            capitals=np.zeros(nextid,int);capitals[who]=order[first]
            seat[small]=capitals[owner[small]]
            follow=changes[seat] & (owner==owner[seat]) & ~changes
            follow &= ~((owner==0)&(partner>0))
            delegated+=follow.sum()
            new[follow]=rival[seat[follow]]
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
    region,arm=sys.argv[1:]
    grid=dict(np.load(ROOT.parents[1]/f'{region}-cells.npz'))
    f,r=outputs(ROOT/f'regional-{region}-{arm}.csv','region,seed,arm,elapsed,states,largest_km2,assigned_km2,unassigned_km2,population,governed_population,revenue,largest_people,largest_revenue,longest_million_km2_spell,inhabited_local_km2,tribute_km2,trade_km2,additional_cells_transferred,sea_transfers')
    g,p=outputs(ROOT/f'polities-{region}-{arm}.csv','region,seed,arm,elapsed,polity,area_km2,people,revenue')
    for seed in range(1,25):simulate(region,seed,arm,grid,r,p)
    f.close();g.close()
