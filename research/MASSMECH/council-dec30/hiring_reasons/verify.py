"""Replay the public-table check and test corner cases of the four-cell bounds."""
import csv,io,subprocess,sys,tempfile
from pathlib import Path
from decimal import Decimal as D
from bounds import endpoints
ROOT=Path(__file__).resolve().parent
def ranges(a,b,q):
    v=endpoints(D(a),D(b),D(q))
    return {k:D(i) for k,i in v.items()}
def check():
    # Equal to the reporting threshold after rounding.
    assert ranges('45.1','55',0)['both_low']==0
    assert ranges('45.2','55',0)['both_low']==D('.1')
    assert ranges('100','100',0)['both_low']==D('99.9')
    assert ranges('100','100',0)['neither_high']==D('.05')
    assert ranges('0','0',0)['neither_low']==D('99.9')
    for a in [0,20,50,80,100]:
        for b in [0,20,50,80,100]:
            prev=None
            for q in ('0','.10','.30','1'):
                p=ranges(a,b,q)
                r=ranges(b,a,q)
                for suffix in ('_low','_high'):
                    assert p['both'+suffix]==r['both'+suffix]
                    assert p['adequate_only'+suffix]==r['recruit_only'+suffix]
                for key in ['both','adequate_only','recruit_only','neither']:
                    if prev:
                        assert p[key+'_low']<=prev[key+'_low'] and p[key+'_high']>=prev[key+'_high']
                    if q=='1':
                        assert p[key+'_low']==0 and p[key+'_high']==100
                prev=p
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run([sys.executable,'-B',str(ROOT/'bounds.py'),'--source',
            str(ROOT/'source'/'trng_cvt_02s-2020.json'),'--out',temp],check=True)
        for f in ('coverage.csv','bounds.csv','summary.csv'):
            assert (Path(temp)/f).read_bytes()==(ROOT/'results'/f).read_bytes()
    with (ROOT/'results'/'summary.csv').open() as stream:
        z=list(csv.DictReader(stream))
    for row in z:
        assert int(row['exclusive_possible'])+int(row['both_forced'])==int(row['systems'])
    test=subprocess.run([sys.executable,'-B',str(ROOT.parent/'review'/'household_on_recruitment.py'),
        str(ROOT/'source'/'trng_cvt_02s-2020.json')],check=True,capture_output=True,text=True)
    alternative={(r['geo'],r['omit_pct']):r for r in csv.DictReader(io.StringIO(test.stdout)) if r['omit_pct']}
    assert len(alternative)==81
    with (ROOT/'results'/'bounds.csv').open() as stream:
        count=0
        for row in csv.DictReader(stream):
            checkrow=alternative[row['code'],row['omission_pct']]
            assert abs(D(row['tipping_pct'])-D(checkrow['exclusivity_threshold_pct']))<=D('0.000000501')
            for group in ['both','adequate_only','recruit_only','neither']:
                for suffix,ref in [('low','min'),('high','max')]:
                    assert D(row[group+'_'+suffix])==D(checkrow[group+'_'+ref])
            count+=1
    assert count==159
    print('PASS all eight endpoints and tipping share in all 159 rows against independent vertex method.')
    print('PASS threshold, corner, symmetry, widening and accounting checks. Three tables reproduced.')
if __name__=='__main__':
    check()
