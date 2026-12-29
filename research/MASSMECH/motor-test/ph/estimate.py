"""Local Philippine DHS pilot. No individual records or cluster summaries exported."""
from pathlib import Path
import hashlib,sys,warnings
import numpy as np
import pandas as pd
import pyreadstat
from scipy.stats import t
warnings.filterwarnings('ignore')
out=Path(__file__).resolve().parent
root=Path(sys.argv[1]).expanduser()
rows=[]; sources=[]
for year,benefit in [(2003,None),(2017,'sh123a'),(2022,'sh136a')]:
    path,=[p for p in (root/str(year)).glob('PHPR*/PHPR*FL.*') if p.suffix in ['.DTA','.SAS7BDAT']]
    sources.append([year,path.name,hashlib.sha256(path.read_bytes()).hexdigest()])
    strata='hv023' if year==2003 else 'hv022'
    cols=['hv005','hv021',strata,'hv103','hv105','hv121','hv122','hv270']
    if benefit: cols.append(benefit)
    if year==2022: cols.append('sh19b')
    if path.suffix=='.DTA': d,_=pyreadstat.read_dta(path,usecols=cols)
    else: d,_=pyreadstat.read_sas7bdat(path,usecols=[v.upper() for v in cols])
    d.columns=d.columns.str.lower()
    assert set(cols)==set(d.columns)
    d=d.loc[d.hv005.gt(0)].reset_index(drop=True)
    assert d[[strata,'hv021']].notna().all().all()
    assert d.groupby('hv021')[strata].nunique().max()==1
    psu=d[[strata,'hv021']].copy()
    n=psu.drop_duplicates().groupby(strata).size()
    assert n.min()>1
    critical=t.ppf(.975,n.sum()-len(n))
    w=d.hv005
    low=d.hv270.isin([1,2]); high=d.hv270.isin([4,5])
    groups={'all':d.hv103.eq(1),'Q12':low,'Q45':high}
    if benefit:
        groups.update({'Q12_4Ps':low & d[benefit].eq(1),'Q12_no4Ps':low & d[benefit].eq(0)})
    for lo,hi,lev in [(6,11,1),(12,15,2),(16,17,2),(18,20,3),(21,22,3)]:
        domain=d.hv103.eq(1)&d.hv105.between(lo,hi)
        assert d.loc[domain,'hv270'].isin(range(1,6)).all()
        if benefit: assert d.loc[domain,benefit].isin([0,1]).all()
        attended=d.hv121.isin([1,2])
        valid=d.hv121.isin([0,1,2])
        known=valid & (~attended | d.hv122.isin([0,1,2,3]))
        metrics={'any':(valid,attended),['','primary','secondary','higher'][lev]:(known,attended&d.hv122.eq(lev))}
        if lo==18: metrics['secondary']=(known,attended&d.hv122.eq(2))
        if year==2022 and lo in (16,18):
            metrics['senior_high']=(valid&(~attended | d.sh19b.between(0,899)),attended&d.sh19b.between(301,308))
        if year==2022 and lo==18:
            metrics['tertiary_grade']=(valid&(~attended | d.sh19b.between(0,899)),attended&d.sh19b.between(501,802))
        for metric,(ok,y) in metrics.items():
            values={}; scores={}
            for label,g in groups.items():
                eligible=domain & g
                m=eligible & ok
                if m.sum()<100 or psu.loc[m].drop_duplicates().shape[0]<20:continue
                denom=w[m].sum()
                missing=100*(1-denom/w[eligible].sum())
                if missing>20:continue
                p=100*w[m&y].sum()/denom
                values[label]=(p,round(m.sum(),-1),round(missing,1))
                scores[label]=m*w*(100*y-p)/denom
            if year==2022 and lo==18:
                # Fixed equal mass per single year of age and quintile.
                for b in [0,1]:
                    label='std_no4Ps' if b==0 else 'std_4Ps'
                    terms=[]; influence=[]
                    for age in range(18,21):
                        for q in [1,2]:
                            m=domain & ok & d.hv105.eq(age) & d.hv270.eq(q) & d[benefit].eq(b)
                            assert m.sum()>=100 and psu.loc[m].drop_duplicates().shape[0]>=20
                            denom=w[m].sum()
                            p=100*w[m&y].sum()/denom
                            terms.append(p)
                            influence.append(m*w*(100*y-p)/denom)
                    values[label]=(np.mean(terms),None,None)
                    scores[label]=sum(influence)/len(terms)
            for label,a,b in [('std_4Ps_minus_no4Ps','std_4Ps','std_no4Ps'),('Q45_minus_Q12','Q45','Q12'),('4Ps_minus_no4Ps_Q12','Q12_4Ps','Q12_no4Ps')]:
                if a in values and b in values:
                    values[label]=(values[a][0]-values[b][0],None,None)
                    scores[label]=scores[a]-scores[b]
            if not scores:continue
            z=pd.concat([psu,pd.DataFrame(scores)],axis=1).groupby([strata,'hv021']).sum()
            variance=z.groupby(level=0).var(ddof=1).mul(n,axis=0).sum()
            for label,(p,count,missing) in values.items():
                se=np.sqrt(variance[label])
                assert np.isfinite(se) and se>0
                rows.append([year,f'{lo}-{hi}',metric,label,count,missing,p,se,p-critical*se,p+critical*se])
pd.DataFrame(rows,columns='year age measure group n_nearest10 missing_pct estimate se lower95 upper95'.split()).to_csv(out/'aggregate.csv',index=False,float_format='%.3f')
pd.DataFrame(sources,columns=['year','recode','sha256']).to_csv(out/'inputs.csv',index=False)
