"""National aggregates only. Run with a separately authorized PH 2022 NDHS folder.
No person, household, PSU or stratum records are saved or displayed.
"""
from pathlib import Path
import sys, hashlib
import numpy as np, pandas as pd, pyreadstat
from scipy.stats import t
out=Path(__file__).resolve().parent
root=Path(sys.argv[1]).expanduser()
assert hashlib.sha256((out/'protocol.md').read_bytes()).hexdigest()==(out/'protocol.sha256').read_text().split()[0]
def read(pattern,cols):
    p,=root.glob(pattern)
    return pyreadstat.read_dta(p,usecols=cols.split())[0]
pr=read('PHPR*/PHPR82FL.DTA','hv001 hv002 hvidx hv005 hv021 hv022 hv103 hv104 hv105 hv121 sh17b sh20a sh20b sh20ca sh20cb')
ir=read('PHIR*/PHIR82FL.DTA','v001 v002 v003 v005 v021 v022 v012 v719 v731 v732 v741 s115b')
d=ir.merge(pr,left_on=['v001','v002','v003'],right_on=['hv001','hv002','hvidx'],how='left',validate='one_to_one',indicator=True)
assert d._merge.eq('both').all() and d.hv104.eq(2).all()
rows=[]
def run(f,women,mode="main"):
    if mode=="self": f=f.assign(sh17b=f.s115b)
    g12=[302,304,306,308] if mode!="credential" else [205]
    prefix='v' if women else 'hv'
    f=f[f[prefix+'005']>0].reset_index(drop=True)
    psu=f[[prefix+'022',prefix+'021']].copy()
    assert not psu.isna().any().any()
    n=psu.drop_duplicates().groupby(prefix+'022').size()
    assert n.min()>=2
    dfree=int(n.sum()-len(n))
    w=f[prefix+'005']
    age=f.v012 if women else f.hv105
    member=age.between(20,24)&(True if women else f.hv103.eq(1))
    gs=f.sh20ca.eq(1)|f.sh20cb.eq(1)
    okgs=f.sh20b.eq(0)|(f.sh20b.eq(1)&(gs|(f.sh20ca.eq(0)&f.sh20cb.eq(0))))
    gs=f.sh20b.eq(1)&gs
    if women:
        job=f.v731.isin([2,3])
        known=f.v731.isin([0,1,2,3])
        cash=job&f.v719.eq(2)&f.v732.eq(1)&f.v741.isin([1,2])
        valid=known&(~job|(f.v719.isin([1,2,3])&f.v732.isin([1,2,3])&f.v741.isin([0,1,2,3])))
        outcomes=[('working',job,known),('regular_cash',cash,valid),('regular_cash_and_cover',cash&gs,valid&(~cash|okgs))]
    else:
        outcomes=[('SSS_or_GSIS',gs,okgs),('PhilHealth_paying',f.sh20a.eq(1),f.sh20a.between(1,5))]
    for outcome,y,valid in outcomes:
        for label,base in [('G10',[204]),('old_HS',[205])]:
            if mode=="credential" and label!="G10":continue
            for sample,dom in [('all',member),('no_attendance',member&f.hv121.eq(0))]:
                row=dict(outcome=outcome,reference=label,sample=sample,status='support')
                rows.append(row)
                ages=[]
                for a in range(20,25):
                    if all((dom&valid&age.eq(a)&f.hv104.eq(sex)&f.sh17b.isin(group)).sum()>=20
                           for sex in ([2] if women else [1,2]) for group in (base,g12)):
                        ages.append(a)
                if len(ages)<3:continue
                est=[]; infl=[]; sizes=[]; miss=[]; parts=[]
                for group in (base,g12):
                    target=dom&age.isin(ages)&f.sh17b.isin(group)
                    m=target&valid
                    if m.sum()<100 or len(psu.loc[m].drop_duplicates())<20 or min((m&y).sum(),(m&~y).sum())<10:break
                    sizes.append(int(round(m.sum(),-1)))
                    miss.append(100-100*w[m].sum()/w[target].sum())
                    probs=[];scores=[]
                    for a in ages:
                        for sex in ([2] if women else [1,2]):
                            cell=m&age.eq(a)&f.hv104.eq(sex)
                            weight=w[cell].sum()
                            p=100*w[cell&y].sum()/weight
                            parts.extend([w*cell*y,w*cell]);probs.append(p);scores.append(w*cell*(100*y.astype(float)-p)/weight)
                    est.append(np.mean(probs));infl.append(sum(scores)/len(scores))
                if len(est)!=2:continue
                z=(infl[1]-infl[0]).groupby([psu.iloc[:,0],psu.iloc[:,1]]).sum()
                variance=(z.groupby(level=0).var(ddof=1)*n).sum()
                se=np.sqrt(variance);diff=est[1]-est[0]
                err=se*t.ppf(.975,dfree)
                assert np.isfinite(se) and se>0 and np.isclose(z.sum(),0)
                totals=pd.concat([psu,pd.concat(parts,axis=1,ignore_index=True)],axis=1).groupby(list(psu.columns),sort=True).sum().to_numpy()
                full=totals.sum(axis=0)
                def pair(arr):
                    x=arr.reshape(-1,2,len(parts)//4,2)
                    assert (x[:,:,:,1]>0).all()
                    rates=100*(x[:,:,:,0]/x[:,:,:,1]).mean(axis=2)
                    return rates[:,1]-rates[:,0]
                assert np.isclose(pair(full)[0],diff)
                offset=0; jsq=0.
                for count in n.to_numpy():
                    chunk=totals[offset:offset+count]
                    offset+=count
                    deleted=full+(chunk.sum(axis=0)-count*chunk)/(count-1)
                    jsq+=(count-1)/count*((pair(deleted)-diff)**2).sum()
                assert offset==len(totals)
                jse=np.sqrt(jsq)
                row.update(jack_se=jse,jack_p=2*t.sf(abs(diff/jse),dfree))
                row.update(status='observed',ages=' '.join(map(str,ages)),n_ref_rounded=sizes[0],n_g12_rounded=sizes[1],
                           missing_ref_pct=miss[0],missing_g12_pct=miss[1],ref_pct=est[0],g12_pct=est[1],
                           diff_pp=diff,se=se,lo=diff-err,hi=diff+err,p=2*t.sf(abs(diff/se),dfree))
run(d,True);run(pr,False)
x=pd.DataFrame(rows)
assert len(x)==20
if 'p' in x:
    ranks=x.p.fillna(1).sort_values()
    x.loc[ranks.index,'holm20']=np.minimum(1,np.maximum.accumulate(ranks.values*np.arange(20,0,-1)))
    ranks=x.jack_p.fillna(1).sort_values()
    x.loc[ranks.index,'jack_holm20']=np.minimum(1,np.maximum.accumulate(ranks.values*np.arange(20,0,-1)))
x.to_csv(out/'ndhs.csv',float_format='%.7g',index=False)

# After the planned run, audit self-reports, and directly compare the two ten-year codes.
rows=[]
run(d,True,"self")
pd.DataFrame(rows).to_csv(out/'ndhs_self.csv',index=False,float_format='%.7g')
rows=[]
run(pr,False,"credential");run(d,True,"credential")
pd.DataFrame(rows).rename(columns={"g12_pct":"old_pct","n_g12_rounded":"n_old_rounded","missing_g12_pct":"missing_old_pct"}).to_csv(out/'ten_year.csv',index=False,float_format='%.7g')
# Overall agreement among interviewed women aged 20-24 cross-classified with the household survey.
classes={'G10':[204],'old_HS':[205],'G12':[302,304,306,308]}
aud=[]
for a,b in [('sh17b','s115b'),('s115b','sh17b')]:
    for name,ids in classes.items():
        m=d.v012.between(20,24)&d[a].isin(ids)&d[b].notna()&d[b].lt(998)
        if m.sum()<100 or d.loc[m,'v021'].nunique()<20:continue
        w=d.v005[m]
        agree=100*w[d.loc[m,b].isin(ids)].sum()/w.sum()
        aud.append([a,b,name,round(m.sum(),-1),agree])
pd.DataFrame(aud,columns=['base','check','group','n_nearest10','agrees_pct']).to_csv(out/'classification.csv',index=False,float_format='%.3f')
