from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t
from zipfile import ZipFile
root=Path(__file__).resolve().parents[2]
lab=pd.read_csv('../labour/labour_panel.csv')
occ=pd.read_csv('../labour/occupation_panel.csv')
school=pd.read_csv(root/'trajectories/data/panel.csv.gz',usecols=['code','year','stage','ratio','clean']).rename(columns={'code':'iso'})
school=school[school.stage.isin(['lower','upper','tertiary'])].copy()
school['measure']='enrolment'
with ZipFile(Path.home()/'overnight-research-local/comparative-transitions-dec26/sdg202611.zip') as z:
    parts=[x[x.INDICATOR_ID.isin(['CR.1','CR.2','CR.3'])&x.MAGNITUDE.isna()&x.QUALIFIER.isna()] for x in pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)]
cr=pd.concat(parts).rename(columns={'COUNTRY_ID':'iso','YEAR':'year','VALUE':'ratio'})
cr=cr[cr.ratio.between(0,100)].copy()
cr['stage']=cr.INDICATOR_ID.map({'CR.1':'primary','CR.2':'lower','CR.3':'upper'})
cr['measure']='completion'
print('CR',cr.groupby('stage').size().to_dict(),flush=True)
assert not cr.duplicated(['iso','year','stage']).any()
school=pd.concat([school,cr[cr.stage!='primary']],ignore_index=True)
wide=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
d=pd.read_csv(wide,encoding='latin1',usecols=['iso_code','year','survey','category','comp_prim_1524_m','comp_lowsec_1524_m','comp_prim_1524_no','comp_lowsec_1524_no'],low_memory=False)
d=d.query("category=='Total' and comp_prim_1524_no>=250 and comp_prim_1524_no==comp_lowsec_1524_no and comp_prim_1524_m>0 and comp_lowsec_1524_m<=comp_prim_1524_m").copy()
d['ratio']=100*d.comp_lowsec_1524_m/d.comp_prim_1524_m
d=d.rename(columns={'iso_code':'iso'})
d['stage']='lower'
d['measure']='continue_'+d.survey
school=pd.concat([school,d[['iso','year','ratio','measure','stage']].drop_duplicates(['iso','year','measure'],keep=False)],ignore_index=True)
keys=['iso','source','year']
out=[]
for k,stage in enumerate(['lower','upper','tertiary'],1):
    p=lab.copy()
    p['paid']=-p[f'paid_{k}'].where(p[f'paid_{k}'].between(0,100))
    p['pay']=-100*p[f'real_{k}']
    p['expected']=p.pay-100*np.log(-p.paid.where(p.paid<0)/100)
    p=p.merge(occ[occ.level==k][keys+['L34_pop','oldnotes']],on=keys,how='left',validate='one_to_one')
    p['highskill']=-p.L34_pop
    p['oldshare']=100*p[f'pop_{k}']/p.known
    p=p[(p.coverage_error<.005)&(p.unknown<.1)&p.oldshare.notna()]
    p['notes_paid']=p[f'employeenote_{k}'].str.cat(p[f'popnote_{k}'],sep=';')
    p['notes_pay']=p[f'paynote_{k}']
    p['notes_expected']=p.notes_pay.str.cat(p.notes_paid,sep=';')
    p['notes_highskill']=p.oldnotes.str.cat(p[f'popnote_{k}'],sep=';')
    for measure,sc in school[school.stage==stage].groupby('measure'):
        s=p.merge(sc[['iso','year','ratio','clean']],on=['iso','year'],validate='many_to_one')
        for cost in ['paid','pay','expected','highskill']:
            cols=keys+['income_group','ratio',cost,'notes_'+cost,'oldshare','clean']
            x=s[cols].dropna(subset=['ratio',cost,'notes_'+cost]).sort_values(keys)
            for (iso,source,notes),g in x.groupby(['iso','source','notes_'+cost]):
                if len(g)<3:continue
                rows=list(g.itertuples(index=False))
                byyear={r.year:r for r in rows}
                sequences=[('adjacent',a,b,c) for a,b,c in zip(rows,rows[1:],rows[2:])]
                sequences.extend(('fixed3',a,byyear[a.year+3],byyear[a.year+6]) for a in rows if a.year+3 in byyear and a.year+6 in byyear)
                # Prefer the earliest available consecutive endpoints at least
                # two years apart, without skipping eligible longer intervals.
                for a in rows:
                    b=next((r for r in rows if 2<=r.year-a.year<=5),None)
                    if b is None:continue
                    c=next((r for r in rows if 2<=r.year-b.year<=5),None)
                    if c is not None:sequences.append(('spaced',a,b,c))
                # Separate dates: the second interval starts after the first ends.
                for a in rows:
                    b=next((r for r in rows if 2<=r.year-a.year<=5),None)
                    if b is None:continue
                    c=next((r for r in rows if 1<=r.year-b.year<=3),None)
                    if c is None:continue
                    end=next((r for r in rows if 2<=r.year-c.year<=5),None)
                    if end is not None:sequences.append(('separate',a,b,end))
                for calendar,a,b,c in sequences:
                    start=b if calendar!='separate' else next(r for r in rows if 1<=r.year-b.year<=3)
                    u=b.year-a.year
                    v=c.year-start.year
                    if max(u,v)>5:continue
                    out.append(dict(calendar=calendar,iso=iso,source=source,income=a.income_group,stage=stage,measure=measure,cost=cost,first=a.year,middle=b.year,second_start=start.year,last=c.year,u=u,v=v,
                        school_early=(b.ratio-a.ratio)/u,school_late=(c.ratio-start.ratio)/v,
                        cost_early=(getattr(b,cost)-getattr(a,cost))/u,cost_late=(getattr(c,cost)-getattr(start,cost))/v,
                        school_start=a.ratio,cost_start=getattr(a,cost),old_change=max(abs(b.oldshare-a.oldshare),abs(c.oldshare-start.oldshare)),clean=min(a.clean,b.clean,start.clean,c.clean)))
w=pd.DataFrame(out)
w.to_csv('timing_windows.csv',index=False)
print(w.query("cost=='paid'").groupby(['calendar','measure','stage']).agg(n=('iso','size'),countries=('iso','nunique'),low=('income',lambda x:(x=='Low income countries').sum())).to_string())
