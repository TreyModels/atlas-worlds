"""Independent arithmetic checks and optional byte replay on Python 3.10.2."""
from prepare import default_panel
from prepare import D,check,PANEL,PLAN
from pathlib import Path
import argparse,csv,gzip,hashlib,math,tempfile,statistics
from collections import defaultdict
import numpy as np
def read(p):
    op=gzip.open if p.suffix=='.gz' else open
    with op(p,'rt',encoding='utf-8') as f:return list(csv.DictReader(f))
def near(i,j):
    assert math.isclose(float(i),float(j),abs_tol=5e-8,rel_tol=1e-9),(i,j)
def verify(panel):
    check(D/'PLAN.md',PLAN);check(panel,PANEL)
    if (D/'SHA256SUMS').exists():
        for row in (D/'SHA256SUMS').read_text().splitlines():
            digest,name=row.split('  ',1);check(D/name,digest)
    r=D/'results'
    values={}
    for row in read(panel):
        if row['stage'] in ('upper','lower'):
            values[row['code'],int(row['year']),row['stage']]=row
    cc={(i['code'],int(i['year'])):float(i['cons_pc'] or 0) for i in read(D/'data/consumption.csv.gz')}
    valid={}
    for code in sorted(set(i[0] for i in cc)):
        for t in range(2002,2022):
            t1=t-4;t2=t-1
            if min(cc[code,t1],cc[code,t2])<=0:continue
            z=lambda yr,l,v:float(values[code,yr,l][v] or 0)
            if min(z(y,'upper','income') for y in [t1,t2])<=0:continue
            if any(z(y,l,v)<=0 for y in [t1,t2,t,t+3] for l in ['upper','lower'] for v in ['roll','age']):continue
            a,b=[100*math.log(z(t+3,k,'roll')/z(t,k,'roll')) for k in ['upper','lower']]
            valid[code,t]=dict(upper=a,difference=a-b,g=100*math.log(cc[code,t2]/cc[code,t1]),fold=int(values[code,t,'upper']['fold']))
    eligible={(k,t) for k,t in valid if t>=2012}
    assert len(eligible)==848
    pred=read(r/'forecasts.csv')
    seen=defaultdict(set)
    errors=defaultdict(list)
    for x in pred:
        c=x['code'];t=int(x['year']);y=x['outcome'];s=x['scenario']
        assert (c,t) not in seen[s,y]
        seen[s,y].add((c,t))
        if s!='main':continue
        near(x['actual'],valid[c,t][y]);near(x['g'],valid[c,t]['g'])
        assert valid[c,t]['fold']==int(x['fold'])
        e=[abs(float(x[k])-valid[c,t][y]) for k in ['baseline','augmented']]
        errors[y,c].append(e[0]-e[1])
    assert seen['main','upper']==seen['main','difference']==eligible
    for a in ['aid','policy','secondary_budget']:
        assert seen[a+'_adjusted','upper']==seen[a+'_common','upper']
    assert seen['forward_common','upper']==seen['reverse','consumption']
    for stage in ['upper','lower','tertiary']:
        assert seen['primary_common','primary']==seen[stage+'_common',stage]
    for row in read(r/'folds.csv'):
        if row['scenario']!='main':continue
        f,t=int(row['fold']),int(row['year'])
        expected=[(k,v) for k,v in valid.items() if k[1]<=t-4 and v['fold']!=f]
        assert len(expected)==int(row['training'])
        assert len(set(k[0] for k,v in expected if v['g']<0))==int(row['contracting'])
        assert float(row['latest_end'])<t
    countries=sorted(set(k[0] for k in eligible));assert len(countries)==120
    gains=np.array([[statistics.mean(errors[y,c]) for y in ['upper','difference']] for c in countries])
    rng=np.random.default_rng(301230)
    draws=np.array([gains[row].mean(axis=0) for row in rng.integers(0,len(gains),size=(40000,len(gains)))])
    for row in read(r/'primary.csv'):
        i=['upper','difference'].index(row['outcome'])
        near(row['gain'],gains[:,i].mean())
        near(row['low'],np.quantile(draws[:,i],.0125))
        near(row['high'],np.quantile(draws[:,i],.9875))
        assert row['supported_rule']=='False'
        print(row['outcome'],'gain',gains[:,i].mean(),'upper limit at rank ±2 simulation SE',np.sort(draws[:,i])[[39455,39544]])
    print('Verified national counts, outcomes, exposure, folds, paired scores, resamples and common rows.')
def replay(panel):
    from run import run
    with tempfile.TemporaryDirectory(dir=D) as temp:
        dst=Path(temp)
        run(panel,dst)
        files=sorted(f.name for f in (D/'results').glob('*.csv'))
        assert sorted(f.name for f in dst.glob('*.csv'))==files
        for p in files:assert (dst/p).read_bytes()==(D/'results'/p).read_bytes(),p
        print(len(files),'byte-identical result tables.')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--panel',type=Path,default=default_panel())
    parser.add_argument('--replay',action='store_true')
    args=parser.parse_args()
    verify(args.panel)
    if args.replay:replay(args.panel)
