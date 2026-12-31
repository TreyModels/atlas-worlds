"""Age, period and birth-cohort comparisons on the same survey series."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'youth-global'))
from timing import adjust
keys=['code','year','source']
peers=pd.read_csv(root.parent/'youth-graduates'/'peers.csv').code
def inputs():
    age=pd.read_csv(root.parent/'youth-global'/'age_series.csv.gz').set_index(keys)
    age=age[~age.index.get_level_values('code').isin(['USA'])]
    a=pd.read_csv(root.parent/'youth-level'/'observed.csv.gz')
    a=a[a.clean & a.age.isin(['20-24','25-29']) & a.education.isin(['intermediate','advanced']) & a.type.isin(['uy','ey','py']) & a.code.ne('USA')]
    a['name']=a.type.str[0]+'_'+a.education.str[0]+'_'+a.age.str[:2]
    d=a.pivot(index=keys,columns='name',values='value')
    for ed in ['i','a']:
        for group in ['20','25']:
            suffix='_'+ed+'_'+group
            good=(d['p'+suffix]*(1-d['u'+suffix]/100)-d['e'+suffix]).abs()<.05
            d.loc[~good,['p'+suffix,'u'+suffix,'e'+suffix]]=np.nan
    d=d.join(age,how='outer')
    for label,col in [('u','u'),('e','emp'),('p','lf')]:
        for band in ['20','25']:
            d[label+'_t_'+band]=d[col+'_'+band+'_'+str(int(band)+4)]
        d[label+'_older']=d[col+'_adult']
    return d.reset_index()

def cohorts():
    a=inputs()
    b=a.copy()
    b.year-=5
    d=a.merge(b,on=keys,suffixes=('_0','_1'))
    for metric in ['u','e','p']:
        d=d.copy()
        for group in ['t','i','a']:
            name=metric+'_'+group
            d[name+'_early']=d[name+'_20_0']
            d[name+'_late']=d[name+'_25_1']
            d[name+'_change']=d[name+'_late']-d[name+'_early']
            d[name+'_age_gap']=d[name+'_20_0']-d[name+'_25_0']
            d[name+'_age_gap_end']=d[name+'_20_1']-d[name+'_25_1']
            d[name+'_period']=d[name+'_25_1']-d[name+'_25_0']
            d[name+'_adjusted']=d[name+'_change']-(d[metric+'_older_1']-d[metric+'_older_0'])
        for suffix in ['early','late','change','age_gap','age_gap_end','period','adjusted']:
            d[metric+'_diff_'+suffix]=d[metric+'_a_'+suffix]-d[metric+'_i_'+suffix]
    return d

def result(z,scope,metric,group,field):
    name=metric+'_'+group+'_'+field
    y=z.dropna(subset=[name]).groupby(['code','year'])[name].mean().groupby('code').mean()
    if len(y)<5:return None
    v=y.mean()
    se=y.std()/np.sqrt(len(y))
    m=t.ppf(.975,len(y)-1)*se
    return dict(scope=scope,metric=metric,group=group,measure=field,countries=len(y),windows=len(z.dropna(subset=[name])),
        value=v,low=v-m,high=v+m,p=2*t.sf(abs(v/se),len(y)-1),positive=int(y.gt(0).sum()),negative=int(y.lt(0).sum()))
def run():
    d=cohorts()
    fields=['early','late','change','age_gap','age_gap_end','period','adjusted']
    results=[]
    for label,z in [('all',d),('peers',d[d.code.isin(peers)]),('pre2020',d[d.year<=2014]),
                    ('recent',d[d.year>=2015]),('no_overlap',d[d.year.mod(5).eq(0)])]:
        for metric in ['u','e','p']:
            for group in ['t','a','i','diff']:
                names=[metric+'_'+group+'_'+f for f in fields]
                if group!='t':names+=[metric+'_'+g+'_'+f for g in ['a','i'] for f in fields]
                x=z.dropna(subset=names)
                for f in fields:
                    r=result(x,label,metric,group,f)
                    if r:results.append(r)
    out=pd.DataFrame(results)
    for _,v in out.groupby('scope'):
        ix=v[v.measure.isin(['change','adjusted'])].index
        out.loc[ix,'holm']=adjust(v.loc[ix].copy()).holm
    out.to_csv(root/'cohort.csv',index=False,float_format='%.8g')
    d[keys+[c for c in d if c.endswith(('_early','_late','_change','_adjusted','_age_gap','_age_gap_end','_period'))]].to_csv(root/'cohort_windows.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.8g')
    print(out.query("scope=='all' and measure in ['early','late','change','adjusted'] and metric=='u'").round(2).to_string(index=False))
    print(out.query("scope=='all' and measure=='change' and metric in ['p','e']").round(2).to_string(index=False))
if __name__=='__main__':run()
