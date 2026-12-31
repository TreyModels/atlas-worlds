"""Run from research/MASSMECH, leaving age-attendance inputs untouched."""
from pathlib import Path
import hashlib, zipfile
import numpy as np
import pandas as pd
from scipy.stats import t
from statsmodels.stats.multitest import multipletests

out=Path(__file__).resolve().parent
root=Path.home()/'overnight-research-local'
source=out.parent/'age-attendance'
history=pd.read_csv(source/'histories.csv.gz').query("stage=='upper' and pause==1").copy()
assert not history.duplicated(['code','t']).any()
assert len(history)==197 and history.main.sum()==112
structure=pd.read_csv('did-economy/structure.csv').set_index(['code','year','stage'])
assert structure.index.is_unique
files={'Feb':root/'astra-inputs/OPRI-202602.zip','Nov':root/'entry-validation/opri-tail','WIDE':root/'upper-secondary-mechanisms-dec26/wide_apr2026.csv'}
hashes={'Feb':Path('trajectories/data/UPSTREAM.sha256').read_text().split()[0],'Nov':'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac','WIDE':'0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'}
for label,f in files.items():
    assert hashes[label]==hashlib.sha256(f.read_bytes()).hexdigest()
keys=[f'{key}.{i}{suffix}' for key,suffix in [('NERT','.CP'),('OFST','.CP'),('SAP','')] for i in [1,2,3]]
keys+=['20070']
keys+=['GER.3','999977','999978','999975','999976','299905','299906']
def read_uis(label):
    with zipfile.ZipFile(files[label]) as z:
        labels=pd.read_csv(z.open('OPRI_LABEL.csv'),dtype=str)
        labels[labels.INDICATOR_ID.isin(keys)].to_csv(out/f'{label}_labels.csv',index=False)
        def select(name):
            data=[]
            for part in pd.read_csv(z.open(name+'.csv'),chunksize=200000,dtype=str,keep_default_na=False):
                data.append(part[part.INDICATOR_ID.isin(keys)&part.YEAR.astype(int).between(1995,2025)])
            return pd.concat(data).rename(columns={'INDICATOR_ID':'item','COUNTRY_ID':'code','YEAR':'year'}).assign(year=lambda x:x.year.astype(int))
        d=select('OPRI_DATA_NATIONAL')
        assert not d.duplicated(['code','year','item']).any()
        v=d.assign(VALUE=pd.to_numeric(d.VALUE)).pivot(index=['code','year'],columns='item',values='VALUE')
        f=d.pivot(index=['code','year'],columns='item',values='QUALIFIER')
        m=select('OPRI_METADATA')
        m=m[m.code.isin(history.code)&m.item.isin(['NERT.3.CP','SAP.3','OFST.3.CP','20070'])]
        m.to_csv(out/f'{label}_metadata.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        return v,f,m
feb,ff,fm=read_uis('Feb')
nov,nf,nm=read_uis('Nov')
print('fields',list(feb.columns))
def at(x,years,v):
    return v.reindex(pd.MultiIndex.from_arrays([x.code,years])).to_numpy()
def series(x,years,v,k):
    return at(x,years,v[k])
def rates(v,j):
    net=v[f'NERT.{j}.CP']
    outside=v[f'OFST.{j}.CP']
    age=v[f'SAP.{j}']
    valid=net.between(0,100)&age.gt(0)&(net+100*outside/age-100).abs().le(.01)
    return net.where(valid), (100-100*outside/age).where(valid)
h=history[['code','t','main','two','unflagged','net0','after_net','after_gross','after_out']].copy()
for label,v,flags in [('Feb',feb,ff),('Nov',nov,nf)]:
    n,o=rates(v,3)
    for k in [0,3]:
        for key in ['999977','999978']:
            h[f'{label}_{key}_{k}']=series(h,h.t+k,v,key)
        for tag,col in [('net',n),('count_rate',o),('outside',v['OFST.3.CP']),('age',v['SAP.3']),('roll',v['20070'])]:
            h[f'{label}_{tag}{k}']=at(h,h.t+k,col)
        for id in ['NERT.3.CP','SAP.3','OFST.3.CP','20070']:
            h[f'{label}_{id}_{k}']=series(h,h.t+k,flags,id)
    for tag in ['net','count_rate','outside','age','roll']:
        h[f'{label}_{tag}_change']=h[f'{label}_{tag}3']-h[f'{label}_{tag}0']
    h[f'{label}_out_per100']=-100*h[f'{label}_outside_change']/h[f'{label}_age0']
    h[f'{label}_gross_change']=100*(h[f'{label}_roll3']/h[f'{label}_age3']-h[f'{label}_roll0']/h[f'{label}_age0'])
m=h[h.main]
assert np.allclose(m.after_net,m.Feb_net_change)
assert np.allclose(m.after_gross,m.Feb_gross_change)
assert np.allclose(m.after_out,m.Feb_out_per100,atol=.02)
h.to_csv(out/'release_checks.csv',index=False)
def summary(z,fields,kind,tag):
    z=z.dropna(subset=fields)
    g=z.groupby('code')[fields].mean()
    if len(g)==0:return
    return dict(kind=kind,group=tag,systems=len(g),windows=len(z),**g.mean().to_dict())
rows=[]
for tag,z in [('main',m),('unflagged',m[m.unflagged]),('all pauses',h),('common',m.dropna(subset=['Nov_net_change','Nov_gross_change'])),('lost',m[m.Nov_net_change.isna()])]:
    for label in ['Feb','Nov']:
        fields=[label+'_'+k for k in ['net_change','gross_change','count_rate_change','out_per100']]
        rows.append(summary(z,fields,'releases',tag+' '+label))
pd.DataFrame([r for r in rows if r]).to_csv(out/'release_means.csv',index=False)
print(pd.DataFrame([r for r in rows if r]).round(3).to_string(index=False))
# Independent survey comparison
cols=['iso_code','survey','year','category','eduout_upsec_m','eduout_upsec_no']
w=pd.read_csv(files['WIDE'],encoding='latin1',usecols=cols)
w=w[(w.category=='Total')&w.eduout_upsec_m.between(0,1)&(w.eduout_upsec_no>=50)].copy()
w=w.rename(columns={'iso_code':'code','eduout_upsec_no':'sample'})
w['year']=w.year.astype(int)
w['attendance']=100*(1-w.eduout_upsec_m)
w=w[['code','year','survey','attendance','sample']]
assert not w.duplicated(['code','year','survey']).any()
w['dhs_mics']=w.survey.isin(['DHS','MICS'])
net,_=rates(feb,3)
def compare(lag):
    g=w.merge(w.assign(year=w.year-lag).drop(columns='dhs_mics'),on=['code','year','survey'],suffixes=('0','1'),validate='1:1')
    g['lag']=lag
    g['net0']=at(g,g.year,net)
    g['net1']=at(g,g.year+lag,net)
    for key in ['999977','999978']:
        g[key]=series(g,g.year,feb,key)
        for k in range(1,lag+1):
            g=g[g[key].eq(series(g,g.year+k,feb,key))]
    g['survey_gain']=g.attendance1-g.attendance0
    g['uis_gain']=g.net1-g.net0
    g['gap']=g.survey_gain-g.uis_gain
    g['absolute_gap']=g.gap.abs()
    g['same_sign']=100*(np.sign(g.survey_gain)==np.sign(g.uis_gain))
    g['survey_positive']=100*(g.survey_gain>0)
    g['uis_positive']=100*(g.uis_gain>0)
    return g.dropna(subset=['net0','net1'])
pairs=pd.concat([compare(i) for i in range(3,7)],ignore_index=True)
pairs.to_csv(out/'survey_pairs.csv',index=False)
matched=[]
for offset in [0,-1,1]:
    q=pairs[pairs.lag==3].copy()
    q['t']=q.year-offset
    q=q.merge(h[['code','t','main','after_net']],on=['code','t'],validate='m:1')
    q['shift']=offset
    q['matched_gap']=q.survey_gain-q.after_net
    matched.append(q)
matches=pd.concat(matched,ignore_index=True)
matches.to_csv(out/'survey_matches.csv',index=False)
stats=[]
for tag,g in [('all dates',pairs),('all dates exactly three',pairs[pairs.lag==3]),('main exact',matches.query('main and shift==0')),('all pause exact',matches.query('shift==0')),('main earlier',matches.query('main and shift==-1')),('main later',matches.query('main and shift==1'))]:
    for kind,z in [('all',g),('DHS/MICS',g[g.dhs_mics]),('other',g[~g.dhs_mics]),('low net',g[g.net0<80]),('high net',g[g.net0>=80])]:
        fields=['net0','survey_gain','uis_gain','gap','absolute_gap','same_sign','survey_positive','uis_positive']
        if 'matched_gap' in z:fields+=['after_net','matched_gap']
        r=summary(z,fields,kind,tag)
        if r:stats.append(r)
pd.DataFrame(stats).to_csv(out/'survey_means.csv',index=False)
print(pd.DataFrame(stats).query("kind in ['all','DHS/MICS']")[['kind','group','systems','windows','net0','survey_gain','uis_gain','same_sign']].round(2).to_string(index=False))
# Matched age groups on identical country years
ages=h[h.main][['code','t','net0']].copy()
for stage,j in [('primary',1),('lower',2),('upper',3)]:
    n,o=rates(feb,j)
    s=structure.xs(stage,level='stage')
    for k in [-3,0,3,6]:
        ages[stage+str(k)]=at(ages,ages.t+k,n)
    for col in ['entry','duration']:
        start=at(ages,ages.t,s[col])
        for k in range(-3,7):
            eq=start==at(ages,ages.t+k,s[col])
            if k<=3:
                ages.loc[~eq,stage+'3']=np.nan
            else:
                ages.loc[~eq,stage+'6']=np.nan
    for label,k,a in [('during',-3,0),('after',0,3),('later',3,6),('cumulative',0,6)]:
        ages[stage+'_'+label]=ages[stage+str(a)]-ages[stage+str(k)]
    ages[stage+'_up']=100*(ages[stage+'_after']>0)
    ages[stage+'_retained']=100*((ages[stage+'_after']>0)&(ages[stage+'_cumulative']>0))
assert np.allclose(ages.upper_after,m.after_net)
for stage in ['primary','lower']:
    for tag in ['during','after','later','cumulative']:
        ages[stage+'_gap_'+tag]=ages['upper_'+tag]-ages[stage+'_'+tag]
    ages[stage+'_shift']=ages[stage+'_gap_after']-ages[stage+'_gap_during']
ages.to_csv(out/'ages.csv',index=False)
sums=[]
for tag,g in [('all',ages),('below 80',ages[ages.net0<80]),('at least 80',ages[ages.net0>=80])]:
    for span in [3,6]:
        names=['primary','lower','upper']
        fields=[f'{n}_{k}' for n in names for k in ['during','after','up']]
        fields+=[n+'_gap_after' for n in names[:-1]]
        if span==6:
            fields+=[f'{n}_{k}' for n in names for k in ['later','cumulative','retained']]
        r=summary(g,fields,tag,span)
        sums.append(r)
        if span==6:
            sel=g.dropna(subset=fields)
            for n in names:
                positive=sel[sel[n+'_after']>0]
                r[n+'_conditional']=positive.groupby('code')[n+'_retained'].mean().mean()
pd.DataFrame(sums).to_csv(out/'age_means.csv',index=False)
print(pd.DataFrame(sums)[['kind','group','systems','windows','primary_after','lower_after','upper_after','primary_cumulative','lower_cumulative','upper_cumulative']].round(2).to_string(index=False))
results=[]
for stage in ['primary','lower']:
    for k in ['gap_after','shift','gap_cumulative']:
        variable=stage+'_'+k
        z=ages.dropna(subset=[variable])
        g=z.groupby('code')[variable].mean()
        ci=t.ppf(.975,len(g)-1)*g.sem()
        results.append(dict(variable=variable,systems=len(g),windows=len(z),estimate=g.mean(),lo=g.mean()-ci,hi=g.mean()+ci,p=2*t.sf(abs(g.mean()/g.sem()),len(g)-1)))
results=pd.DataFrame(results)
results['holm']=multipletests(results.p,method='holm')[1]
results.to_csv(out/'age_tests.csv',index=False)
print(results.round(3).to_string(index=False))
