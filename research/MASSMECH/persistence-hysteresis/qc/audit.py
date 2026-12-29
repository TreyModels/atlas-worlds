"""Independent accounting check. Only national aggregate data. See QC.md."""
import argparse, csv, gzip, hashlib, math
from pathlib import Path
from collections import defaultdict,Counter
from statistics import median
from scipy.stats import binomtest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
def read(path):
    fn=gzip.open if str(path).endswith(('.gz','.bin')) else open
    with fn(path,'rt',encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)

def verify(path,digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError(path)
    return path

def check(a,b,tol=2e-7):
    if not math.isclose(float(a),float(b),rel_tol=tol,abs_tol=tol):raise ValueError((a,b))

def original(research):
    p=verify(research/'overnight-research-2026-12-23/spending-growth-dec26/panel.csv.gz','d1a7d0cfe443e09598cf34f877d57927286508e6bec5a254aeb35ed9edaa7309')
    t=verify(research/'MASSMECH/surplus-motor/fiscal/annual.csv.gz','7d2f8abca0cca962cb52d999cf40136e2d3a49c2a4f22556096837309ecb13b2')
    pop={(r['code'],r['year']):r for r in read(p)}
    tax={(r['code'],r['year']):r['tax_share']for r in read(t)}
    tally=Counter()
    for r in read(ROOT/'government/fiscal_inputs.csv'):
        k=r['code'],r['year']
        if r['tax_share']:check(tax[k],r['tax_share'])
        if r['population']:
            check(r['population'],pop[k]['population'])
            if r['real_total']:
                check(float(r['real_total'])/float(r['population']),pop[k][r['stage']])
                tally['estimated'if r['flag']else 'unflagged']+=1
    print('Checked government real expenditure per resident against earlier release.',dict(tally))

def contrasts(hourly):
    basic='EDU_AGGREGATE_'
    for stage,a,b in [('primary','BAS','LTB'),('secondary','INT','BAS'),('tertiary','ADV','INT')]:
        yield ('hourly_' if hourly else 'monthly_')+stage,basic+a,basic+b
    if hourly:return
    for v in ('11','97'):
        s='EDU_ISCED'+v+'_'
        for tag,i,j in [('primary_none','1','X'),('primary_less','1','LTB'),('lower','2','1'),('upper','3','2'),('tertiary','6' if v=='11'else'5','3')]:
            yield 'v'+v+'_'+tag,s+i,(basic if j=='LTB'else s)+j

def paychecks(cache):
    monthly=verify(cache/'surplus-actors-dec26/ilo.bin','e87064122590982c715ca574f63b97a4986a8c0a6bbc8bccc0361cdf1d2ac6dd')
    hourly=verify(cache/'massmech-ilo/EAR_EHRA_SEX_EDU_NB_A.csv.gz','240e8b57735c0085d9f47d551360af661187eee1f9dfa4635ae86f80e0124ed8')
    result={}
    for source in [monthly,hourly]:
        w=defaultdict(dict)
        for r in read(source):
            if r['sex']!='SEX_T' or r['obs_status'] or int(r['time'])>2024:continue
            v=float(r['obs_value']or 'nan')
            if not v>0:continue
            k=r['ref_area'],r['source'],int(r['time'])
            g=r['classif1']
            assert g not in w[k]
            w[k][g]=v,tuple(r['note_'+name]for name in ('classif','indicator','source'))
        for kind,a,b in contrasts(source==hourly):
            for (c,s,t),cells in w.items():
                if a in cells and b in cells:
                    x,n=cells[a];y,m=cells[b]
                    result[kind,c,s,t]=(100*(math.log(x)-math.log(y)),(n,m))
    return result

def rules(pay):
    a,t,u,v,w=pay
    base=(a+t)/2
    if t<=0:return
    margins=min(base,t-u,base-max(u,v,w))
    for threshold,label in [(2,'weak'),(5,'main'),(10,'sharp')]:
        if margins>=threshold:yield label
    if base>=5 and max(abs(x-base) for x in (u,v,w))<=2:yield 'stable'
    if base>=5 and min(t-u,base-u)>=5 and w>=base-2:yield 'recovered'

def paths(series):
    candidates={}
    for (contrast,c,s,t),(r,n) in series.items():
        def seq(a,b):
            each=[series.get((contrast,c,s,t+i))for i in range(a,b+1)]
            if all(x and x[1]==n for x in each):return [x[0]for x in each]
        path=seq(-1,3)
        if path is None:continue
        base=sum(path[:2])/2
        early=seq(-3,0)
        late=seq(4,6)
        for label in rules(path):
            key=contrast,c,s,t,label
            candidates[key]=dict(base=base,confirmed=path[4],near=max(path[2:])<=100*math.log(1.1),
                parity=path[4]<=0,follow=bool(late),suppressed=late and max(late)<=base-5,
                roundtrip=early and path[1]-early[0]>=5 and abs(path[4]-early[0])<=5)
    return candidates

def firsts(candidates):
    found={}
    for k in sorted(candidates,key=lambda k:(k[3],k[2])):
        kind,c,s,t,rule=k
        found.setdefault((kind,c,rule),k)
    return found

STAGES=['primary','secondary','tertiary']
def unpack():
    v={}
    for r in read(ROOT/'premiums.csv'):
        key=(r['definition'],r['code'],r['source'],int(r['year']))
        assert key not in v
        v[key]=(float(r['premium']),r['notes'])
    return v

def verify_source(cache):
    a=paychecks(cache)
    b=unpack()
    assert a.keys()==b.keys()
    for k,(p,groups) in a.items():
        check(p,b[k][0])
        assert b[k][1]==';'.join('|'.join([i,s,c])for c,i,s in groups)
    print('Verified',len(a),'premium levels and notes from archived ILOSTAT inputs.')

def growth(x,key,t,a=3,b=6):
    if (key,t+a) in x and (key,t+b) in x:
        return 100*(x[key,t+b]/x[key,t+a]-1)

def simple_sign(x):
    valid=[r for r in x if r is not None and abs(r+5)>1.e-8]
    n=len(valid)
    if n<10:return 1.
    return binomtest(sum(r>-5 for r in valid),n,.5).pvalue

def holm(p):
    # In each sequential family, the smallest p has the most competitors.
    out={}
    x=0
    for i,key in enumerate(sorted(p,key=p.get)):
        x=max(x,p[key]*(len(p)-i))
        out[key]=min(1.,x)
    return out

def within(R,S,G):
    # De-mean on alternating dimensions to avoid using the model's dummy regression.
    def changes(panel):
        return { (c,t):100*math.log(panel[c,t+3]/v)
            for (c,t),v in panel.items() if (c,t+3)in panel }
    r,s,g=[changes(x)for x in (R,S,G)]
    rows={ (c,t):(r[c,t],s[c,t],g[c,t],r[c,t+4],s[c,t+4]) for c,t in sorted(r)
        if (c,t) in s and (c,t) in g and (c,t+4) in r and (c,t+4) in s}
    while True:
        old=len(rows)
        cnt=[Counter(k[j]for k in rows)for j in range(2)]
        rows={k:v for k,v in rows.items()if min(cnt[j][k[j]]for j in range(2))>1}
        if len(rows)==old:break
    n=len(rows);countries=len(cnt[0])
    if n<60 or countries<20:return
    F=[np.unique(axis,return_inverse=True)[1] for axis in zip(*rows)]
    Z=np.array(list(rows.values()))
    rank=sum(map(len,cnt))-1
    # Count connected components of the country/year incidence graph.
    groups=[{x}for x in range(len(cnt[0]))]
    for t in range(len(cnt[1])):
        pool=set(F[0][F[1]==t])
        join=[a for a in groups if a & pool]
        groups=[a for a in groups if not a & pool]+[set.union(*join)]
    rank-=len(groups)-1
    def means(idx):
        return np.column_stack([np.bincount(idx,weights=v)/np.bincount(idx) for v in Z.T])[idx]
    for _ in range(500):
        for idx in F:Z-=means(idx)
        if abs(means(F[0])).max()<1e-11:break
    else:raise RuntimeError('alternating projections did not converge')
    earlier_R,earlier_S,gdp,later_R,later_S=Z.T
    for label,x,y in [('tax_to_spending',earlier_R,later_S),('spending_to_tax',earlier_S,later_R)]:
        # Frisch-Waugh-Lovell with the GDP control partialled out.
        u=x-gdp*((x@gdp)/(gdp@gdp))
        v=y-gdp*((y@gdp)/(gdp@gdp))
        b=(u@v)/(u@u)
        scores=np.bincount(F[0],weights=u*(v-b*u))
        se=math.sqrt(scores@scores* countries/(countries-1)*(n-1)/(n-rank-2))/(u@u)
        from scipy.stats import t as student
        yield label,dict(n=n,countries=countries,beta=b,se=se,p=2*student.sf(abs(b/se),countries-1))

def fiscal():
    folder=ROOT/'government'
    for line in (folder/'frozen.sha256').read_text().splitlines():
        a,b=line.split();verify(folder/b,a)
    R,G={},{}
    S=defaultdict(dict)
    for r in read(folder/'fiscal_inputs.csv'):
        key=r['code'],int(r['year'])
        if key[1]>2024:continue
        if r['population'] and r['real_total']:
            S[r['stage']][key]=float(r['real_total'])/float(r['population'])
        if r['income']and float(r['income'])>0:
            G[key]=float(r['income'])
            if r['tax_share']and 0<float(r['tax_share'])<=100:
                R[key]=float(r['tax_share'])/100*G[key]
    first={}
    for c,t in sorted(R):
        if not all((c,t+j)in R for j in range(-1,4)):continue
        initial=math.sqrt(R[c,t-1]*R[c,t])
        level=min(initial/max(R[c,t+j]for j in [1,2,3]),R[c,t]/R[c,t+1])
        for label,v in [('weak',2),('main',5),('sharp',10),('since2000',5)]:
            if label=='since2000' and t<2000:continue
            if level>=math.exp(v/100):first.setdefault((label,c),t)
    probs={};coeff={};counts={}
    for st,values in S.items():
        measured=[growth(values,c,t) for (r,c),t in first.items()if r=='main']
        k=('sign',st)
        probs[k]=simple_sign(measured)
        counts[k]=sum(x is not None for x in measured)
        for label,terms in within(R,values,G):
            coeff[label,st]=terms
            probs[label,st]=terms['p']
    assert len(probs)==12
    return first,S,counts,coeff,probs

def fiscal_check():
    first,S,counts,coeff,probs=fiscal()
    ledger=list(read(ROOT/'government/first.csv'))
    assert len(ledger)==len(first)*len(S)
    checked=set()
    for r in ledger:
        c,t,st=r['code'],int(r['t']),r['stage']
        assert first[r['rule'],c]==t
        checked.add((r['rule'],c,st))
        z=growth(S[st],c,t)
        if z is None:assert r['after']==''
        else:check(z,r['after'])
    assert len(ledger)==len(checked)
    adjust=holm(probs)
    tests=list(read(ROOT/'government/tests.csv'))
    assert len(tests)==12
    for r in tests:
        k=(r['test'],r['stage'])
        if k in coeff:
            for field,v in coeff[k].items():check(v,r[field])
        else:
            check(counts[k],r['n'])
            if counts[k]>=10:check(probs[k],r['p'])
            else:assert not r['p']
        check(adjust[k],r['holm'])
    print('Verified',len(first),'fiscal episodes across all definitions,',len(ledger),'spending slots, 8 country/year and GDP-adjusted slopes, 12 Holm tests.')

def growth_inputs():
    values=defaultdict(dict)
    for source,fname in [('government','government/spending'),('household','household'),('student','student'),('private','private')]:
        for r in read(ROOT/(fname+'.csv')):
            k=(r['code'],int(r['year']))
            if 'real_total'in r:
                if not r['real_total']or not r['population']:continue
                value=float(r['real_total'])/float(r['population'])
            else:value=float(r.get('per_student') or r['count'])
            if value>0:
                assert k not in values[source,r['stage']]
                values[source,r['stage']][k]=value
    return values

def pay_results(q,h):
    values=growth_inputs()
    results={}
    for (m,st),v in values.items():
        g={k:growth(v,k[1],k[3]) for k in h.values() if k[0]=='monthly_'+st and k[-1]=='main'}
        w=[x for x in g.values()if x is not None]
        hit=sum(x>=-5 for x in w)
        results[m,st]=dict(total=len(g),n=len(w),positive=sum(x>0 for x in w),
            retain=hit,low=hit/len(g),high=(hit+len(g)-len(w))/len(g),p=simple_sign(w),
            suppressed=sum(v is not None and bool(q[k]['suppressed'])for k,v in g.items()),
            median=median(w) if w else None)
    return results

def maybe_check(a,b):
    if a is None:assert not b,b
    else:check(a,b)
def fields(row):
    return row['definition'],row['code'],row['source'],int(row['t']),row['rule']

def replay():
    verify(ROOT/'protocol.md','485f7437dd8a25c0fb569fb84555750f8af0c8c7ef483f82c9ef208bb8504ea8')
    b=unpack();q=paths(b);h=firsts(q); h2=firsts({k:v for k,v in q.items()if k[3]>=2000})
    allrows=list(read(ROOT/'events.csv'));index={r['id']:fields(r)for r in allrows}
    assert len(allrows)==len(index)==len(q) and set(index.values())==set(q)
    for r in allrows:
        k=fields(r);d,c,s,t,label=k
        assert r['first']==str(h[d,c,label]==k)
        assert r['first2000']==str(h2.get((d,c,label))==k)
        for name,key in [('abs10','near'),('parity','parity'),('roundtrip','roundtrip'),('still_low','suppressed')]:
            assert r[name]==str(bool(q[k][key]))
        check(r['baseline'],q[k]['base']);check(r['p3'],q[k]['confirmed'])
    print('Verified',len(q),'events across all rules, both first-episode selectors and follow-up indicators.')
    tables=growth_inputs()
    main=list(read(ROOT/'main_cases.csv'))
    assert len(main)==sum(d.startswith('monthly_') and r=='main'for d,c,r in h)*4
    for row in main:
        k=index[row['id']];d,c,s,t,label=k
        assert h[d,c,'main']==k
        v=tables[row['outcome'],row['stage']]
        for col,a,z in [('pre',-3,0),('during',0,3),('after',3,6),('gap',4,7),('short',3,5)]:
            maybe_check(growth(v,c,t,a,z),row[col])
        for col,a in [('confirm',3),('follow',6)]:
            base=growth(v,c,t,-3,0)
            ref=growth(v,c,t,0,a)
            start=growth(v,c,t,-3,a)
            maybe_check(None if ref is None else ref+100,row[col+'_vs_pre'])
            maybe_check(None if start is None else start+100,row[col+'_vs_start'])
            maybe_check(start/base if start is not None and base is not None and base>=5 else None,row[col+'_gain_fraction'])
    results=pay_results(q,h)
    p={k:x['p']for k,x in results.items()if k[0]!='private'}
    adj=holm(p)
    tests=list(read(ROOT/'tests.csv'));assert len(p)==len(tests)==9
    for row in tests:
        k=row['outcome'],row['stage']
        y=results[k]
        for col,key in [('eligible','total'),('n','n'),('positive','positive'),('retain_ge95','retain'),('bound_low','low'),
                ('bound_high','high'),('median','median')]:check(row[col],y[key])
        interval=binomtest(y['retain'],y['n']).proportion_ci()
        check(interval.low,row['ci_low']);check(interval.high,row['ci_high'])
        check(adj[k],row['holm_reserved'])
        if y['n']>=10:check(p[k],row['p']);check(adj[k],row['holm'])
        else:assert not row['p']and not row['holm']
    print('Verified',len(main),'main spending or enrolment slots over five intervals plus retention, bounds and nine-slot Holm correction.')
    matches=list(read(ROOT/'matched_histories.csv'))
    assert len(matches)==sum(r=='main'for d,c,r in h)*2*4
    for row in matches:
        k=index[row['id']];d,c,s,t,label=k
        eligible=[]
        for u in range(t-10,t+11):
            candidate=(d,c,s,u,row['comparator'])
            if abs(u-t)<5 or candidate not in q or b[d,c,s,t][1]!=b[d,c,s,u][1]:continue
            distance=abs(q[k]['confirmed']-q[candidate]['confirmed'])
            if distance<=5:eligible.append((distance,abs(t-u),u,candidate))
        assert int(row['eligible'])==len(eligible)
        if not eligible:assert not row['match_id'];continue
        _,_,u,target=min(eligible)
        assert index[row['match_id']]==target
        v=tables[row['outcome'],row['stage']]
        ratio=v[c,t+3]/v[c,u+3] if (c,t+3) in v and (c,u+3)in v else None
        ga,gb=growth(v,c,t),growth(v,c,u)
        maybe_check(ratio,row['relative_level'])
        maybe_check(ga-gb if ga is not None and gb is not None else None,row['growth_difference'])
    print('Verified',len(matches),'history comparison slots, including all unavailable comparisons.')

def descriptive():
    # These post-hoc comparisons use the broad secondary premium only.
    q=paths(unpack());h=firsts(q);V=growth_inputs()
    first={c:t for (d,c,s,t,label)in h.values() if d=='monthly_secondary' and label=='main'}
    low={c for c,t in first.items()if q[h['monthly_secondary',c,'main']]['suppressed']}
    H=V['household','secondary'];G=V['government','secondary']
    measured=lambda v:{c for c,t in first.items()if growth(v,c,t)is not None}
    observed=measured(H)
    overlap=observed & measured(G)
    for label,cases in [('Eurostat',observed),('Pay still depressed',observed & low),('Both payer measures',overlap)]:
        c=sorted(cases); print(label,', '.join(c))
        raised=sum(growth(H,i,first[i])>0 for i in c)
        regained=sum(growth(H,i,first[i],0,6)>=0 for i in c)
        print('Households above confirmation level:',raised,'of',len(c),'; at or above pre-decline:',regained)
    print('Government above confirmation on shared dates:',
        sum(growth(G,i,first[i])>0 for i in overlap),'of',len(overlap))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cache',type=Path,help='Original aggregate snapshots in overnight-research-local.')
    p.add_argument('--research',type=Path,help='Earlier published repository research directory.')
    options=p.parse_args()
    if options.cache:verify_source(options.cache)
    if options.research:original(options.research)
    replay()
    fiscal_check()
    descriptive()
