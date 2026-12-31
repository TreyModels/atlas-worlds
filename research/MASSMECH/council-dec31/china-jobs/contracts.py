"""Local CFPS signed-contract comparisons. Run only in the authorized research environment."""
import argparse
from pathlib import Path
import re
import numpy as np
import pandas as pd
from scipy.stats import t as student_t

GROUPS=['primary_or_less','junior_secondary','upper_secondary','tertiary']
ADJACENT=[f'{a}_minus_{b}' for a,b in zip(GROUPS[1:],GROUPS[:-1])]
FACTORS=['age_band','gender','residence','province']
OCCUPATION='qg303code_isco'
MINIMUM=30

def label_map(reader,name):
    fields=reader.variable_labels()
    labels=reader.value_labels()
    names=getattr(reader,'_varlist',None)
    codes=getattr(reader,'_lbllist',None)
    if names is not None and codes is not None:
        key=dict(zip(names,codes)).get(name)
        if key in labels:return labels[key]
    if name in labels:return labels[name]
    if name not in fields:raise ValueError('required variable missing')
    return {}

def decode(labels):
    """Only documented binary pairs, without using response frequencies to choose a code."""
    normalized={int(k):re.sub(r'^[0-9]+[.、:： ]*','',str(v).strip().lower()) for k,v in labels.items()}
    yes={k for k,v in normalized.items() if v in {'yes','是','有','签订','已签订','signed','是的'}}
    no={k for k,v in normalized.items() if v in {'no','否','没有','未签订','not signed','没有签订'}}
    if yes!={1} or len(no)!=1 or not no.issubset({0,5}):
        raise ValueError('QG5 value labels require review')
    return no.pop()

def extract(file,year):
    suffix=str(year)[-2:]
    keys={'age':'age','gender':'gender',f'cfps{year}edu':'schooling',f'urban{suffix}':'residence',
          'qg5':'contract','employ':'employed','jobclass':'jobclass',f'rswt_natcs{suffix}n':'weight',
          f'provcd{suffix}':'province','psu':'psu',OCCUPATION:'isco','qg2':'employer'}
    with pd.read_stata(file,iterator=True,convert_categoricals=False) as reader:
        names=set(reader.variable_labels())
        optional={OCCUPATION,'qg2'}
        if set(keys)-optional-names:raise ValueError('incomplete core schema')
        no=decode(label_map(reader,'qg5'))
        columns=[k for k in keys if k in names]
        data=reader.read(columns=columns,convert_categoricals=False)
    return data.rename(columns=keys),no

def prepare(d,no,include_nine=False):
    if no not in (0,5):raise ValueError('unsupported contract code')
    d=d.copy()
    elig=(d.age.between(25,54)&d.gender.isin([0,1])&d.employed.eq(1)&d.jobclass.isin([3,4,5])&
          d.residence.isin([0,1])&d.weight.gt(0)&np.isfinite(d.weight)&d.psu.gt(0)&d.province.gt(0))
    eligible=d.loc[elig].copy()
    other=eligible.contract.isin([0,1,5])&~eligible.contract.isin([1,no])
    if other.any():raise ValueError('contradiction between contract labels and values')
    if include_nine:eligible.loc[eligible.schooling.eq(9),'schooling']=1
    valid=eligible.schooling.between(1,8)&eligible.contract.isin([1,no])
    a=eligible.loc[valid].copy()
    a['signed']=a.contract.eq(1).astype(float)
    a['education']=pd.cut(a.schooling,[0,2,3,4,8],labels=GROUPS)
    a['age_band']=a.age.astype(int)//5
    if 'isco' in a:
        isco=a.isco.where(a.isco.between(1000,9999))
        a['occupation']=np.floor(isco/100)
    if 'employer' in a:
        a['employer_type']=a.employer.where(a.employer.isin(range(1,9)))
    return a

def enough(t):
    return len(t)>=MINIMUM and min(t.signed.sum(),len(t)-t.signed.sum())>=MINIMUM

def release(t):
    return all(enough(t.loc[t.education.eq(k)]) for k in GROUPS)

def incidence(t,year):
    out=[]
    for residence in [0,1,None]:
        z=t if residence is None else t.loc[t.residence.eq(residence)]
        if not release(z):continue
        for name,g in z.groupby('education',observed=True):
            values=g.signed.to_numpy()
            weights=g.weight.to_numpy()
            mean=np.average(values,weights=weights)
            score=weights*(values-mean)/weights.sum()
            sums=pd.Series(score).groupby(g.psu.to_numpy()).sum().to_numpy()
            clusters=len(sums)
            if clusters<2:continue
            se=np.sqrt((sums@sums)*clusters/(clusters-1))
            margin=student_t.ppf(.975,clusters-1)*se
            out.append(dict(year=year,residence={0:'rural',1:'urban',None:'all'}[residence],
                education=str(name),n_rounded=round(len(g),-1),signed_contract_pct=100*mean,
                low=100*max(0,mean-margin),high=100*min(1,mean+margin)))
    return out

def model(d,year,spec,controls):
    if not release(d):return []
    groups=pd.get_dummies(d.education,drop_first=True,dtype=float)
    fixed=pd.get_dummies(d[controls].astype(str),drop_first=True,dtype=float)
    z=np.column_stack([np.ones(len(d)),groups,fixed])
    weight=d.weight.to_numpy()/d.weight.mean()
    y=d.signed.to_numpy()
    x=z*np.sqrt(weight[:,None])
    coef,_,rank,_=np.linalg.lstsq(x,y*np.sqrt(weight),rcond=None)
    bread=np.linalg.pinv(x.T@x,hermitian=True)
    influence=z*(weight*(y-z@coef))[:,None]
    scores=pd.DataFrame(influence).groupby(d.psu.to_numpy()).sum().to_numpy()
    clusters=len(scores)
    if clusters<2 or len(d)<=rank:return []
    correction=clusters/(clusters-1)*(len(d)-1)/(len(d)-rank)
    covariance=bread@(scores.T@scores)@bread*correction
    out=[]
    for i,name in enumerate(ADJACENT,1):
        v=np.zeros(z.shape[1])
        v[i]=1
        if i>1:v[i-1]=-1
        if np.linalg.norm(v-bread@(x.T@x)@v)>1e-6:continue
        effect=100*(v@coef)
        se=100*np.sqrt(max(0,v@covariance@v))
        if se<=0:continue
        margin=student_t.ppf(.975,clusters-1)*se
        out.append(dict(year=year,spec=spec,comparison=name,n_rounded=round(len(d),-1),psus=clusters,
               diff_pp=effect,low=effect-margin,high=effect+margin,se=se,p=2*student_t.sf(abs(effect/se),clusters-1)))
    return out

def wave(d,no,year):
    x=prepare(d,no)
    rates=incidence(x,year)
    models=model(x,year,'all_workers',FACTORS)
    if 'occupation' in x:
        core=x.dropna(subset=['occupation'])
        models+=model(core,year,'demographic_and_province',FACTORS)
        models+=model(core,year,'plus_two_digit_occupation',FACTORS+['occupation'])
        models+=model(core.loc[core.jobclass.eq(4)],year,'jobclass_four',FACTORS+['occupation'])
        if 'employer_type' in core:
            matched=core.dropna(subset=['employer_type'])
            models+=model(matched,year,'employer_matched',FACTORS+['occupation'])
            models+=model(matched,year,'plus_employer_type',FACTORS+['occupation','employer_type'])
        nine=prepare(d,no,include_nine=True).dropna(subset=['occupation'])
        models+=model(nine,year,'include_code_nine',FACTORS+['occupation'])
    return rates,models

def changes(models):
    if models.empty:return pd.DataFrame()
    by=['spec','comparison']
    pair=models.loc[models.year==2020].merge(models.loc[models.year==2022],on=by,suffixes=('_20','_22'))
    if pair.empty:return pd.DataFrame()
    change=pair.diff_pp_22-pair.diff_pp_20
    upper_se=pair.se_22+pair.se_20
    df=np.minimum(pair.psus_20,pair.psus_22)-1
    half=student_t.ppf(.975,df)*upper_se
    out=pair[by].copy()
    out['change_pp']=change
    out['se_upper']=upper_se
    out['low']=change-half
    out['high']=change+half
    out['p_conservative']=2*student_t.sf(abs(change/upper_se),df)
    return out

def correction(models,change):
    if models.empty:return
    p=models.p.to_numpy()
    if len(change):p=np.r_[p,change.p_conservative]
    order=np.argsort(p)
    adjusted=np.empty_like(p)
    adjusted[order]=np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))
    models['holm']=adjusted[:len(models)]
    if len(change):change['holm']=adjusted[len(models):]

def check_archive(rates,models):
    base=Path(__file__).resolve().parent
    x=pd.read_csv(base/'contracts_china_2022.csv')
    y=pd.read_csv(base/'contract_gaps_china_2022.csv')
    a=rates.loc[(rates.year==2022)&rates.residence.ne('all')]
    b=models.loc[(models.year==2022)&models.spec.isin(y.spec)]
    for expected,actual,keys,fields in [(x,a,['residence','education'],['signed_contract_pct','n_rounded']),
                                   (y,b,['spec','comparison'],['diff_pp','low','high','n_rounded','psus'])]:
        q=expected.merge(actual,on=keys,suffixes=('_ref','_repl'),validate='1:1')
        if len(q)!=len(expected) or any(not np.allclose(q[k+'_ref'],q[k+'_repl'],atol=.0051,rtol=0) for k in fields):
            raise ValueError('2022 baseline did not match archived tables')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file2020',type=Path,required=True)
    parser.add_argument('--file2022',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    rates=[]
    models=[]
    for year,file in [(2020,args.file2020),(2022,args.file2022)]:
        data,no=extract(file,year)
        a,b=wave(data,no,year)
        rates.extend(a)
        models.extend(b)
    rates=pd.DataFrame(rates)
    models=pd.DataFrame(models)
    check_archive(rates,models)
    change=changes(models)
    correction(models,change)
    args.output.mkdir(parents=True,exist_ok=True)
    for name,table in [('rates',rates),('contrasts',models),('changes',change)]:
        if len(table):
            printable=table.copy()
            for k in printable.select_dtypes('number'):
                printable[k]=printable[k].round(5 if k in {'p','holm','p_conservative'} else 2)
            printable.to_csv(args.output/(name+'.csv'),index=False)
    print('Completed. 2022 reproduces the published aggregate benchmark.')
if __name__=='__main__':
    try:main()
    except Exception as e:
        print('Stopped before release. Review the source schema and aggregate benchmark.',type(e).__name__)
        raise SystemExit(1) from None
