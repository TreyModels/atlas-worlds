from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
d=pd.concat(pd.read_csv(p) for p in root.glob('regional-*.csv'))
keys=['region','seed','elapsed']
assert len(d)==24*2*4*91
targets={'Europe':2588186.2046526754,'East Asia':3487796.741385345}
records=[]
contrasts=[]
for region,target in targets.items():
    base=pd.read_csv(root.parents[1]/'communities'/f'regional-{region}-local.csv').query('elapsed<=450').set_index(keys).sort_index()
    local=d.query('region==@region and arm=="local"').set_index(keys).sort_index()
    for col in base.select_dtypes('number').columns:np.testing.assert_allclose(base[col],local[col],rtol=1e-12,atol=1e-8)
    for arm,g in d[d.region==region].groupby('arm'):
        near=g.query('elapsed==415')
        peak=g.query('elapsed<=415').groupby('seed').largest_km2.max()
        window=g.query('elapsed>=395 and elapsed<=435').groupby('seed').largest_km2.max()
        records.append([region,arm,target,near.largest_km2.median(),near.largest_km2.max(),sum(near.largest_km2>=target),sum(peak>=target),sum(window>=target),near.states.median()])
    x=d.query('region==@region and elapsed==415').pivot(index='seed',columns='arm',values='largest_km2')
    for name,c in [('units only',x.units-x.local),('sea only',x.sea-x.local),('both',x.both-x.local),('interaction',x.both-x.units-x.sea+x.local)]:
        contrasts.append([region,name,c.mean(),(c>0).sum(),(c<0).sum()])
s=pd.DataFrame(records,columns=['region','arm','target','median_km2','max_km2','at_116','ever_by_116','during_96_136','states'])
s.to_csv(root/'comparison.csv',index=False)
c=pd.DataFrame(contrasts,columns=['region','contrast','mean_change_km2','increases','decreases'])
c.to_csv(root/'paired.csv',index=False)
print(s.round().to_string(index=False));print(c.round().to_string(index=False))
fig,axes=plt.subplots(1,2,figsize=(11,4),sharey=True,layout='constrained')
for ax,(region,g) in zip(axes,d.groupby('region')):
    for arm,label in [('local','Earlier model'),('units','Group transfers'),('sea','Sea links'),('both','Both')]:
        med=g[g.arm==arm].groupby('elapsed').largest_km2.median()/1e6
        ax.plot(med.index-299,med,label=label)
    ax.scatter([117],[targets[region]/1e6],marker='D',c='black',label='Historical benchmark')
    ax.set_title(region);ax.set_xticks([-299,-199,-99,1,117],['300 BCE','200 BCE','100 BCE','1 CE','117 CE'])
axes[0].set_ylabel('Largest state in region (million km²)');axes[1].legend(fontsize=8)
fig.suptitle('Median of 24 simulated histories per treatment')
fig.savefig(root/'comparison.png',dpi=160)
