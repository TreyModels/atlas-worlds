"""Replay all observed-endpoint discoveries, recomputing every support contrast."""
from pathlib import Path
import sys
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
import matrix as m
import numpy as np
import pandas as pd
import sqlite3,zlib

keys=['id','stratum','stage','direction']
db=sqlite3.connect(m.cache/'results.sqlite')
def family(mode):
    return pd.read_sql("select id,stratum,stage,direction,systems,windows,r,p,holm from scores where mode=? and p is not null",db,params=[mode]).set_index(keys)
observed=family('observed')
imputed=family('imputed')
def holm(p):
    a=p.sort_values()
    return (a*np.arange(len(a),0,-1)).cummax().clip(upper=1)
hits=observed[observed.holm<=.05]
assert len(hits)==66 and len(observed)==339414
m.codes,schools=m.school_data()
meta=m.catalogue.set_index('id',drop=False)
labels=pd.read_csv(m.here/'labels.csv.gz').drop_duplicates('code').set_index('code').label
rows=[];members=[];deletions=[]
def supported(mask):
    return mask & (mask.sum(axis=0)>=2)
for ds,g in hits.reset_index().groupby('id'):
    tables,_=m.extract(m.cache/(ds+'.csv.gz'),meta.loc[ds])
    for label,obs,bounds in tables:
        sub=g[g.stratum==label]
        if sub.empty:continue
        draws=m.bridge(obs,np.random.default_rng(zlib.crc32((ds+label).encode())),bounds)
        for item in sub.itertuples():
            key=(ds,label,item.stage,item.direction)
            a,b=schools[item.stage]
            def series(s,l):
                se,sl=m.changes(s);le,ll=m.changes(l)
                ok=supported(np.isfinite(se[:,:,0]+sl[:,:,0]+le[:,:,0]+ll[:,:,0]))
                x,y=(se,ll) if item.direction=='school_first' else (le,sl)
                return ok,x,y
            old,ox,oy=series(a,obs[:,:,None])
            new,x,y=series(b,draws)
            assert not (old & ~new).any()
            original=old.any(axis=1)[:,None]
            ss=m.starts[np.newaxis,:]
            for ci,ti in zip(*np.where(new)):
                start=int(m.starts[ti])
                missing=lambda v:','.join(str(1990+start+j) for j in (0,5,6,11) if not np.isfinite(v[ci,start+j]))
                members.append((*key,m.codes[ci],start+1990,bool(old[ci,ti]),bool(original[ci,0]),missing(a[:,:,0]),missing(obs)))
            for step,mask,xx,yy in [('observed',old,ox,oy),('same',old,x,y),('old_systems',supported(new&original),x,y),('new_systems_only_added',supported(old|(new&~original)),x,y),('full',new,x,y)]:
                c,t=np.where(mask)
                result=m.estimate(xx[c,t],yy[c,t],c,t)
                single=m.estimate(xx[c,t].mean(1,keepdims=True),yy[c,t].mean(1,keepdims=True),c,t)
                if step in ['observed','full']:
                    ref=(observed if step=='observed' else imputed).loc[key]
                    assert (ref.systems,ref.windows)==(len(set(c)),len(c))
                    np.testing.assert_allclose([result['r'],result['p']],[ref.r,ref.p],atol=1e-13,rtol=1e-6)
                rows.append(dict(zip(keys,key),step=step,systems=len(set(c)),windows=len(c),**result,single_r=single['r'],single_p=single['p']))
                if step=='observed':
                    for drop in np.unique(c):
                        reduced=mask.copy();reduced[drop]=False
                        cc,tt=np.where(supported(reduced))
                        fit=m.estimate(xx[cc,tt],yy[cc,tt],cc,tt)
                        deletions.append((*key,m.codes[drop],fit.get('r'),fit.get('p')))
d=pd.DataFrame(rows).set_index(keys)
assert len(d)==330
for step in d.step.unique():
    part=d[d.step==step]
    for typ,col in [('common_holm','p'),('single_holm','single_p')]:
        vec=observed.p.copy()
        vec.loc[part.index]=part[col]
        d.loc[d.step==step,typ]=holm(vec).reindex(part.index).to_numpy()
d['bonferroni']=np.minimum(1,len(observed)*d.p)
v=imputed.p.reindex(observed.index).fillna(1)
d.loc[d.step=='full','full_original_family_holm']=holm(v).reindex(d[d.step=='full'].index).to_numpy()
d.reset_index().to_csv(out/'steps.csv',index=False)
pd.DataFrame(members,columns=keys+['system','anchor','original_window','original_system','missing_school_years','missing_ilo_years']).to_csv(out/'windows.csv.gz',index=False)
pd.DataFrame(deletions,columns=keys+['omitted','r','p']).to_csv(out/'deletions.csv.gz',index=False)
roster=hits.join(imputed,rsuffix='_mi').reset_index()
roster['indicator']=roster.id.map(meta['indicator.label'])
roster['classification']=roster.stratum.map(lambda v:' / '.join(str(labels.get(k,k)) for k in v.split('|')))
roster.to_csv(out/'hits.csv',index=False)
g=d.groupby('step')
print(g.agg(tests=('r','size'),holm=('common_holm',lambda s:(s<=.05).sum()),bonf=('bonferroni',lambda s:(s<=.05).sum()),single=('single_holm',lambda s:(s<=.05).sum()),median_windows=('windows','median'),median_systems=('systems','median')))
