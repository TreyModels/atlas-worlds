"""Country-weighted spending and enrolment accounting. Frozen event clock in spells.py."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import binomtest,beta
from spells import HERE,STAGES,RULES,write

EPS=1e-7
TIMES={'pre':(-3,0),'during':(0,3),'after':(3,6),'gap':(4,7),'short':(3,5)}
OUTCOMES=['household','student','government','private']
MAIN=OUTCOMES[:3]

def extract():
    tables={}
    for key in OUTCOMES:
        file=HERE/('government/spending.csv' if key=='government' else key+'.csv')
        z=pd.read_csv(file)
        if key in ['household','government']:
            z['level']=z.real_total/z.population
            z['total']=z.real_total
            z['by_age']=z.real_total/z.age
        else:
            z['level']=z['per_student'] if key=='student' else z['count']
        if 'flag' not in z:z['flag']=''
        z['flag']=z.flag.fillna('')
        assert not z.duplicated(['code','stage','year']).any()
        for denom in ['level','total','by_age']:
            if denom not in z:continue
            keep=z[z[denom].gt(0)&np.isfinite(z[denom])]
            tables[(key,denom)]={(a,b,c):(d,f) for a,b,c,d,f in keep[['code','stage','year',denom,'flag']].itertuples(index=False,name=None)}
    return tables

def outcomes(events,tables):
    rows=[]
    for r in events.itertuples():
        for (outcome,denom),measures in tables.items():
            if denom!='level' and not (r.rule=='main' and r.first and r.definition.startswith('monthly_')):continue
            v={i:measures.get((r.code,r.stage,r.t+i),(np.nan,'')) for i in [-3,0,3,4,5,6,7]}
            out=dict(id=r.id,code=r.code,stage=r.stage,definition=r.definition,rule=r.rule,t=r.t,
                     first=r.first,annual=r.annual,first2000=r.first2000,abs10=r.abs10,parity=r.parity,
                     still_low=r.still_low,known_above_cut=r.known_above_cut,known_recovered=r.known_recovered,
                     roundtrip=r.roundtrip,outcome=outcome,denom=denom)
            for i,(amt,flag) in v.items():
                k=('m' if i<0 else 'p')+str(abs(i))
                out['y_'+k]=amt;out['flag_'+k]=flag
            for w,(a,b) in TIMES.items():
                out[w]=100*(v[b][0]/v[a][0]-1)
                out[w+'_flag']=bool(v[b][1] or v[a][1])
            out['acceleration']=out['after']-out['pre']
            out['pre_growth_5']=out['pre']>=5-EPS
            for j,b in [(3,'confirm'),(6,'follow')]:
                out[b+'_vs_pre']=100*v[j][0]/v[0][0]
                out[b+'_vs_start']=100*v[j][0]/v[-3][0]
                out[b+'_gain_fraction']=(v[j][0]-v[-3][0])/(v[0][0]-v[-3][0]) if out['pre_growth_5'] else np.nan
            rows.append(out)
    return pd.DataFrame(rows)

def quantify(y,n):
    z=np.array(y,dtype=float)
    z=z[np.isfinite(z)]
    count=len(z)
    assert n>=count
    pos=int(sum(z>EPS));tie=int(sum(abs(z)<=EPS));neg=int(sum(z<-EPS))
    held=int(sum(z>-5+EPS));at=int(sum(abs(z+5)<=EPS))
    result=dict(eligible=n,n=count,missing=n-count,positive=pos,tie=tie,negative=neg,
                contraction_5=count-held,exact_minus5=at,retain_ge95=held+at,retain_gt95=held,
                median=np.median(z) if count else np.nan)
    if n:result.update(bound_low=held/n,bound_high=(held+n-count)/n)
    if count:
        result.update(share=held/count,
            ci_low=beta.ppf(.025,held,count-held+1) if held else 0,
            ci_high=beta.ppf(.975,held+1,count-held) if held<count else 1)
    return result

def summarize(d):
    # Each displayed cell has at most one country value. The all-dates
    # sensitivity takes the mean change within a country before scoring signs.
    out=[]
    def add(k,g,check,col):
        v=g.groupby('code')[col].mean()
        out.append(dict(outcome=k[0],definition=k[1],stage=k[2],rule=k[3],denom=k[4],check=check,
                        window=col,**quantify(v,g.code.nunique())))
    for key,z in d.groupby(['outcome','definition','stage','rule','denom']):
        g=z[z['first']]
        for col in (TIMES.keys() if key[3]=='main' else ['during','after']):
            add(key,g,'first',col)
        if key[3]!='main':continue
        add(key,g,'first','acceleration')
        if key[4]!='level':continue
        for k in ['abs10','parity','still_low','known_above_cut','known_recovered','roundtrip','pre_growth_5']:
            for col in ['during','after']:add(key,g[g[k]],k,col)
        for col in ['during','after']:
            add(key,z[z.annual],'all_dates',col)
            add(key,z[z.first2000],'since2000',col)
            if key[0]!='private':add(key,g[~g[col+'_flag']],'unflagged',col)
    return pd.DataFrame(out)

def inference(s):
    m=s[s.outcome.isin(MAIN)&s.definition.str.startswith('monthly_')&
        (s.rule=='main')&(s.check=='first')&(s.window=='after')&(s.denom=='level')].copy()
    assert len(m)==9
    m['test_n']=m.n-m.exact_minus5
    m['p']=[binomtest(v,n).pvalue if n>=10 else np.nan for v,n in zip(m.retain_gt95,m.test_n)]
    order=m.p.fillna(1.).sort_values()
    adj=np.minimum(1,np.maximum.accumulate(order.to_numpy()*np.arange(9,0,-1)))
    m.loc[order.index,'holm_reserved']=adj
    m['holm']=m.holm_reserved.where(m.p.notna())
    return m

def match_outcomes(m,a):
    info=['id','outcome','y_p3','after']
    z=a[(a.denom=='level')&a.id.isin(m.id)][info].merge(m,on='id',validate='m:m')
    z=z.merge(a[a.denom=='level'][info].rename(columns={'id':'match_id','y_p3':'other_level','after':'other_growth'}),
        on=['match_id','outcome'],validate='m:1',how='left')
    z['relative_level']=z.y_p3/z.other_level
    z['growth_difference']=z.after-z.other_growth
    return z

def run():
    e=pd.read_csv(HERE/'events.csv')
    m=pd.read_csv(HERE/'matches.csv')
    a=outcomes(e,extract())
    write(a,'outcomes')
    s=summarize(a)
    write(s,'summary')
    tests=inference(s);write(tests,'tests')
    primary=a[(a.rule=='main')&a['first']&(a.denom=='level')]
    write(primary[primary.definition.str.startswith('monthly_')],'main_cases')
    write(primary[primary.pre_growth_5|primary.roundtrip],'retention')
    write(match_outcomes(m,a),'matched_histories')
    print(tests[['outcome','stage','eligible','n','positive','retain_gt95','median','p','holm']].round(3).to_string(index=False))
    v=s[(s.definition.str.startswith('monthly_'))&(s.rule=='main')&(s.check=='first')&(s.window=='during')&(s.denom=='level')]
    print(v[['outcome','stage','eligible','n','positive','retain_gt95','median']].round(3).to_string(index=False))

if __name__=='__main__':run()
