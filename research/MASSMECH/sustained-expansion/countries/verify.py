"""Check the three principal fits and peer construction with a second implementation."""
import os
for var in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
import hashlib, gzip
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
def main():
    assert hashlib.sha256((HERE/'PROTOCOL.md').read_bytes()).hexdigest() == '6444dc295e5e981c5caefbb503fa13c544024d2d43f79c9e181a8abb69c81405'
    assert hashlib.sha256(gzip.decompress((HERE/'input.csv.gz').read_bytes())).hexdigest() == '4a9181cde6472ea6e77da7e146528eae1f38f11a7a338eaaef4fe15039228035'
    d = pd.read_csv(HERE/'input.csv.gz',float_precision='round_trip')
    key = ['stage','code','year']
    assert d[key].duplicated().sum()==0
    d['E']=(d['roll']/d.age*100).where((d.age>0)&(d['roll']>0))
    d['G']=np.log((d.real_total/d.population).where((d.population>0)&(d.real_total>0)))
    lag = d[key+['E','income','age']].copy()
    lag['year']+=3
    later = d[key+['E']].copy()
    later['year']-=3
    z = d.merge(lag,on=key,suffixes=('','_lag')).merge(later,on=key,suffixes=('','_next'))
    z['bin'] = z.code.apply(lambda c:int.from_bytes(hashlib.sha256(c.encode()).digest(),'big')%5)
    z['diff'] = z.E-z.E_lag
    z['target'] = z.E_next-z.E
    z['ok'] = z[['target','diff','P','H','W','G']].notna().all(axis=1)&(z.income>0)&(z.income_lag>0)
    scored = pd.read_csv(HERE/'predictions.csv')
    logs = pd.read_csv(HERE/'folds.csv')
    maxtol = 0.
    count = 0
    for (stage,fold),records in logs[logs.case.eq('levels')].groupby(['stage','fold']):
        panel = z[z.stage.eq(stage)].copy()
        pool = panel[(panel.bin!=fold)&panel['diff'].notna()]
        region = pool.groupby(['year','region'])
        sums = region[['E','diff']].sum()
        nr = region.size()
        global_sums = pool.groupby('year')[['E','diff']].sum()
        ng = pool.groupby('year').size()
        panel = panel[panel.ok].copy()
        vals = []
        for r in panel.itertuples():
            k = (r.year,r.region)
            own = int(r.bin!=fold)
            if nr.get(k,0)-own>=3:
                total,n = sums.loc[k].values, nr[k]
            else:
                total,n = global_sums.loc[r.year].values,ng[r.year]
            vals.append((total-own*np.array([r.E,r.diff]))/(n-own))
        panel[['pe','pc']] = np.array(vals)
        for row in records.itertuples():
            t = row.origin
            train = panel[(panel.year+3<=t)&(panel.bin!=fold)]
            test = panel[panel.year.eq(t)&((fold==-1)|panel.bin.eq(fold))].sort_values('code')
            assert (len(train),train.code.nunique(),len(test))==(row.n_train,row.countries_train,row.n_test)
            if fold!=-1:
                assert set(train.code).isdisjoint(test.code)
            ref = scored[(scored.stage==stage)&(scored.case=='levels')&(scored.origin==t)&(scored.fold==fold)].sort_values('code')
            if len(train)<40 or train.code.nunique()<12:
                assert ref.empty and row.status=='sparse_train'
                continue
            assert list(test.code)==list(ref.code)
            count+=len(test)
            if test.empty:
                continue
            for name,name_ref in [('target','actual'),('diff','trend'),('pe','peerE'),('pc','peerChange')]:
                np.testing.assert_allclose(test[name],ref[name_ref],rtol=1e-9,atol=1e-9)
            a = pd.concat([train,test],ignore_index=True)
            w = (1/train.groupby('code').code.transform('size')/train.code.nunique()).to_numpy()
            m = len(train)
            def std(x):
                center = np.average(x[:m],weights=w,axis=0)
                sd = np.sqrt(np.average((x[:m]-center)**2,weights=w,axis=0))
                return np.where(sd<1e-10,0.,(x-center)/np.where(sd<1e-10,1.,sd))
            base = std(np.c_[a.E,a.E**2,a['diff'],np.log(a.age),np.log(a.income),
                             np.log(a.age/a.age_lag),np.log(a.income/a.income_lag)])
            extra = std(a[['H','W','G','P','pe','pc']].to_numpy())
            h,wage,g = extra[:,:3].T
            interaction = std(np.c_[h*wage,h*g,wage*g,h*wage*g])
            for name,mat in [('B',base),('A',np.c_[base,extra]),('M',np.c_[base,extra,interaction])]:
                k = mat.shape[1]
                full = np.c_[np.ones(len(mat)),mat]
                design = np.vstack([full[:m]*np.sqrt(w)[:,None],np.c_[np.zeros(k),np.eye(k)*np.sqrt(.1)]])
                y = np.r_[train.target*np.sqrt(w),np.zeros(k)]
                beta = np.linalg.lstsq(design,y,rcond=None)[0]
                diff = np.max(np.abs(full[m:]@beta-ref[name].to_numpy()))
                maxtol = max(maxtol,diff)
                assert diff<1e-7,(stage,fold,t,name,diff)
    assert count==len(scored[scored.case.eq('levels')])
    print(count,'levels forecasts checked with year joins and augmented least squares. Max B/A/M discrepancy below 1e-7 pp:',maxtol)
    assert not (logs.last_target>logs.origin).any()
    assert logs.loc[logs.status.eq('scored'),'n_test'].sum()==len(scored)
    assert not scored.duplicated(['stage','case','split','origin','code']).any()
    print('All',len(logs),'fold logs agree with permitted training dates, total',len(scored),'prediction rows.')
if __name__=='__main__':
    main()
