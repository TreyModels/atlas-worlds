"""Count secondary enrolment in and around Brazilian second-school events."""
from pathlib import Path
import hashlib
import zipfile
import sys
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import t

here = Path(__file__).resolve().parent
src = Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'overnight-research-local/district-cohorts-dec26/brazil.zip'
geo = here/'municipios.csv'
assert hashlib.sha256(geo.read_bytes()).hexdigest() == '22bd03d004361329f69ddfa3f6c99cd53012aa53972a172e10b141288ad0b1fe'
assert hashlib.sha256(src.read_bytes()).hexdigest() == '21d583ebe9c1e2265abff2a2beab3622db379c033d9d0f29b0b9b5a7d7cede68'
with zipfile.ZipFile(src) as z:
    fname = next(f for f in z.namelist() if f.endswith('koppensteiner_matheson_data.dta'))
    with z.open(fname) as f:
        d = pd.read_stata(f,convert_categoricals=False,columns=["codmunic6","statenum","ano","enrolmentyr1","enrolment_total","enrollment8","rooms_used","staff","private","active","fill_in","male_14","fem_14","male_15","fem_15","male_16","fem_16","male_17","fem_17"])
d = d.rename(columns={'codmunic6':'unit','statenum':'state','ano':'year','enrolmentyr1':'entry','enrollment8':'grade8','rooms_used':'rooms','enrolment_total':'total'}).sort_values(['unit','year'])
assert d.groupby('unit').size().eq(15).all() and d.groupby('unit').year.diff().dropna().eq(1).all()
m = pd.read_csv(geo)
m['unit'] = m.codigo_ibge//10
places = d[['unit','state']].drop_duplicates().merge(m,on='unit',validate='1:1')
assert len(places)==4884 and places.state.eq(places.codigo_uf).all()
lat, lon = np.radians(places[['latitude','longitude']].to_numpy().T)
tree = cKDTree(np.column_stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]))
state = places.state.to_numpy(dtype=int)
d['later'] = d.total-d.entry
d['age_entry'] = d.male_15+d.fem_15
d['age_later'] = d.male_16+d.fem_16+d.male_17+d.fem_17
d['age_total'] = d.age_entry+d.age_later
d['valid'] = d.fill_in.eq(0)&d[['active','private','entry','later']].ge(0).all(axis=1)&d[['age_entry','age_later']].gt(0).all(axis=1)
d['central'] = d.valid&d.private.eq(0)&(d.male_14+d.fem_14).gt(0)&d[['grade8','staff','rooms']].ge(0).all(axis=1)
years = np.sort(d.year.unique())
v = {k:d[k].to_numpy().reshape(-1,len(years)).astype(float) for k in ['valid','central','active','private','entry','later','total','age_entry','age_later','age_total']}
records = []
for year in range(2001,2008):
    ix = np.flatnonzero(years==year).item()
    w = {k:a[:,ix-3:ix+4] for k,a in v.items()}
    active = w['active']
    eligible = w['central'].all(axis=1)&(active[:,:3]==1).all(axis=1)&(active[:,3:]==active[:,3,None]).all(axis=1)&np.isin(active[:,3],[1,2])
    ring_ok = w['valid'].all(axis=1)
    for radius in [25,50]:
        nearby = tree.query_ball_tree(tree,2*np.sin(radius/(2*6371.0088)))
        for i in np.flatnonzero(eligible):
            pool = np.array(nearby[i])
            pool = pool[pool!=i]
            for scope in ['state','all']:
                available = pool[state[pool]==state[i]] if scope=='state' else pool
                j = available[ring_ok[available]]
                if not len(j) or not (active[j,2]>0).any():
                    continue
                quiet = all((w[k][j]==w[k][j,2,None]).all() for k in ['active','private'])
                row = dict(unit=i,state=state[i],cell=state[i]*10000+year,treated=int(active[i,3]==2),
                           radius=radius,scope=scope,quiet=quiet,full=len(j)==len(available),neighbors=len(j),
                           missing=len(available)-len(j),density=active[j,2].sum())
                for k in ['entry','later','total']:
                    c, n = w[k][i], w[k][j].sum(axis=0)
                    p, q = w['age_'+k][i], w['age_'+k][j].sum(axis=0)
                    row[k+'_size'] = np.log(p[2])
                    row[k+'_baseline'] = 100*c[2]/p[2]
                    row[k+'_area'] = np.log(q[2]+p[2])
                    series = {'center':100*c/p[2],'other':100*n/p[2],'sum':100*(c+n)/p[2],
                              'rate':100*(c+n)/(p+q),'local':100*c/p}
                    for kind,s in series.items():
                        prefix = k+'_'+kind+'_'
                        row[prefix+'prior'] = s[2]-s[0]
                        row[prefix+'net'] = s[4]-2*s[2]+s[0]
                        for h in [0,1,3]:
                            row[prefix+str(h)] = s[3+h]-s[2]
                records.append(row)
df = pd.DataFrame(records)
print(df.groupby(['radius','scope','treated']).size())
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

out = []
for (radius,scope),block in df.groupby(['radius','scope']):
    for sample in (['main','quiet','full','adjusted'] if scope=='state' else ['main']):
        a = block[block[sample]].copy() if sample in ['quiet','full'] else block.copy()
        a = a[a.groupby('cell').treated.transform('nunique')==2].copy()
        if a.state.nunique()<8:
            continue
        counts = a.groupby('cell').treated.transform('sum')
        wt = np.where(a.treated==1,1,counts/(a.groupby('cell').treated.transform('size')-counts))
        def within(values):
            weighted = values.mul(wt,axis=0)
            mean = weighted.groupby(a.cell).transform('sum').div(pd.Series(wt,index=a.index).groupby(a.cell).transform('sum'),axis=0)
            return values-mean
        for k in ['entry','later','total']:
            cov = ['treated']
            if sample=='adjusted':
                cov += [k+'_size',k+'_baseline',k+'_area','neighbors','density']
            x = within(a[cov])
            outcomes = [k+'_'+kind+'_'+h for kind in ['center','other','sum','rate','local'] for h in ['prior','0','1','3','net']]
            y = within(a[outcomes])
            for key in outcomes:
                _,kind,h = key.split('_')
                model = sm.WLS(y[key],x,weights=wt).fit(cov_type='cluster',cov_kwds={'groups':a.state},use_t=True)
                lo,hi = model.conf_int().loc['treated']
                item = dict(radius=radius,scope=scope,sample=sample,level=k,series=kind,time=h,
                            treated=int(a.treated.sum()),controls=int((1-a.treated).sum()),cells=a.cell.nunique(),
                            states=a.state.nunique(),coefficient=model.params.treated,low=lo,high=hi,p=model.pvalues.treated)
                if sample=='main' and scope=='state':
                    leave = []
                    for s in a.state.unique():
                        take = a.state!=s
                        fit = sm.WLS(y[key][take],x[take],weights=wt[take]).fit()
                        leave.append(fit.params.treated)
                    item.update(leave_min=min(leave),leave_max=max(leave))
                out.append(item)
results = pd.DataFrame(out)
results['holm'] = multipletests(results.p,method='holm')[1]
results.to_csv(here/'results.csv',index=False)
print(results.query("level=='entry' and sample=='main' and scope=='state' and time in ['prior','1','net']").round(2).to_string(index=False))
