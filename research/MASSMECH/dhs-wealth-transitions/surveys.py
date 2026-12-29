"""Aggregate restricted DHS files locally. No identifying values leave memory."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import pyreadstat
from scipy.stats import t

HOME = Path(__file__).resolve().parent
COUNTRIES = {'cambodia':'KHM','indonesia':'IDN','philippines':'PHL','vietnam':'VNM'}
REQUIRED = 'hv005 hv103 hv104 hv105 hv109'.split()
METRICS = {'primary':(2,), 'secondary':(4,), 'higher':(5,),
           'secondary_given_primary':(4,2),'higher_given_secondary':(5,4)}
AGES = ['25-34','30-39']
FORMATS = {'.DTA':pyreadstat.read_dta, '.SAS7BDAT':pyreadstat.read_sas7bdat, '.SAV':pyreadstat.read_sav}
DETAIL = 'country iso3 survey year age metric'.split()
OUTPUT = DETAIL + ('top bottom all gap se lo hi n_top n_bottom psus_top psus_bottom design_status '
                   'n_all miss_top miss_bottom miss_joint df se_top se_bottom se_all').split()
DOC = 'country iso3 survey year'.split()

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576), b''): h.update(b)
    return h.hexdigest()

class Skip(Exception):
    pass

def read(p, fields):
    loader = FORMATS[p.suffix.upper()]
    names = loader(p, metadataonly=True)[1].column_names
    d = loader(p, usecols=[k for k in names if k.lower() in fields])[0]
    d.columns=d.columns.str.lower()
    return d

def ingest(files, audit):
    pr=[f for f in files if f.name[2:4].upper()=='PR']
    wi=[f for f in files if f.name[2:4].upper()=='WI']
    if len(pr)!=1: raise Skip('no unique PR roster')
    p=pr[0]
    d=read(p, REQUIRED+'hhid hv001 hv021 hv022 hv023 hv024 hv025 hv270'.split())
    if not set(REQUIRED).issubset(d): raise Skip('missing required field')
    d=d.loc[d.hv005.gt(0)].reset_index(drop=True)
    reasons=[]
    if not d.hv103.eq(1).any():reasons.append('no HV103 de facto indicator')
    if 'hv270' in d and d.hv270.isin(range(1,6)).any():
        audit['wealth']='HV270'
    elif len(wi)==1 and 'hhid' in d:
        a=read(wi[0],['whhid','wlthind5'])
        links=a.whhid.str.strip()
        if not links.is_unique or links.isna().any() or links.eq('').any():raise Skip('invalid WI join uniqueness')
        token=d.hhid.str.strip()
        match=token.isin(links).mean()
        audit['match_pct']=round(100*match,2)
        audit['wealth']='WI'
        if match < .95:reasons.append('WI linkage below 95 percent')
        d['hv270']=token.map(pd.Series(a.wlthind5.to_numpy(),index=links))
    else:
        audit['wealth']='unavailable'
        reasons.append('no DHS wealth quintile or corresponding WI file')
    if reasons: raise Skip(' | '.join(reasons))
    return d.drop(columns=['hhid'],errors='ignore')

def design(d,code,year):
    def get(k):
        if k in d and d[k].notna().all():return d[k]
        return None
    p=get('hv021')
    name='HV021'
    if p is None:
        p=get('hv001')
        name='HV001'
    if p is None or p.nunique()<2: raise Skip('no usable clusters')
    r=get('hv024')
    u=get('hv025')
    if r is not None and r.groupby(p).nunique().max()>1:
        p=pd.Series(pd.factorize(pd.MultiIndex.from_arrays([r,p]))[0])
        name+='_in_region'
    pid,levels=pd.factorize(p)
    candidates=[('HV022',get('hv022')),('HV023',get('hv023'))]
    if code=='PHL' and year==2003:candidates=candidates[1:]
    if r is not None and u is not None:
        candidates.append(('region_residence',pd.Series(pd.factorize(pd.MultiIndex.from_arrays([r,u]))[0])))
    if code=='PHL' and year==2008:candidates=[]
    candidates.extend([('region',r),('unstratified',pd.Series(0,index=d.index))])
    for label,s in candidates:
        if s is None or (label!='unstratified' and s.nunique()<2):continue
        if s.groupby(p).nunique().max()!=1:continue
        stratum=s.groupby(p).first().loc[levels].to_numpy()
        st,unique=pd.factorize(stratum)
        n=np.bincount(st)
        if n.min()>=2:break
    else:raise Skip('no usable variance design')
    def se(score):
        assert abs(score.sum())<1e-7
        delta=score-(np.bincount(st, weights=score)/n)[st]
        return np.sqrt((delta**2*(n[st]/(n[st]-1))).sum())
    return pid,se,len(levels)-len(n),name+'+'+label

def estimate(d, survey, audit, omissions):
    pid,se,df,design_name=design(d,survey['iso3'],survey['year'])
    audit.update(design_status=design_name,psus=len(np.unique(pid)),strata=len(np.unique(pid))-df)
    ok=(d.hv103.eq(1)&d.hv104.isin([1,2])).to_numpy()
    age=d.hv105.to_numpy()
    a=d.hv109.to_numpy()
    q=d.hv270.to_numpy()
    w=d.hv005.to_numpy(float)/1e6
    valid=np.isin(a,range(6))
    qv=np.isin(q,range(1,6))
    chk=ok&(age>=25)&(age<=39)
    rare=[k for k in range(6) if np.sum(chk&(a==k))<10]
    audit['rare_hv109']=' '.join(map(str,rare)) or 'none'
    result=[]
    def fit(take,y):
        n=take.sum()
        psus=len(np.unique(pid[take]))
        if n<100 or psus<20 or min(take[y].sum(),take[~y].sum())<10: raise Skip('sparse cell or PSU support')
        weights=w[take]/w[take].sum()
        prop=np.sum(weights*y[take])
        score=np.bincount(pid[take],weights=100*weights*(y[take]-prop),minlength=pid.max()+1)
        return prop*100,score,round(int(n),-1),psus
    for band in AGES:
        low,high=map(int,band.split('-'))
        base=ok&(age>=low)&(age<=high)
        top=base&np.isin(q,[4,5])
        bottom=base&np.isin(q,[1,2])
        def missing(mask,v):
            denom=w[mask].sum()
            return 100*(1-w[mask&v].sum()/denom) if denom>0 else 100.
        mj=missing(base,valid&qv)
        mt,mb=missing(top,valid),missing(bottom,valid)
        audit['missing_joint_'+band]=round(mj,2)
        audit['missing_top_'+band]=round(mt,2)
        audit['missing_bottom_'+band]=round(mb,2)
        for metric,levels in METRICS.items():
            item=dict(survey,age=band,metric=metric)
            try:
                if set(rare)&set(levels):raise Skip('rare or missing attainment category')
                if max(mj,mt,mb)>15:raise Skip('insufficient valid coverage')
                domain=valid if len(levels)==1 else valid&(a>=levels[1])
                y=valid&(a>=levels[0])
                upper,us,nu,pu=fit(top&domain,y)
                lower,ls,nl,pl=fit(bottom&domain,y)
                whole,ws,nw,_=fit(base&domain,y)
            except Skip as e:
                omissions.append(dict(item,reason=str(e)))
                continue
            gap=upper-lower
            err=se(us-ls)
            margin=t.ppf(.975,df)*err
            result.append(dict(item, top=upper, bottom=lower, all=whole, gap=gap, se=err,
                               lo=gap-margin, hi=gap+margin, n_top=nu, n_bottom=nl, psus_top=pu,
                               psus_bottom=pl, design_status=design_name, n_all=nw, miss_top=mt,
                               miss_bottom=mb, miss_joint=mj, df=df,
                               se_top=se(us), se_bottom=se(ls), se_all=se(ws)))
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('root',type=Path,help='Restricted archive with country / wave / file-type folders')
    ap.add_argument('--out',type=Path,default=HOME)
    args=ap.parse_args()
    assert digest(HOME/'dhs_protocol.md')==(HOME/'dhs_protocol.sha256').read_text().split()[0]
    surveys=[];ais=[];audits=[];omissions=[];manifest=[]
    for folder in sorted(args.root.expanduser().glob('*/*')):
        if not folder.is_dir() or not folder.name[:4].isdigit():continue
        country=folder.parent.name.lower()
        if country not in COUNTRIES: raise ValueError('extend country metadata before using a new archive')
        files=sorted(p for p in folder.rglob('*') if p.suffix.upper() in FORMATS)
        tag=folder.name
        is_ais='ais' in tag.lower()
        country_name=country.title()
        survey=dict(country=country_name,iso3=COUNTRIES[country],survey=tag,year=int(tag[:4]))
        audit=dict(survey,files=' '.join(p.name for p in files),scope='AIS' if is_ais else 'DHS')
        for f in files:
            if f.name[2:4].upper() in ('PR','WI'):
                manifest.append(dict(survey,file=f.name,sha256=digest(f)))
        try:
            d=ingest(files,audit)
            rows=estimate(d,survey,audit,omissions)
            if not rows:raise Skip('no reportable contrasts')
            (ais if is_ais else surveys).extend(rows)
            audit.update(status='separate AIS' if is_ais else 'included',reported=len(rows))
        except Skip as e:
            audit.update(status='excluded',reason=str(e),reported=0)
        audits.append(audit)
        print(country_name,tag,audit['status'],audit['reported'],flush=True)
    if not surveys: raise ValueError('empty results')
    args.out.mkdir(parents=True,exist_ok=True)
    for name,frame in [('surveys',pd.DataFrame(surveys,columns=OUTPUT)),('ais',pd.DataFrame(ais,columns=OUTPUT)),
                       ('inventory',pd.DataFrame(audits)),('omissions',pd.DataFrame(omissions,columns=DETAIL+['reason'])),
                       ('survey_inputs',pd.DataFrame(manifest))]:
        frame.to_csv(args.out/(name+'.csv'), index=False,float_format='%.8f')
if __name__=='__main__':main()
