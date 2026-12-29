"""Rebuild aggregate inputs locally from authorized DHS recodes. No individual output."""
from pathlib import Path
from itertools import combinations_with_replacement, product
from importlib.util import spec_from_file_location, module_from_spec
from hashlib import sha256
import argparse
import sys
import pandas as pd
import numpy as np

BASE=Path(__file__).resolve().parent
VARS=('p_top','q_top','p_bottom','q_bottom')
THRESHOLDS={'primary':2,'secondary':4,'higher':5}
sys.dont_write_bytecode=True


def verify(folder, manifest):
    for row in manifest.read_text().splitlines():
        digest, name=row.split()
        assert sha256((folder/name).read_bytes()).hexdigest()==digest, name


def eligible(prev):
    waves=pd.read_csv(prev/'surveys.csv',dtype={'survey':str})
    original=pd.read_csv(prev/'endpoints.csv',dtype=str)
    idn=pd.read_csv(prev/'indonesia_2007.csv',dtype=str)
    windows=[];excluded=[]
    for spec, pairs in [('main',original),('IDN_2007',idn)]:
        isos=['IDN','KHM','PHL','VNM'] if spec=='main' else ['IDN']
        for iso,age,pair in product(isos,['25-34','30-39'],['primary_secondary','secondary_higher']):
            c=pairs.query("analysis=='endpoints' & iso3==@iso & age==@age & pair==@pair")
            k=dict(spec=spec,iso3=iso,country=waves.loc[waves.iso3==iso,'country'].iloc[0],pair=pair,age=age)
            if c.empty:
                excluded.append(dict(k,reason='no matched pair of dates with both cumulative thresholds'))
                continue
            assert len(c)==1
            j=c.iloc[0]
            assert j.lower_start==j.upper_start and j.lower_end==j.upper_end
            k.update(start=j.lower_start,end=j.lower_end)
            low,high=pair.split('_')
            missing=[]
            for date in (j.lower_start,j.lower_end):
                m=waves.query('iso3==@iso & age==@age & survey==@date')
                for metric in (low,high,high+'_given_'+low):
                    if metric not in m.metric.values:missing.append(metric+' at '+date)
            if missing:
                excluded.append(dict(k,reason='earlier survey screen suppressed '+', '.join(missing)))
            else:
                windows.append(k)
    return waves,windows,excluded


def compute(d,pid,se,pair,band):
    low,high=(THRESHOLDS[l] for l in pair.split('_'))
    left,right=map(int,band.split('-'))
    mask=(d.hv103.eq(1) & d.hv104.isin([1,2]) & d.hv105.between(left,right) &
          d.hv109.isin(range(6))).to_numpy()
    w=d.hv005.to_numpy(float)/1e6
    y=d.hv109.to_numpy()
    def binary(a,e):
        assert a.sum()>=100 and len(np.unique(pid[a]))>=20 and min(a[e].sum(),a[~e].sum())>=10
        u=w[a]/w[a].sum()
        v=u @ e[a].astype(float)
        return v,np.bincount(pid[a],weights=u*(e[a]-v),minlength=pid.max()+1)
    levels=[];scores=[]
    for q in ([4,5],[1,2]):
        b=mask&d.hv270.isin(q).to_numpy()
        p,sp=binary(b,y>=low)
        r,sr=binary(b&(y>=low),y>=high)
        h,sh=binary(b,y>=high)
        assert abs(p*r-h)<1.e-12 and np.max(abs(r*sp+p*sr-sh))<1.e-12
        levels.extend([p,r]); scores.extend([sp,sr])
    out=dict(zip(VARS,levels))
    for i,j in combinations_with_replacement(range(4),2):
        a,b=scores[i],scores[j]
        out['cov_'+str(i)+str(j)]=(se(a+b)**2-se(a-b)**2)/4
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('prior',type=Path)
    ap.add_argument('root',type=Path)
    ap.add_argument('--out',type=Path,default=BASE)
    args=ap.parse_args()
    prev=args.prior.expanduser()
    verify(BASE,BASE/'protocol.sha256')
    verify(prev,BASE/'source.sha256')
    spec=spec_from_file_location('prev_survey',prev/'surveys.py')
    s=module_from_spec(spec)
    spec.loader.exec_module(s)
    waves,windows,excluded=eligible(prev)
    files=pd.read_csv(prev/'survey_inputs.csv',dtype=str)
    targets={}
    for z in windows:
        for year in (z['start'],z['end']):
            targets.setdefault((z['iso3'],z['country'],year),set()).add((z['age'],z['pair']))
    outputs=[]
    for (iso,country,tag), requests in sorted(targets.items()):
        info=dict(iso3=iso,country=country,survey=tag,year=int(tag[:4]))
        folder=args.root.expanduser()/country.lower()/tag
        sources=files.query('iso3==@iso & survey==@tag')
        paths=[]
        for f in sources.itertuples():
            path,=folder.rglob(f.file)
            assert s.digest(path)==f.sha256
            paths.append(path)
        d=s.ingest(paths,{})
        screened=pd.DataFrame(s.estimate(d,info,{},[]))
        pid,se,df,status=s.design(d,iso,int(tag[:4]))
        for band,pair in sorted(requests):
            row=dict(iso3=iso,survey=tag,age=band,pair=pair,df=df,design=status)
            row.update(compute(d,pid,se,pair,band))
            ref=waves.query('iso3==@iso & survey==@tag & age==@band').set_index('metric')
            check=screened.query('age==@band').set_index('metric')
            low,high=pair.split('_')
            for metric in [low, high+'_given_'+low, high]:
                for field in ['top','bottom','se','se_top','se_bottom','df']:
                    assert abs(ref.loc[metric,field]-check.loc[metric,field])<1e-7
                assert ref.loc[metric,'design_status']==status
            outputs.append(row)
        print(iso,tag,'aggregate matrices',len(requests),flush=True)
    args.out.mkdir(parents=True,exist_ok=True)
    for name,rows in [('covariance',outputs),('windows',windows),('exclusions',excluded)]:
        pd.DataFrame(rows).to_csv(args.out/(name+'.csv'),index=False,float_format='%.16g')


if __name__=='__main__':main()
