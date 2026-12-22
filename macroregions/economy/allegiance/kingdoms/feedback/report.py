from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
bench=pd.read_csv(root.parent/'early-benchmarks.csv').query("arm=='both'")
rows=[]
fig,axes=plt.subplots(1,2,figsize=(11,4.2),layout='constrained')
for ax,(region,polity) in zip(axes,[('Europe','Roman Republic'),('East Asia','Qin')]):
 h=bench.query('polity==@polity')
 ax.step(-h.historical_BCE,h.historical_km2/1e3,where='post',color='black',label='Historical map')
 for arm in ['control','momentum','weight','combined']:
    data=pd.read_csv(root/f'polities-{region}-{arm}.csv')
    if arm=='control':
        prior=pd.read_csv(root.parent/f'polities-{region}-both.csv').query('elapsed<=100')
        assert prior[['seed','elapsed','polity']].reset_index(drop=True).equals(data[['seed','elapsed','polity']])
        np.testing.assert_allclose(data.area_km2,prior.area_km2)
    g=data.query('polity==@polity').set_index(['elapsed','seed']).reindex(pd.MultiIndex.from_product([range(0,101,5),range(1,25)],names=['elapsed','seed'])).fillna(0)
    for b in h.itertuples():
        k=g.loc[300-b.simulation_BCE]
        rows.append([polity,b.historical_BCE,b.simulation_BCE,arm,b.historical_km2,k.area_km2.median(),k.sphere_km2.median(),(k.area_km2>=b.historical_km2).sum(),(k.sphere_km2>=b.historical_km2).sum(),k.sphere_km2.max()])
    if arm in ('control','combined'):
        for metric in (['area_km2'] if arm=='control' else ['area_km2','sphere_km2']):
            z=g[metric].groupby('elapsed').median();sel=z.index<=80
            ax.plot(z.index[sel]-300,z[sel]/1e3,label={'control':'Earlier model','combined':'Feedback'}[arm]+(' incl. tributaries' if metric=='sphere_km2' else ' direct'))
 ax.set_title(polity);ax.set_xlabel('Year (BCE)');ax.set_xticks([-300,-280,-260,-240,-220],['300','280','260','240','220'])
axes[0].set_ylabel('Thousand km²');axes[0].legend(fontsize=8)
fig.savefig(root/'early-histories.png',dpi=170)
s=pd.DataFrame(rows,columns=['polity','historical_BCE','simulation_BCE','arm','history','direct','sphere','direct_hits','sphere_hits','max_sphere'])
s.to_csv(root/'results.csv',index=False)
print(s.query('(polity=="Qin" and historical_BCE in [230,221]) or (polity=="Roman Republic" and historical_BCE in [272,264])').round().to_string(index=False))
