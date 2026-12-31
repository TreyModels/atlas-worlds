"""What does an unchanged education gradient predict for the share in high-skilled work?"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from scipy.stats import t
from statsmodels.stats.multitest import multipletests

out=Path(__file__).resolve().parent
d=pd.read_csv(out/'counts.csv.gz',dtype={'school':str})
p=pd.read_csv(out/'reference.csv.gz')
keys=['iso','source','year']
def matrix(kind):
    v=d[d.type.eq(kind)].set_index(keys+['school']).sort_index()
    return v.unstack('school')
def source_tables(kind):
    m=matrix(kind)
    if kind=='formal':
        a=matrix('EMP_TEMP')
        b=matrix('EMP_NIFL')
        m=a[['L34','TOTAL']]-b[['L34','TOTAL']]
        m=pd.concat([m,pd.concat({'notes':a['notes'].fillna('')+'|'+b['notes'].fillna('')},axis=1)],axis=1)
    return m
def odds(mix,rates,slots):
    logit_rates=logit(rates)
    lo=np.full(len(slots),-60.)
    hi=-lo
    for _ in range(60):
        delta=(lo+hi)/2
        predicted=expit(logit_rates+delta[:,None])
        smaller=(predicted*mix).sum(axis=1)<slots
        lo=np.where(smaller,delta,lo)
        hi=np.where(smaller,hi,delta)
    assert np.max(np.abs((predicted*mix).sum(axis=1)-slots))<1e-8
    return predicted
def cohort(kind,level,split):
    m=source_tables(kind)
    f=p[p.level.eq(level)].set_index(keys).copy()
    fields=['spread','pop','popnote','oldnotes','nationalnotes','prime_spread','prime_ok','L34_lo','L34_hi']
    z=f[fields].copy()
    labels=['2','3'] if split=='pair' else [str(level)]
    if split=='broad':
        labels=['1','2','3','4','5','6','7','8']
    source_columns=['TOTAL']+labels
    z['notes']=m['notes'][source_columns].fillna('').agg('/'.join,axis=1).reindex(z.index)
    for metric,prefix in [('TOTAL','E'),('L34','H')]:
        x=m[metric].reindex(z.index)
        z[prefix]=x['TOTAL']
        z[prefix+'0']=x[str(level)]
        if split=='pair':
            z[prefix+'1']=x['3' if level==2 else '2']
            z[prefix+'2']=z[prefix]-z[prefix+'0']-z[prefix+'1']
        elif split=='broad':
            z[prefix+'1']=x[[str(j) for j in range(level+1,9)]].sum(axis=1,min_count=8-level)
            z[prefix+'2']=z[prefix]-z[prefix+'0']-z[prefix+'1']
        else:
            z[prefix+'1']=z[prefix]-z[prefix+'0']
    if kind=='EMP_TEMP':
        assert np.allclose(z.E,f.nationalTOTAL,equal_nan=True)
        assert np.allclose(z.E0,f.oldTOTAL,equal_nan=True)
        assert np.allclose(z.H0,f.oldL34,equal_nan=True)
    z['unknown']=m['TOTAL']['9'].reindex(z.index)/z.E if '9' in m['TOTAL'] else np.nan
    z['unspecified']=m['X']['TOTAL'].reindex(z.index)/z.E if 'X' in m else np.nan
    for n in range(2 if split=='rest' else 3):
        z=z[(z['H'+str(n)]>0)&(z['E'+str(n)]>z['H'+str(n)])]
    z=z[(z.E>0)&(z.H>0)&(z.H<z.E)].copy()
    return z.reset_index()
def decompose(z,h,split):
    a=z.merge(z.assign(year=z.year-h),on=keys,suffixes=('','_e'))
    for k in ['popnote','oldnotes','nationalnotes','notes']:
        a=a[a[k].eq(a[k+'_e'])]
    a=a.copy()
    if a.empty:
        return a
    groups=range(2 if split=='rest' else 3)
    def table(key,end=''):
        return a[[key+str(i)+end for i in groups]].to_numpy()
    E0,E1=table('E'),table('E','_e')
    H0,H1=table('H'),table('H','_e')
    q0,q1=a.H.to_numpy()/a.E.to_numpy(),a.H_e.to_numpy()/a.E_e.to_numpy()
    p0,p1=H0/E0,H1/E1
    m0,m1=E0/a.E.to_numpy()[:,None],E1/a.E_e.to_numpy()[:,None]
    assert np.allclose((p0*m0).sum(axis=1),q0) and np.allclose((p1*m1).sum(axis=1),q1)
    mix=odds(m1,p0,q0)[:,0]
    slots=odds(m0,p0,q1)[:,0]
    both=odds(m1,p0,q1)[:,0]
    a['actual']=100*(p1[:,0]-p0[:,0])
    a['mix']=50*(mix-p0[:,0]+both-slots)
    a['slots']=50*(slots-p0[:,0]+both-mix)
    a['fixed']=100*(both-p0[:,0])
    a['residual']=100*(p1[:,0]-both)
    a['difference']=100*((logit(p1[:,0])-logit(p1[:,1]))-(logit(p0[:,0])-logit(p0[:,1])))
    a['initial']=100*p0[:,0]
    a['prob_end']=100*p1[:,0]
    a['dx']=a.spread_e-a.spread
    a['share']=100*(m1[:,0]-m0[:,0])
    a['high_jobs']=100*(q1-q0)
    a['headcount']=100*np.log(a.H0_e/a.H0)
    a['all_jobs']=100*np.log(a.H_e/a.H)
    a['employment']=100*np.log(a.E0_e/a.E0)
    a['pop_change']=100*np.log(a.pop_e/a['pop'])
    a['risk_population']=100*(a.H0_e/a.pop_e-a.H0/a['pop'])
    a['strict']=a[['unknown','unknown_e','unspecified','unspecified_e']].lt(.05).all(axis=1)
    assert np.allclose(a.actual,a.mix+a.slots+a.residual)
    assert np.allclose(a.fixed,a.mix+a.slots)
    return a
frames=[]
for level in [2,3]:
    for kind in ['EMP_TEMP','EES_TEES','EMP_NIFL','formal']:
        for split in ['pair','rest','broad']:
            if split=='broad' and kind!='EMP_TEMP':
                continue
            panel=cohort(kind,level,split)
            for horizon in [3,5]:
                s=decompose(panel,horizon,split)
                if not s.empty:
                    frames.append(s.assign(level=level,type=kind,split=split,horizon=horizon))
histories=pd.concat(frames,ignore_index=True)
histories.to_csv(out/'histories.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(histories.groupby(['type','split','level','horizon']).agg(n=('iso','size'),systems=('iso','nunique')).to_string())
