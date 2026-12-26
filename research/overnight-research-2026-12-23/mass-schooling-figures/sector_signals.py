"""Count observed sector changes and check signals of pupil demand and school capacity."""
from pathlib import Path
import numpy as np
import pandas as pd
from textbook_audit import estimate

OUT=Path(__file__).resolve().parent
panel=pd.read_csv(OUT/'sector_panel.csv.gz')
descriptions=[]; estimates=[]; ledger=[]
for level,p in panel.groupby('level'):
    p=p.set_index(['code','year']).sort_index()
    for target in ['public','teachers','pressure','feeder']:
        if target in ['teachers','pressure'] and level=='secondary': continue
        if target=='feeder' and level!='lower': continue
        h=3 if target in ['teachers','pressure'] else 5
        cols={'public':['public','private','age'],'teachers':['teachers','private','age'],
              'pressure':['teachers','public','private','age'],'feeder':['feeder','public','private','age']}[target]
        parts=[]
        for i,offset in enumerate([0,h,2*h,h+1,2*h+1]):
            a=p[cols].reset_index().dropna()
            a['year']-=offset
            parts.append(a.set_index(['code','year']).add_suffix(str(i)))
        g=pd.concat(parts[:3],axis=1,join='inner').dropna()
        g=g[(g>0).all(axis=1)].reset_index().join(p.region.rename('region0'),on=['code','year'])
        g=g[g.groupby('code').code.transform('size')>=2].copy()
        if target in ['teachers','public']:
            for cut in [2024,2019]:
                z=g[g.year+2*h<=cut].sort_values('year').drop_duplicates('code',keep='last').copy()
                z['private_gain']=100*(z.private1/z.private0-1)
                z['target_gain']=100*(z[target+'2']/z[target+'1']-1)
                z['prior_gain']=100*(z[target+'1']/z[target+'0']-1)
                for key,f in [('private_rose',z[z.private_gain>0]),('private_flat_or_fell',z[z.private_gain<=0])]:
                    descriptions.append(dict(level=level,target=target,last=cut,group=key,countries=len(f),
                        target_rose=sum(f.target_gain>0),target_slowed=sum(f.target_gain<f.prior_gain),
                        median_target_gain=f.target_gain.median(),median_private_gain=f.private_gain.median()))
                ledger.append(z[['code','region0','year','private_gain','target_gain','prior_gain']].assign(level=level,target=target,last=cut))
        if target=='pressure':
            # Rising public pupils per public teacher is an observable pressure measure.
            g['x']=np.log(g.public1/g.teachers1)-np.log(g.public0/g.teachers0)
            g['y']=np.log(g.private2/g.private1)
        elif target in ['public','feeder']:
            g['x']=np.log(g.private1/g.private0) if target=='public' else np.log(g.feeder1/g.feeder0)
            g['y']=np.log(g.public2/g.public1)
        else: continue
        for k in cols: g[k+'0']=np.log(g[k+'0'])
        g['agegain']=np.log(g.age1)-g.age0
        controls=[k+'0' for k in cols if k!='age']+['agegain']
        fits=[('all',g),('East Asia and Pacific',g[g.region0.eq('East Asia & Pacific')]),
              ('South Asia',g[g.region0.eq('South Asia')]),('Latin America and Caribbean',g[g.region0.eq('Latin America & Caribbean')]),
              ('Sub-Saharan Africa',g[g.region0.eq('Sub-Saharan Africa')])]
        if target=='pressure':
            alt=g.join(parts[3].join(parts[4],how='inner'),on=['code','year'],how='inner')
            alt=alt[(alt.private3>0)&(alt.private4>0)]
            fits.extend([('pressure_common_adjacent',alt),('pressure_common_gap',alt.assign(y=np.log(alt.private4/alt.private3))),
                         ('pre2020',g[g.year+2*h<=2019])])
            for country in sorted(g.code.unique()):
                fits.append(('omit_'+country,g[g.code.ne(country)]))
            previous=g.assign(prior_private=np.log(g.private1)-g.private0)
            for label,subset in [('prior_private',previous),('prior_private_gap',alt.assign(prior_private=np.log(alt.private1)-alt.private0,y=np.log(alt.private4/alt.private3)))]:
                subset=subset[subset.groupby('code').code.transform('size')>=2]
                if subset.code.nunique()>=8 and len(subset)>=30:
                    q=estimate(subset[['code','year','x','y',*controls,'prior_private']],controls+['prior_private'],True)
                    estimates.append(dict(level=level,target=target,spec=label,systems=q['systems'],windows=q['windows'],
                                          r=q['estimate'],low=q['correlation_low'],high=q['correlation_high']))
        if target=='feeder':
            future=parts[3].join(parts[4],how='inner')
            z=g.join(future,on=['code','year'],how='inner')
            z=z[(z[[k+str(i) for k in cols for i in (3,4)]]>0).all(axis=1)]
            for st in ('public','private'):
                for gap in (0,1):
                    outcome=np.log(z[st+('4' if gap else '2')]/z[st+('3' if gap else '1')])
                    fits.append((st+'_common_gap_'+str(gap),z.assign(y=outcome)))
        for spec,z in fits:
            z=z[z.groupby('code').code.transform('size')>=2]
            r=dict(level=level,target=target,spec=spec,systems=z.code.nunique(),windows=len(z))
            if r['systems']>=8 and len(z)>=30:
                fit=estimate(z[['code','year','x','y',*controls]],controls,True)
                r.update(r=fit['estimate'],low=fit['correlation_low'],high=fit['correlation_high'])
            estimates.append(r)
for file,rows in [('sector_signals',estimates),('sector_directions',descriptions)]:
    pd.DataFrame(rows).to_csv(OUT/(file+'.csv'),index=False,float_format='%.9g')
pd.concat(ledger).to_csv(OUT/'sector_last_periods.csv',index=False,float_format='%.9g')
