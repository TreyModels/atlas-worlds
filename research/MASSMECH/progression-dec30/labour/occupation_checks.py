import pandas as pd,numpy as np
from local_fit import fit
w=pd.read_csv('occupation_windows.csv')
p=pd.read_csv('occupation_panel.csv')
out=[]
for (level,metric),g in w.query("horizon==3 and metric in ['L1','L34']").groupby(['level','metric']):
    for name,x in [('all',g),('without_large',g[g.dx.abs()<=10]),('without_MUS',g[g.iso!='MUS']),('no2020',g[(g.year!=2020)&(g.year+3!=2020)])]:
        r=fit(x,'adjusted')
        if r:out.append(dict(level=level,metric=metric,sample=name,**r))
    for iso in g.iso.unique():
        r=fit(g[g.iso!=iso],'adjusted')
        if r:out.append(dict(level=level,metric=metric,sample='omit_'+iso,**r))
f=pd.DataFrame(out)
f.to_csv('occupation_checks.csv',index=False)
print(f.query("sample in ['without_large','without_MUS','no2020']").round(2).to_string(index=False))
print(f.query("sample.str.startswith('omit_')").groupby(['level','metric']).slope.agg(['min','max']).round(2))
# Bounds on a fixed linear association with prime-age spread, conditional
# on calendar time and initial exposure only; no imputed age-by-education cells.
out=[]
for k,g in p.groupby('level'):
    s=g.merge(g.assign(year=g.year-3),on=['iso','source','year'],suffixes=('','_e'))
    s=s[(s.oldnotes==s.oldnotes_e)&(s.popnote==s.popnote_e)&(s.nationalnotes==s.nationalnotes_e)&(s.primenotes==s.primenotes_e)]
    for tier in ['L1','L34']:
        x=s.dropna(subset=[tier+'_lo',tier+'_hi',tier+'_lo_e',tier+'_hi_e']).copy()
        x['dx']=x.prime_spread_e-x.prime_spread
        x['lower']=x[tier+'_lo_e']-x[tier+'_hi']
        x['upper']=x[tier+'_hi_e']-x[tier+'_lo']
        for label,v in [('all',x),('rising',x[x.dx>0])]:
            X=np.column_stack([np.ones(len(v)),v.dx/10,v.year-2010,v.prime_spread])
            wt=1/v.groupby('iso').iso.transform('size').values
            coeff=np.linalg.pinv(X*np.sqrt(wt[:,None]))[1]*np.sqrt(wt)
            # Reuse shared survey dates to tighten the bounds.
            z=pd.concat([v[['iso','source','year',tier+'_lo',tier+'_hi']].assign(weight=-coeff),v[['iso','source','year',tier+'_lo_e',tier+'_hi_e']].rename(columns={tier+'_lo_e':tier+'_lo',tier+'_hi_e':tier+'_hi'}).assign(year=v.year+3,weight=coeff)])
            t=z.groupby(['iso','source','year']).agg(weight=('weight','sum'),lo=(tier+'_lo','first'),hi=(tier+'_hi','first'))
            lo=np.minimum(t.weight*t.lo,t.weight*t.hi).sum()
            hi=np.maximum(t.weight*t.lo,t.weight*t.hi).sum()
            out.append(dict(level=k,tier=tier,sample=label,n=len(v),countries=v.iso.nunique(),lower=lo,upper=hi))
        if k==2 and tier=='L34':
            print(x[x.upper<-.01][['iso','year','dx','lower','upper']].round(2).to_string(index=False))
f=pd.DataFrame(out)
f.to_csv('prime_slope_bounds.csv',index=False)
print(f.round(2).to_string(index=False))
