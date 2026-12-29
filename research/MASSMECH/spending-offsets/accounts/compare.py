"""All comparisons use the same education stage, country, dates and accounting framework."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
D=Path(__file__).resolve().parent
for name in ['protocol.sha256','oecd_protocol.sha256','extracts.sha256']:
    for line in (D/name).read_text().splitlines():
        h,fn=line.split()
        assert hashlib.sha256((D/fn).read_bytes()).hexdigest()==h,fn
def save(d,name):
    pd.DataFrame(d).to_csv(D/(name+'.csv'),index=False,float_format='%.13g')
dates=pd.read_csv(D/'dates.csv')
levels=['primary','secondary','tertiary']
flags=['g','h','z']
def load(kind):
    t=pd.read_csv(D/('uis_input.csv' if kind=='uis' else 'oecd_input.csv'),keep_default_na=False)
    if kind=='uis':
        t['z']=np.nan
        t['flag_z']='not_collected'
        t['population']=np.nan
    for c in flags+['population']:
        t[c]=pd.to_numeric(t[c],errors='coerce')
    if kind=='oecd':
        for c in ['private','intl','other']:
            t[c]=pd.to_numeric(t[c],errors='coerce')
        m=t[['code','year','stage']].copy()
        for name,total,parts,tolerance in [('all','z',['g','private','intl'],2),('private','private',['h','other'],1.5)]:
            ks=parts+[total]
            ok=t[['flag_'+c for c in ks]].eq('A').all(axis=1)&t[ks].notna().all(axis=1)
            m[name+'_residual_million']=(t[total]-t[parts].sum(axis=1)).where(ok)
            m[name+'_outside']=m[name+'_residual_million'].abs().gt(tolerance).where(ok)
        save(m,'source_audit')
    return {(r.code,r.year,r.stage):r for r in t.itertuples()}
def amount(row,f,kind):
    if row is None:
        return np.nan,'absent',np.nan
    flag=getattr(row,'flag_'+f)
    x=getattr(row,f)
    if kind!='uis':
        if flag!='A':
            return np.nan,flag or 'absent',np.nan
        x=x*1e6
    if not x>0:
        return np.nan,flag or 'absent_or_nonpositive',np.nan
    scale=1 if kind!='oecd' else row.population
    if not scale>0:
        return np.nan,'population_missing',np.nan
    return x/scale,flag,scale
def compute(c,s,i,j,db,kind,period,**tags):
    d=dict(code=c,stage=s,start=i,end=j,period=period,**tags)
    mismatch=False
    clean=True
    scales={}
    for key in flags:
        for a,y in enumerate([i,j]):
            row=db.get((c,y,s))
            v,flag,scale=amount(row,key,kind)
            d[key+str(a)]=v
            d['flag_'+key+str(a)]=flag
            if key!='z':
                clean=clean and (flag in ('','A'))
            if np.isfinite(scale):
                scales[a]=scale
        d['break_'+key]=any(getattr(db.get((c,y,s)),'flag_'+key,'')=='B' for y in range(i+1,j+1))
        if d['break_'+key]:
            d[key+'1']=np.nan
    d['unflagged']=clean
    pair=all(np.isfinite(d[f+str(k)]) for f in ['g','h'] for k in [0,1])
    total=all(np.isfinite(d['z'+str(k)]) for k in [0,1])
    d['pair']=pair
    d['total_recorded']=total
    d['status']='missing'
    def diff(f):
        a,b=d[f+'0'],d[f+'1']
        return 0. if abs(b-a)<=1e-10*a else b-a
    if total:
        d['total_only_growth']=100*diff('z')/d['z0']
    if pair:
        for a in [0,1]:
            if np.isfinite(d['z'+str(a)]):
                mismatch|=(d['g'+str(a)]+d['h'+str(a)]-d['z'+str(a)])*scales[a]>1.5e6
        dg,dh=diff('g'),diff('h')
        size=d['g0']+d['h0']
        ds=0. if abs(dg+dh)<=size*1e-10 else dg+dh
        d.update(dg=dg,dh=dh,dsub=ds,subgrowth=100*ds/size,ggrowth=100*dg/d['g0'],hgrowth=100*dh/d['h0'],
                 status='noncut' if dg>=0 else 'none' if dh<=0 else 'full' if ds>=0 else 'partial',
                 offset=dh/(-dg) if dg<0 else np.nan)
        if kind!='uis':
            half=5e5*(1/scales[0]+1/scales[1])
            d.update(g_round_sensitive=abs(dg)<=half,h_round_sensitive=abs(dh)<=half,
                     sum_round_sensitive=abs(ds)<=2*half)
        if total and not mismatch:
            d.update(dtotal=diff('z'),totalgrowth=d['total_only_growth'])
            d['total_round_sensitive']=abs(d['dtotal'])<=half
    d['inconsistent']=mismatch
    return d
def analyse(kind):
    db=load(kind)
    events=[]
    for r in dates.itertuples():
        for p,a,b in [('after',3,6),('end',0,6),('during',0,3)]:
            events.append(compute(r.code,r.stage,r.t+a,r.t+b,db,kind,p,id=r.id,t=r.t,prior_pair=r.prior_pair,still_low=r.still_low))
    e=pd.DataFrame(events)
    save(e,kind+'_events')
    allrows=[]
    for (c,t),v in dates.groupby(['code','t']):
        for s in levels:
            allrows.append(compute(c,s,t+3,t+6,db,kind,'after',trigger=' '.join(sorted(v.stage)),prior_pair=bool(v.prior_pair.any())))
    same=pd.DataFrame(allrows)
    same['balanced']=same.groupby(['code','start']).pair.transform('sum')==3
    save(same,kind+'_same_dates')
    a=pd.DataFrame([compute(c,s,y,y+3,db,kind,'broad') for c,y,s in sorted(db)
                    if (c,y+3,s) in db])
    a['balanced']=a.groupby(['code','start']).pair.transform('sum')==3
    a['total_balanced']=a.groupby(['code','start']).total_recorded.transform('sum')==3
    a['separate']=False
    for _,g in a[a.pair].groupby(['code','stage']):
        prev=-1
        for r in g.sort_values('start').itertuples():
            if r.start>prev:
                a.loc[r.Index,'separate']=True
                prev=r.end
    save(a,kind+'_panel')
    return e,same,a
if __name__=='__main__':
    for kind in ['oecd','national','uis']:
        e,s,a=analyse(kind)
        print(kind,'measured post cases')
        print(e[(e.period=='after')&e.pair].reindex(columns=['code','stage','start','end','prior_pair','dg','dh','status','subgrowth','totalgrowth']).round(3).to_string(index=False))
        print(a[a.pair].groupby(['stage','status']).size().unstack())
