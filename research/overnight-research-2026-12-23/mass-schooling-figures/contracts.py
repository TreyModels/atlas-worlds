"""CFPS 2022 signed-contract comparisons. Read restricted records locally, write only aggregates."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t

OUT=Path(__file__).resolve().parent
GROUPS=['primary_or_less','junior_secondary','upper_secondary','tertiary']


def contrasts(d, spec, factors):
    categories=pd.Categorical(d.education,categories=GROUPS)
    education=pd.get_dummies(categories,drop_first=True,dtype=float)
    fixed=pd.get_dummies(d[factors].astype(str),drop_first=True,dtype=float)
    z=np.column_stack([np.ones(len(d)),education,fixed])
    weights=d.rswt_natcs22n.to_numpy()
    w=weights/weights.mean()
    zw=z*np.sqrt(w[:,None])
    coef,_,rank,_=np.linalg.lstsq(zw,d.qg5*np.sqrt(w),rcond=None)
    bread=np.linalg.pinv(zw.T@zw,hermitian=True)
    scores=pd.DataFrame(z*(w*(d.qg5.to_numpy()-z@coef))[:,None]).groupby(d.psu.to_numpy()).sum().to_numpy()
    clusters=len(scores)
    adjust=clusters/(clusters-1)*(len(d)-1)/(len(d)-rank)
    vcov=bread@(scores.T@scores)@bread*adjust
    rows=[]
    for j in range(1,4):
        v=np.zeros(z.shape[1]);v[j]=1
        if j>1:
            v[j-1]=-1
        diff=100*(v@coef)
        margin=100*t.ppf(.975,clusters-1)*np.sqrt(v@vcov@v)
        rows.append(dict(spec=spec,comparison=GROUPS[j]+'_minus_'+GROUPS[j-1],n_rounded=round(len(d),-1),psus=clusters,
                         diff_pp=diff,low=diff-margin,high=diff+margin))
    return rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stata_file',type=Path)
    args=ap.parse_args()
    fields=['age','gender','cfps2022edu','urban22','qg5','employ','jobclass','rswt_natcs22n','provcd22','psu','qg303code_isco']
    d=pd.read_stata(args.stata_file,columns=fields,convert_categoricals=False)
    d=d[d.age.between(25,54)&d.gender.isin([0,1])&d.cfps2022edu.between(1,8)&d.urban22.isin([0,1])
        &d.employ.eq(1)&d.jobclass.isin([3,4,5])&d.qg5.isin([0,1])&d.rswt_natcs22n.gt(0)&d.psu.gt(0)&d.provcd22.gt(0)].copy()
    d['education']=pd.cut(d.cfps2022edu,[0,2,3,4,8],labels=GROUPS)
    d['age_band']=d.age.astype(int)//5
    shares=[]
    for (res,edu),g in d.groupby(['urban22','education'],observed=True):
        if len(g)<30:
            continue
        shares.append(dict(residence='urban' if res==1 else 'rural',education=edu,n_rounded=round(len(g),-1),
                           signed_contract_pct=100*np.average(g.qg5,weights=g.rswt_natcs22n)))
    pd.DataFrame(shares).to_csv(OUT/'contracts_china_2022.csv',index=False,float_format='%.2f')
    d=d[d.qg303code_isco.between(1000,9999)].copy()
    d['occupation']=d.qg303code_isco.astype(int)//100
    factors=['age_band','gender','urban22','provcd22']
    rows=contrasts(d,'demographic_and_province',factors)
    rows+=contrasts(d,'plus_two_digit_occupation',factors+['occupation'])
    pd.DataFrame(rows).to_csv(OUT/'contract_gaps_china_2022.csv',index=False,float_format='%.2f')


if __name__=='__main__':
    main()
