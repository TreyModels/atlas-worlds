from pathlib import Path
import hashlib
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parent
base=root.parent
wide=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
assert hashlib.sha256(wide.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
fields=['iso_code','survey','year','category','sex','wealth','location']
fields+=['comp_'+stage+'_v2_'+field for stage in ['upsec','lowsec'] for field in ['m','no']]
raw=pd.read_csv(wide,encoding='latin1',usecols=fields,low_memory=False)
raw=raw[raw.survey.isin(['DHS','MICS']) & raw.category.isin(['Total','Sex','Location','Wealth'])].copy()
raw=raw.rename(columns={'iso_code':'code','survey':'program'})
raw['group']=raw.sex.fillna(raw.location).fillna(raw.wealth).fillna('Total').str.replace('Quintile ','Q')
raw=raw[raw.group.isin(['Total','Male','Female','Urban','Rural','Q1','Q2','Q3','Q4','Q5'])]
keys=['code','year','program']
w=pd.read_csv(base/'completion/wide.csv').query("program in ['DHS','MICS']").copy()
control=pd.read_csv(base/'youth-global/panel.csv.gz')
official=pd.read_csv(base/'joint/panel.csv.gz').query("edition=='nov' and stage in ['upper','lower']")
observed=pd.read_csv(base/'youth-global/observed.csv.gz')
control=control.merge(observed,on=['code','year'],how='left',validate='1:1').set_index(['code','year'])
regions=control.groupby('code')[['income_group','region']].first()
levels=['upper','lower']
signals=['youth_u','adult_u','youth_excess','youth_unemp_pop','youth_emp','reported_u','gdp_log','men_u','women_u','young']
indexed=control[signals+['source']].to_dict('index')
rows=[]
for stage,prefix in zip(levels,['comp_upsec_v2','comp_lowsec_v2']):
    eligible=raw[raw[prefix+'_m'].between(0,1) & raw[prefix+'_no'].ge(50)]
    q=eligible.pivot(index=keys,columns='group',values=prefix+'_m')*100
    s=w[w.stage.eq(stage)].join(q,on=keys)
    assert np.allclose(s.Total,s.reported)
    years=official[official.stage.eq(stage)].set_index(['code','year'])[['entry','duration']]
    s=s.join(years,on=['code','year'])
    for (code,program),x in s.groupby(['code','program']):
        for a in x.sort_values('year').itertuples():
            for b in x.sort_values('year').itertuples():
                gap=b.year-a.year
                if not 3<=gap<=6:continue
                r={'code':code,'program':program,'stage':stage,'year':a.year,'year1':b.year,'gap':gap,
                   'entry':a.entry,'duration':a.duration,'stable':a.duration==b.duration and a.entry==b.entry and 1<=a.duration<=6,
                   'income':regions.income_group.get(code),'region':regions.region.get(code),
                   'shared':a.shared and b.shared,'agree':a.shared and b.shared and abs(a.reported-a.uis_reported)<.1 and abs(b.reported-b.uis_reported)<.1,
                   'overlap':a.shared and b.shared and a.year>=2004 and b.year>=2004}
                for i,point in enumerate([a,b]):
                    for g in q.columns:r[g+str(i)]=getattr(point,g)
                    for d,suffix in [(3,'fixed3'),(int(a.duration) if r['stable'] else None,'')]:
                        if d is None:continue
                        for shift,tag in [(0,''),(d+2,'prior'),(-d-2,'later')]:
                            years=[point.year-k-j-shift for k in (3,4,5) for j in range(d)]
                            seq=[indexed.get((code,y),{}) for y in years]
                            for signal in signals:
                                if tag and signal not in ['youth_u','gdp_log']:continue
                                r[signal+suffix+tag+str(i)]=np.mean([item.get(signal,np.nan) for item in seq])
                            if not tag and not suffix:
                                sources={item.get('source') for item in seq}
                                r['source'+str(i)]=next(iter(sources)) if len(sources)==1 else None
                                r['first'+str(i)]=min(years)
                                r['last'+str(i)]=max(years)
                    r['youth_usame'+str(i)]=indexed.get((code,point.year),{}).get('youth_u')
                rows.append(r)
                break
data=pd.DataFrame(rows)
data['separate']=data['first1']>data['last0']
data['same_source']=data.source0.notna() & data.source0.eq(data.source1)
data['pre']=data.year1.le(2019)
data.to_csv(root/'pairs.csv',index=False,float_format='%.10g')
for name,mask in [('all',data),('stable',data[data.stable]),('exposure',data.dropna(subset=['youth_u0','youth_u1','gdp_log0','gdp_log1'])),('disjoint',data[data.separate].dropna(subset=['youth_u0','youth_u1','gdp_log0','gdp_log1']))]:
    print(name,mask.groupby(['stage','program']).agg(c=('code','nunique'),n=('code','size')).to_dict())
