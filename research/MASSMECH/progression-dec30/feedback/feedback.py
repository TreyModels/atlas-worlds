import pandas as pd,numpy as np
from pathlib import Path
from zipfile import ZipFile
root=Path(__file__).resolve().parents[2]
d=pd.read_csv(root/'trajectories/data/panel.csv.gz',usecols=['code','year','stage','roll','age','staff','clean','income'])
d=d[(d.roll>0)&(d.age>0)].copy()
d['rate']=100*d.roll/d.age
d['density']=100*d.staff/d.age
d['staffcount']=d.staff
d['pupils']=d.roll
d['agecount']=d.age
d['coverage']=d.clean
d.loc[d.staff<=0,'density']=np.nan
with ZipFile(Path.home()/'overnight-research-local/comparative-transitions-dec26/sdg202611.zip') as z:
    codes=[f'CR.{s}{i}' for s in ['', 'MOD.'] for i in [1,2,3]]
    c=pd.concat([x[x.INDICATOR_ID.isin(codes)&x.MAGNITUDE.isna()&x.QUALIFIER.isna()] for x in pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)])
cr=c[c.VALUE.between(0,100)].rename(columns={'COUNTRY_ID':'code','YEAR':'year','VALUE':'completion'})
assert not cr.duplicated(['code','year','INDICATOR_ID']).any()
inc=pd.read_csv(Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv',encoding='latin1',usecols=['iso_code','income_group']).dropna().drop_duplicates().rename(columns={'iso_code':'code'})
d=d.merge(inc,how='left',validate='many_to_one')
rows=[]
for k,stage in enumerate(['lower','upper','tertiary'],1):
 for measure,ind,shift in [('survey',f'CR.{k}',0),('aligned',f'CR.{k}',4),('modelled',f'CR.MOD.{k}',4)]:
    a=cr[cr.INDICATOR_ID==ind][['code','year','completion']].copy()
    a.year-=shift
    s=d[d.stage==stage].merge(a,on=['code','year'],validate='one_to_one')
    for access in ['rate','density']:
        frame=s.dropna(subset=[access]).sort_values('year')
        for iso,g in frame.groupby('code'):
            byyear={r.year:r for r in g.itertuples()}
            dates=list(byyear)
            triples=[]
            if measure!='modelled':
                triples.extend(('survey_dates',a,b,b,c) for a,b,c in zip(dates,dates[1:],dates[2:]) if 2<=b-a<=6 and 2<=c-b<=6)
            for gap in [0,1]:
                triples.extend(('fixed3' if gap==0 else 'separate',a,a+3,a+3+gap,a+6+gap) for a in dates if all(y in byyear for y in [a+3,a+3+gap,a+6+gap]))
            if measure!='modelled':
                for i,a in enumerate(dates):
                    b=next((y for y in dates[i+1:] if 2<=y-a<=6),None)
                    if b is None:continue
                    c=next((y for y in dates if 1<=y-b<=4),None)
                    if c is None:continue
                    e=next((y for y in dates if 2<=y-c<=6),None)
                    if e is not None:triples.append(('disjoint',a,b,c,e))
            for calendar,a,b,c,e in triples:
                A,B,C,D=[byyear[t] for t in [a,b,c,e]]
                row=dict(iso=iso,stage=stage,measure=measure,access=access,calendar=calendar,first=a,middle=b,second_start=c,last=e,u=b-a,v=e-c,income=A.income_group,clean=min(A.clean,B.clean,C.clean,D.clean),income0=A.income,
                      completion0=A.completion,completion2=C.completion,completion3=D.completion,roll2=C.roll,roll3=D.roll,age2=C.age,age3=D.age,access0=getattr(A,access),rate0=A.rate)
                for name in ['completion','rate','density','pupils','agecount','staffcount']:
                    for label,x,y,years in [('early',A,B,b-a),('late',C,D,e-c)]:
                        x0=getattr(x,name)
                        x1=getattr(y,name)
                        row[name+'_'+label]=(100*np.log(x1/x0) if name in ['pupils','agecount','staffcount'] and x0>0 and x1>0 else x1-x0)/years
                rows.append(row)
w=pd.DataFrame(rows)
w.to_csv('feedback_windows.csv',index=False)
print(w.groupby(['measure','access','calendar','stage']).agg(n=('iso','size'),countries=('iso','nunique')).to_string())
