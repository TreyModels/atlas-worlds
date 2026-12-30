"""ILO working-age population by highest education. Three-year changes.
Compare informal work, formal work, self-employment and nonemployee work
per population and per employed person. No status-by-age-by-education
table in the archived annual release: use a separately labelled residual.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
from local_fit import fit
cache=Path.home()/'overnight-research-local/massmech-ilo'
a=pd.read_csv('age_panel.csv').query("age in ['YGE15','Y25-54']").copy()
st=pd.read_csv(cache/'EMP_TEMP_SEX_STE_EDU_NB_A.csv.gz',low_memory=False)
st=st[(st.sex=='SEX_T')&st.classif2.isin(['EDU_ISCED11_1','EDU_ISCED11_2','EDU_ISCED11_3'])&st.classif1.isin(['STE_AGGREGATE_SLF','STE_AGGREGATE_TOTAL','STE_ICSE93_3','STE_ICSE93_5'])&~st.obs_status.isin(['B','M','I','P','U'])].copy()
st['level']=st.classif2.str[-1].astype(int)
st['status']=st.classif1.map({'STE_AGGREGATE_SLF':'self','STE_AGGREGATE_TOTAL':'total','STE_ICSE93_3':'own','STE_ICSE93_5':'family'})
st['notes']=st[['note_source','note_indicator','note_classif']].fillna('').agg('|'.join,axis=1)
st=st.rename(columns={'ref_area':'iso','time':'year'})
keys=['iso','year','source','level']
st=st.pivot(index=keys,columns='status',values=['obs_value','notes'])
st.columns=[b if a=='obs_value' else b+'note' for a,b in st.columns]
st=st.reset_index()
for col in ['total','self','own','family']:st[col]=pd.to_numeric(st[col])
st['age']='YGE15'
rows=[]
for k in [1,2,3]:
    z=a.copy()
    z['level']=k
    z=z.merge(st,on=keys+['age'],how='left',validate='one_to_one')
    z['x']=z['spread'+str(k)]
    for name in ['pop','emp','paid','informal']:
        z[name]=z[name+'_'+str(k)]
        z[name+'note']=z[name+'note_'+str(k)]
    # Verify the status table covers the same employed population.
    z.loc[~np.isclose(z.total,z.emp,rtol=.001,atol=.005),['self','own','family']]=np.nan
    z['nonemployee']=z.emp-z.paid
    z['formal']=z.emp-z.informal
    z['nonemployeenote']=z.paidnote
    z['formalnote']=z.informalnote
    for name in ['self','own','family','informal','nonemployee','formal','paid']:
        z.loc[(z[name]<-.005)|(z[name]>z.emp+.005),name]=np.nan
        z[name]=z[name].clip(lower=0)
    rows.append(z[keys+['age','x','pop','emp','paid','informal','formal','self','own','family','nonemployee']+[v+'note' for v in ['pop','emp','paid','informal','formal','self','own','family','nonemployee']]])
d=pd.concat(rows)
d=d[(d['pop']>0)&d.emp.between(0,d['pop']+.005)&d.x.notna()]
d.to_csv('status_panel.csv',index=False)
out=[]
windows=[]
for (age,level),g in d.groupby(['age','level']):
    for h in [3,5]:
        z=g.merge(g.assign(year=g.year-h),on=keys+['age'],suffixes=('','_e'))
        z=z[(z.popnote==z.popnote_e)&(z.empnote==z.empnote_e)]
        for name in ['informal','nonemployee','self','own','family']:
            s=z[(z[name+'note']==z[name+'note_e'])].dropna(subset=[name,name+'_e']).copy()
            if not len(s):continue
            s=s[(s.emp>0)&(s.emp_e>0)]
            s['x0']=s.x
            s['dx']=s.x_e-s.x
            s['horizon']=h
            s['type']=name
            s['incidence0']=100*s[name]/s['pop']
            s['incidence1']=100*s[name+'_e']/s.pop_e
            s['share0']=100*s[name]/s.emp
            s['share1']=100*s[name+'_e']/s.emp_e
            s['emp0']=100*s.emp/s['pop']
            s['emp1']=100*s.emp_e/s.pop_e
            s['other0']=s.emp0-s.incidence0
            s['other1']=s.emp1-s.incidence1
            s['paid0']=100*s.paid/s['pop']
            s['paid1']=100*s.paid_e/s.pop_e
            s['formal0']=100*s.formal/s['pop']
            s['formal1']=100*s.formal_e/s.pop_e
            windows.append(s[keys+['age','horizon','type','x0','dx','incidence0','incidence1','share0','share1','emp0','emp1','other0','other1','paid0','paid1','formal0','formal1']])
            for measure in ['incidence','share','emp','other']:
                s['y0']=s[measure+'0']
                s['dy']=s[measure+'1']-s.y0
                for sub,ss in [('all',s),('stable',s[s.dx.abs()<=10]),('no2020',s[(s.year!=2020)&(s.year+h!=2020)])]:
                    r=fit(ss,'adjusted')
                    if r:out.append(dict(age=age,level=level,type=name,horizon=h,measure=measure,sample=sub,**r))
w=pd.concat(windows)
w.to_csv('status_windows.csv',index=False)
f=pd.DataFrame(out)
f.to_csv('status_results.csv',index=False)
print(f.query("horizon==3 and sample=='all' and measure in ['incidence','share'] and type in ['informal','self','nonemployee']").round(2).to_string(index=False))
print(f.query("horizon==3 and sample=='stable' and measure=='incidence' and type in ['informal','self','nonemployee']").round(2).to_string(index=False))
s=d.query("age=='YGE15'").dropna(subset=['self','nonemployee']).copy()
s['diff']=100*(s.self-s.nonemployee)/s['pop']
print('validation',len(s),s.iso.nunique(),s['diff'].abs().quantile([.5,.9,.95,1]).round(3))
print('near equal',s['diff'].abs().lt(.1).mean())
