"""Exact matched directional comparisons. The two level series are never added."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest, t as student
ROOT = Path(__file__).resolve().parent
STAGES = ['primary','secondary','tertiary']
keys = ['code','stage']
def save(df,name):
    df.to_csv(ROOT/(name+'.csv'),index=False,float_format='%.10f')
def windows(annual,duration):
    k=keys+['year']
    d=annual.merge(annual.assign(year=annual.year-duration),on=k,
                   validate='1:1',suffixes=('_0','_1')).rename(columns={'year':'start'})
    d['end']=d.start+duration
    for label,payer in [('government','g'),('household','h')]:
        f=d['real_total_'+payer+'_1']/d['real_total_'+payer+'_0']
        d[label+'_total']=100*(f-1)
        d[label]=100*(f*(d.population_0/d.population_1)-1)
    d['flagged']=d.filter(regex='^flag_').notna().any(axis=1)
    d['balanced']=d.groupby(['code','start']).stage.transform('size')==3
    d['cut']=d.government<0
    d['rise']=d.household>0
    j=d.cut & d.rise
    d['ratio_needed']=(-d.government[j]/d.household[j])
    d['share_needed']=(-d.government[j]/(d.household[j]-d.government[j]))
    d['start_population']=d.population_0
    d['end_population']=d.population_1
    return d[keys+['start','end','government','household','ratio_needed','share_needed',
                   'cut','rise','flagged','balanced','government_total','household_total',
                   'start_population','end_population']].sort_values(keys+['start'])
def ci(up,n):
    return tuple(binomtest(int(up),int(n)).proportion_ci()) if n else (np.nan,np.nan)
def summarize(d,which,denom='resident',severe=False,exact=False):
    result=[]
    for s in STAGES:
        z=d[d.stage.eq(s)].dropna(subset=['government','household'])
        col='_total' if denom=='total' else ''
        g,h=z['government'+col],z['household'+col]
        cut=(g<=-5) if severe else (g<0)
        rise=h>0
        n,k=int(cut.sum()),int((cut&rise).sum())
        lo,hi=ci(k,n) if exact else (np.nan,np.nan)
        result.append(dict(sample=which,stage=s,countries=z.code.nunique(),windows=len(z),
            cut_countries=z.loc[cut,'code'].nunique(),cuts=n,h_up_cut=k,h_flat_cut=int((cut&h.eq(0)).sum()),
            h_down_cut=int((cut&h.lt(0)).sum()),cut_up_fraction=k/n if n else np.nan,lo=lo,hi=hi,
            comparators=len(z)-n,h_up_comparator=int((~cut&rise).sum()),both_up=int((rise&g.gt(0)).sum()),
            median_g_cut=g[cut].median(),median_h_cut=h[cut].median()))
    return result
def exposure(windows):
    e=pd.read_csv(ROOT/'episodes.csv')
    assert len(e)==54 and not e.duplicated(keys).any()
    by=[]
    for tag,a,b in [('after',3,6),('during',0,3),('net',0,6),('separated',4,7)]:
        z=e[['id','code','stage','t','pay_path']].assign(start=e.t+a,end=e.t+b,interval=tag)
        z=z.merge(windows[b-a],on=keys+['start','end'],how='left',validate='1:1')
        if tag!='separated':
            c=[tag+'_'+j for j in ['government','household']]
            z['available_g']=e[c[0]].notna()
            z['available_h']=e[c[1]].notna()
            assert z.government.notna().equals(e[c].notna().all(axis=1))
            valid=z.government.notna()
            assert np.allclose(z.loc[valid,['government','household']],e.loc[valid,c],rtol=0,atol=1e-6)
        by.append(z)
    out=pd.concat(by,ignore_index=True)
    orig=out[(out.interval=='after')&out.government.notna()].copy()
    assert len(orig)==14
    out['paired_main']=out.id.isin(orig.id)
    save(out,'availability')
    orig=orig.sort_values(['stage','code'])
    save(orig,'original')
    rows=summarize(orig,'main',exact=True)
    for x in ['low_all','observed_recovery','above_cutoff','incomplete']:
        rows+=summarize(orig[orig.pay_path.eq(x)],x)
    for x in ['during','net','separated']:
        rows+=summarize(out[out.paired_main&out.interval.eq(x)],x+'_same')
        rows+=summarize(out[out.interval.eq(x)],x+'_all')
    rows+=summarize(orig,'total',denom='total')
    rows+=summarize(orig[orig.flagged.eq(False)],'no_flag')
    rows+=summarize(orig,'cut_5pct',severe=True)
    matched=orig.groupby(['code','start','end']).stage.agg('|'.join).rename('selected_by').reset_index()
    balance=windows[3].query('balanced').merge(matched,on=['code','start','end'],validate='m:1')
    save(balance,'original_dates_three_stages')
    rows+=summarize(balance,'same_dates_all_stages')
    rows+=summarize(balance[balance.selected_by.str.count(r'\|')==2],'same_dates_all_exposed')
    save(pd.DataFrame(rows),'original_summary')
def contrast(panel,kind):
    # Unit weight per country. Panel has single-stage intervals or complete four-date sets.
    out=[]
    for (stage,code),d in panel.groupby(['stage','code']):
        g=d['government'+('_late' if kind=='reverse' else '')]
        h=d['household'+('_late' if kind=='forward' else '')]
        k=g<0
        rates=(h>0).astype(float)
        out.append(dict(stage=stage,code=code,timing=kind,windows=len(d),
            cuts=int(k.sum()),rise_on_cut=int(rates[k].sum()),rise_other=int(rates[~k].sum()),
            diff_pp=100*(rates[k].mean()-rates[~k].mean())))
    return out
def aggregate(c,timing,stage):
    d=c[(c.stage==stage)&(c.timing==timing)]
    a=d.diff_pp.dropna().to_numpy()
    n=len(a)
    m=a.mean() if n else np.nan
    row=dict(stage=stage,timing=timing,possible=len(d),n=n,
             windows=d.loc[d.diff_pp.notna(),'windows'].sum(),diff_pp=m,
             positive=sum(a>0),negative=sum(a<0),
             loo_min=(a.sum()-a.max())/(n-1) if n>1 else np.nan,
             loo_max=(a.sum()-a.min())/(n-1) if n>1 else np.nan,
             se=np.nan,lo95=np.nan,hi95=np.nan,p=np.nan)
    if n>=10 and np.ptp(a)>0:
        se=a.std(ddof=1)/np.sqrt(n)
        r=student.ppf(.975,n-1)*se
        row.update(se=se,lo95=m-r,hi95=m+r,p=2*student.sf(abs(m/se),n-1))
    return row
def broader(w):
    save(w,'windows')
    rows=[]
    for label,x in [('all',w),('balanced',w[w.balanced]),('no_flag',w[~w.flagged]),
                    ('fixed_grid',w[w.start.mod(3)==0]),('cut_5pct',w),('total',w)]:
        rows+=summarize(x,label,denom=label,severe=label=='cut_5pct')
    save(pd.DataFrame(rows),'direction_summary')
    late=w[keys+['start','end','government','household']].copy()
    late.start-=4
    joint=w.merge(late,on=keys+['start'],validate='1:1',suffixes=('','_late'))
    assert joint.end_late.eq(joint.end+4).all()
    c=pd.DataFrame(contrast(w,'simultaneous')+contrast(joint,'forward')+contrast(joint,'reverse'))
    save(c,'country_contrasts')
    res=pd.DataFrame([aggregate(c,t,s) for s in STAGES for t in ['simultaneous','forward','reverse']])
    order=res.p.fillna(1.).sort_values().index
    res.loc[order,'holm']=np.minimum(1,np.maximum.accumulate(
        res.loc[order,'p'].fillna(1.).to_numpy()*np.arange(9,0,-1)))
    save(res,'tests')
    timed=c[c.timing.ne('simultaneous')&c.diff_pp.notna()].copy()
    timed=timed[timed.groupby(keys).timing.transform('size')==2]
    save(pd.DataFrame([aggregate(timed,t,s) for s in STAGES for t in ['forward','reverse']])
         [['stage','timing','n','windows','diff_pp','positive','negative','loo_min','loo_max']],'common_timing')
if __name__=='__main__':
    a=pd.read_csv(ROOT/'matched.csv')
    out={n:windows(a,n) for n in [3,6]}
    exposure(out)
    broader(out[3])
