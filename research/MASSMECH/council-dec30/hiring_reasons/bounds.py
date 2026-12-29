"""Feasibility of four answer combinations in Eurostat's published aggregate table."""
import argparse,csv,hashlib,json
from decimal import Decimal as D
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent
URL='https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/trng_cvt_02s?lang=en&time=2020'
SHA='924203a7a06f3ef0b4077a8af0619413d23a44b8752d1f9d1fe5cfc9338b2315'
LOCK='b9c104704720b0ec1ad94799a68430a695b5c572ec09c01948cc78316b983e8e'
A='QLF_COR'
B='RECR_SKIL_ND'
H=D(100)
HALF=D('0.05')

def save(path,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def extract(blob):
    v=json.loads(blob,parse_float=D)
    assert v['extension']['id']=='TRNG_CVT_02S'
    assert v['label'].endswith('% of non-training enterprises')
    dims=v['dimension']
    def cell(c,reason):
        keys={'freq':'A','size_emp':'TOTAL','reason':reason,'unit':'PC','geo':c,'time':'2020'}
        key=0
        for dim,size in zip(v['id'],v['size']):
            key=key*size+dims[dim]['category']['index'][keys[dim]]
        val=v['value'].get(str(key))
        flag=v['status'].get(str(key),'')
        if val is not None:
            val=D(val)
            assert 0<=val<=100 and val.quantize(D('0.1'))==val
        assert 'C' not in flag or val is None
        return val,flag
    result=[]
    for c,name in dims['geo']['category']['label'].items():
        if c.startswith('EU'):continue
        a,fa=cell(c,A)
        b,fb=cell(c,B)
        code=('missing' if a is None or b is None else 'unflagged' if not (fa or fb)
              else 'break' if set((fa,fb))<={'','b'} else 'flagged')
        result.append(dict(code=c,system=name,adequate=a,flag_a=fa,recruit=b,flag_b=fb,eligibility=code))
    assert len(result)==31
    return result

def interval(p,q):
    # Missing fraction at most q, with arbitrary unobserved answers.
    return ((1-q)*max(D(0),p-HALF), (1-q)*min(H,p+HALF)+q*H)

def endpoints(a,b,q):
    al,ah=interval(a,q)
    bl,bh=interval(b,q)
    bounds={'both':(max(D(0),al+bl-H),min(ah,bh)),
      'adequate_only':(max(D(0),al-bh),min(ah,H-bl)),
      'recruit_only':(max(D(0),bl-ah),min(bh,H-al)),
      'neither':(max(D(0),H-ah-bh),H-max(al,bl))}
    out={}
    for cell,(low,high) in bounds.items():
        assert 0<=low<=high<=H
        out[cell+'_low']=f'{low:.4f}'
        out[cell+'_high']=f'{high:.4f}'
    low_sum=sum(interval(p,D(0))[0] for p in (a,b))
    out['tipping_pct']=f'{(H*(1-H/low_sum) if low_sum>H else D(0)):.6f}'
    return out

def run(source,out):
    assert hashlib.sha256((ROOT/'PLAN.md').read_bytes()).hexdigest()==LOCK
    if source:blob=source.read_bytes()
    else:
        with urlopen(URL,timeout=60) as res:blob=res.read()
    if hashlib.sha256(blob).hexdigest()!=SHA:
        raise ValueError('Changed file. Use the archived Eurostat 2020 JSON with --source.')
    out.mkdir(parents=True,exist_ok=True)
    roster=extract(blob)
    save(out/'coverage.csv',roster)
    rows=[]
    totals=[]
    for run,allowed in [('main',('unflagged',)),('include_break',('unflagged','break'))]:
        for k in [0,10,30]:
            sub=[]
            for r in roster:
                if r['eligibility'] not in allowed:continue
                pair=endpoints(r['adequate'],r['recruit'],D(k)/H)
                sub.append(dict(sample=run,omission_pct=k,code=r['code'],system=r['system'],**pair))
            rows.extend(sub)
            counts={cell+'_forced':sum(D(row[cell+'_low'])>0 for row in sub)
                    for cell in ['both','adequate_only','recruit_only','neither']}
            totals.append(dict(sample=run,omission_pct=k,systems=len(sub),**counts,
                       exclusive_possible=len(sub)-counts['both_forced']))
    save(out/'bounds.csv',rows)
    save(out/'summary.csv',totals)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,help='Original Eurostat JSON-stat file, otherwise download the table')
    p.add_argument('--out',type=Path,default=ROOT/'results')
    args=p.parse_args()
    run(args.source,args.out)
