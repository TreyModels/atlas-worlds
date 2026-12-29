"""Replay in isolation and audit the result tables using source rows and identities."""
from pathlib import Path
from collections import defaultdict,Counter
from tempfile import TemporaryDirectory
import csv,math,hashlib,sys,subprocess
from fractions import Fraction as F
from sources import ROOT,args,law

def require(a,b):
    if not math.isclose(float(a),float(b),rel_tol=1e-8,abs_tol=1e-8):
        raise AssertionError((a,b))

def main():
    p=args()
    dest=p.out
    assert hashlib.sha256((ROOT/'PLAN.md').read_bytes()).hexdigest()=='9837cef2b2a28bd5b72743d891ea213b53d9542eafc800c234bdb0f58693348c'
    def rows(name):
        with (dest/(name+'.csv')).open(encoding='utf-8') as f:
            return list(csv.DictReader(f))
    with TemporaryDirectory() as folder:
        cmd=[sys.executable,'-B',str(ROOT/'score.py'),'--out',folder,
             '--trajectories',str(p.trajectories),'--consumption',str(p.consumption)]
        if p.archive is not None:
            cmd.extend(['--archive',str(p.archive)])
        subprocess.run(cmd,check=True)
        a={q.name:q.read_bytes() for q in Path(folder).glob('*.csv')}
        b={q.name:q.read_bytes() for q in dest.glob('*.csv')}
        assert a==b and len(a)==12
    # Reconstruct rates from original reports by country using exact rational arithmetic.
    t,codes,_=law(p.archive)
    comp=t['comp']
    primary={}; rates={}
    for rec in rows('cells'):
        k=int(rec['k'])
        tab=t[rec['series']]
        yrs=range(int(rec['first']),int(rec['last'])+1)
        risk=Counter()
        winning=Counter()
        for (country,year),v in tab.items():
            if year+1 not in yrs or v!=int(rec['prior']): continue
            a,b=tab.get((country,year+1)),tab.get((country,year+2))
            if None in (a,b): continue
            risk[country]+=1
            ok=max(a,b)<k if rec['check']=='reversal' else min(a,b)>=k
            if ok: winning[country]+=1
        assert len(risk)==int(rec['systems']) and sum(risk.values())==int(rec['eligible'])
        assert len(winning)==int(rec['systems_sustained']) and sum(winning.values())==int(rec['sustained'])
        if not risk:
            assert rec['system_pct']==''
            continue
        v={c:F(100*winning[c],n) for c,n in risk.items()}
        pct=sum(v.values())/len(v)
        require(pct,rec['system_pct'])
        if rec['check']=='primary':
            key=k,rec['period']
            primary[key]=pct
            rates[key]=v
    delta={k:primary[k,'after']-primary[k,'before'] for k in [8,9,10]}
    contrast=delta[9]-(delta[8]+delta[10])/2
    require(contrast,rows('comparisons')[0]['contrast_pp'])
    common=set(rates[9,'before']).intersection(rates[9,'after'])
    assert len(common)==12 and not any(rates[9,'before'][c] for c in common)
    assert [c for c,v in rates[9,'after'].items() if v]==['TUV']
    assert [comp['TUV',y] for y in [2017,2018,2019]]==[8,9,9]
    assert rows('bootstrap')[0]['report_interval']=='0'
    expected={(c,t) for (c,t),v in comp.items() if 2004<=t<=2021 and v is not None and v>=9
              and comp.get((c,t-1)) in [6,7,8] and (comp.get((c,t+1)) or 0)>=9}
    obs={(z['code'],int(z['year'])) for z in rows('events')}
    assert obs==expected and len(obs)==27
    matched=[r for r in rows('matching') if r['match']]
    assert len(matched)==8 and max(int(z['year']) for z in matched)==2013
    for row in rows('school_changes'):
        for f in ('age','roll','staff','roll_per_age','staff_per_age'):
            lo,hi=row[f+'_start'],row[f+'_end']
            if lo and hi: require(row[f],100*math.log(float(hi)/float(lo)))
            else: assert not row[f]
    for row in rows('delivery')+rows('household'):
        if row['mean_gap']:
            require(row['mean_gap'],float(row['pairs_event_mean'])-float(row['pairs_control_mean']))
        else: assert int(row['paired'])==0
    print(f'12 tables replayed byte for byte. Verified {len(rows("cells"))} cells, contrast {contrast} ({float(contrast):.5f} pp), {len(obs)} events, {len(matched)} matches and endpoint identities.')

if __name__=='__main__': main()
