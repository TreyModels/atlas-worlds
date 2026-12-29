"""Independent arithmetic from the inputs, plus an optional byte replay in a fresh directory."""
from prepare import ROOT, PANEL, PANEL_HASH, checked, argparse, Path, np
import csv
import gzip
import math
from statistics import mean, median, correlation
from collections import defaultdict
from tempfile import TemporaryDirectory

def read(file):
    with file.open(newline='') as f:
        return list(csv.DictReader(f))

def close(a,b):
    assert math.isclose(float(a),float(b),abs_tol=1e-8,rel_tol=1e-9),(a,b)

def verify(panel):
    checked(panel,PANEL_HASH)
    results=ROOT/'results'
    def table(name):return read(results/(name+'.csv'))
    def primary(name):
        return [r for r in table(name) if r['price']=='wdi' and r['sample']=='primary']
    annual={(r['code'],int(r['year'])):r for r in read(ROOT/'input.csv') if r['code']!='STP'}
    for c,y in annual:
        if (c,y-1) not in annual:continue
        def budget_gdp(year):
            r=annual[c,year]
            return float(r['b_total_expend'])/float(r['gdp_current_lcu_wdi'])
        assert .5<=budget_gdp(y)/budget_gdp(y-1)<=2
    def consecutive(n):
        return sorted((c,y) for c,y in annual if all((c,y+k) in annual for k in range(n+1)))
    short,long=consecutive(3),consecutive(9)
    assert (len(short),len(long))==(347,100)
    def amount(c,y,b):
        r=annual[c,y]
        k='b_educ' if b=='education' else 'b_total_expend'
        d=float(r['deflator_wdi'])
        t=float(r[k])/d
        f=float(r[k+'_foreign'])/d
        return np.array([t,f,t-f])
    for b in ['education','government']:
        data={}
        for c,y in short:
            start=amount(c,y,b)
            data[c,y]=100*(amount(c,y+3,b)-start)/start[0]
        subset=[r for r in table('windows') if r['price']=='wdi' and r['sector']==b]
        assert len(subset)==len(short)
        for r in subset:
            t,f,z=data[r['code'],int(r['start'])]
            for v,k in zip((t,f,z),('total','foreign','residual')): close(v,r[k])
            if t>=1: close(100*f/t,r['foreign_pct_increase'])
            else: assert not r['foreign_pct_increase']
        for row in primary('growth_shares'):
            if row['sector']!=b:continue
            threshold=int(row['threshold'])
            d=defaultdict(list)
            for (c,y),(t,f,z) in data.items():
                if t>=threshold: d[c].append(100*f/t)
            med=[median(v) for v in d.values() if len(v)>=int(row['minimum'])]
            close(len(med),row['systems'])
            close(median(med),row['median_pct'])
            n=len(med)
            sample=np.random.default_rng(3012030).integers(n,size=(10000,n),dtype=np.int32)
            ci=np.quantile(np.median(np.array(med)[sample],axis=1),[.025,.975])
            close(ci[0],row['median_pct_lo'])
            close(ci[1],row['median_pct_hi'])
        for row in primary('components'):
            if row['sector']!=b or row['group']!='complete':continue
            for i,key in enumerate(('total','foreign','residual')):
                d=defaultdict(list)
                for (c,y),a in data.items():d[c].append(a[i])
                close(mean(map(mean,d.values())),row[key])
        offset=defaultdict(int)
        for t,f,z in data.values():
            if abs(f)<.0001: tag=('flat','foreign_flat')
            else:
                direction='rise' if f>0 else 'fall'
                action='same_or_flat' if (f*z>=0 or abs(z)<.0001) else (
                    'full' if abs(t)<.0001 else ('partial' if abs(f)>abs(z) else 'more_than_full'))
                tag=direction,action
            offset[tag]+=1
        for r in primary('offsets'):
            if r['sector']==b: close(offset[r['foreign_direction'],r['offset']],r['events'])
    with gzip.open(panel,'rt') as fp:
        pupil={(r['code'],int(r['year']),r['stage']):r for r in csv.DictReader(fp)}
    checked_count=0
    for row in primary('timing'):
        if row['support'] not in ['accounts','level']: continue
        stage,k=row['level'],row['outcome']
        by_code=defaultdict(list)
        for c,y in long:
            a,b,d,e=[amount(c,y+i,row['sector']) for i in (0,3,6,9)]
            j=1 if row['predictor']=='foreign' else 2
            x=(d[j]-b[j])/b[0]
            if stage=='all':
                ix=3-j
                l,r=(b[ix]-a[ix])/b[0],(e[ix]-d[ix])/b[0]
            else:
                vals=[float(pupil[c,y+i,stage][k] or 0) for i in (0,3,6,9)]
                if min(vals)<=0: continue
                u,v,w,z=vals
                if k=='ratio': l,r=v-u,z-w
                else: l,r=math.log(v/u),math.log(z/w)
            by_code[c].append((x,l,r))
        close(len(by_code),row['systems'])
        close(sum(map(len,by_code.values())),row['windows'])
        x,l,r=zip(*[list(map(mean,zip(*obs))) for obs in by_code.values()])
        close(correlation(x,l),row['prior_r'])
        close(correlation(x,r),row['later_r'])
        checked_count+=1
        if row['sector']=='education' and row['predictor']=='foreign' and stage=='all':
            # Check the moment-based bootstrap by directly retaining repeated countries.
            ix=np.random.default_rng(3012030).integers(len(x),size=(10000,len(x)),dtype=np.int32)
            def correlation_draws(y):
                a,b=np.array(x)[ix],np.array(y)[ix]
                a-=a.mean(axis=1,keepdims=True)
                b-=b.mean(axis=1,keepdims=True)
                return (a*b).sum(axis=1)/np.sqrt((a*a).sum(axis=1)*(b*b).sum(axis=1))
            ci=np.quantile(correlation_draws(r)-correlation_draws(l),[.025,.975])
            close(ci[0],row['difference_r_lo'])
            close(ci[1],row['difference_r_hi'])
    for row in table('timing'):
        assert (int(row['systems'])<12)==(row['small']=='True')
        if int(row['systems'])<12:assert not row['difference_r_lo']
        if row['sample']=='disjoint':assert row['windows']==row['systems']
    print('Independent checks passed for both accounts, offsets, contribution intervals,',
          checked_count,'timing comparisons and paired timing interval.')

def replay(panel,source):
    from prepare import prepare
    from growth import build
    from ordering import run
    with TemporaryDirectory(dir=ROOT) as temp:
        folder=Path(temp)
        if source:
            prepare(source,panel,folder/'input.csv')
            assert (folder/'input.csv').read_bytes()==(ROOT/'input.csv').read_bytes()
            print('Input reproduced from EFW archive.')
        out=folder/'results'
        w,_=build(out)
        run(w,panel,out)
        files=sorted((ROOT/'results').glob('*.csv'))
        assert len(files)==len(list(out.glob('*.csv')))==10
        for f in files:
            assert f.read_bytes()==(out/f.name).read_bytes(),f.name
        print('Reproduced all ten CSV files byte for byte.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--panel',type=Path,default=PANEL)
    parser.add_argument('--zip',type=Path)
    parser.add_argument('--replay',action='store_true')
    args=parser.parse_args()
    verify(args.panel)
    if args.replay: replay(args.panel,args.zip)
