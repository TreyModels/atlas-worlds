"""Checks use a fictional population only. No CFPS records are opened."""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import pandas as pd
from contracts import extract,prepare,wave,changes,correction,decode,model,FACTORS

def example(year,no):
    rng=np.random.default_rng(year)
    n=9000
    suffix=str(year)[-2:]
    education=rng.integers(1,9,n)
    probability=.18+.07*education
    y=np.where(rng.random(n)<probability,1,no)
    t=pd.DataFrame(dict(age=rng.integers(25,55,n),gender=rng.integers(0,2,n),urban=rng.integers(0,2,n),
        qg5=y,employ=1,jobclass=rng.choice([3,4,5],n,p=[.08,.8,.12]),weight=rng.uniform(.5,3,n),
        psu=rng.integers(1,80,n),province=rng.integers(1,10,n),qg303code_isco=rng.integers(1000,9999,n),
        qg2=rng.integers(1,9,n),schooling=education))
    t=t.rename(columns={'urban':'urban'+suffix,'weight':'rswt_natcs'+suffix+'n','province':'provcd'+suffix,
                        'schooling':'cfps'+str(year)+'edu'})
    t.loc[0,'qg5']=-8
    t.loc[1,'jobclass']=1
    t.loc[2,'employ']=0
    t.loc[3,'age']=55
    t.loc[4,'qg303code_isco']=-8
    t.loc[5,'cfps'+str(year)+'edu']=9
    return t

def main():
    with TemporaryDirectory() as tmp:
        models=[]
        for year,no in [(2020,5),(2022,0)]:
            file=Path(tmp)/f'{year}.dta'
            t=example(year,no)
            t.to_stata(file,write_index=False,version=118,value_labels={'qg5':{1:'是',no:'否',-8:'不适用'}})
            z,n=extract(file,year)
            assert n==no
            base=prepare(z,n)
            assert len(base)==8995 and base.occupation.isna().sum()==1
            assert len(prepare(z,n,include_nine=True))==8996
            rates,r=wave(z,n,year)
            assert len(rates)==12 and len(r)==21
            assert all(0<=row['signed_contract_pct']<=100 for row in rates)
            models.extend(r)
            modified=z.copy()
            modified['contract']=modified.contract.replace({no:5 if no==0 else 0})
            other=prepare(modified,5 if no==0 else 0)
            assert base.signed.equals(other.signed)
            assert not model(base.iloc[:9],year,'suppressed',FACTORS)
            assert not model(base.loc[base.signed.eq(1)],year,'suppressed',FACTORS)
            mini=z.drop(columns=['isco','employer'])
            assert len(wave(mini,no,year)[1])==3
            try:prepare(z,5 if no==0 else 0)
            except ValueError:pass
            else:raise AssertionError('ambiguous coding accepted')
        models=pd.DataFrame(models)
        diff=changes(models)
        correction(models,diff)
        assert len(diff)==21 and diff.holm.between(0,1).all()
        assert models.holm.between(0,1).all()
        assert (diff.low<=diff.change_pp).all() and (diff.high>=diff.change_pp).all()
        try:decode({1:'yes',5:'No',0:'No'})
        except ValueError:pass
        else:raise AssertionError('ambiguous value labels accepted')
    print('Synthetic checks passed for both encodings, support, corrections and missing fields.')
if __name__=='__main__':main()
