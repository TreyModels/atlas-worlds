from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import false_discovery_control
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
all0=pd.read_csv('joint.csv.gz',low_memory=False)
new=pd.concat([all0,pd.read_csv('weak_did.csv').assign(source_table='weak_did'),pd.read_csv('prebalanced.csv').assign(source_table='prebalanced')],ignore_index=True)
v=new.change_p.fillna(1).to_numpy()
ix=np.argsort(v)
new['total_holm']=np.minimum(1,np.maximum.accumulate(v[ix]*np.arange(len(ix),0,-1)))[np.argsort(ix)]
new['total_by']=false_discovery_control(v,method='by')
new['total_bh']=false_discovery_control(v,method='bh')
new.to_csv('all_comparisons.csv.gz',index=False)
print(len(new),new.change_p.count(),(new.total_holm<.05).sum(),(new.total_by<.05).sum())
print(new.query("total_holm<.05")[['school','outcome','contrast','change','total_holm']])
assert len(new)==39235
assert np.allclose(new.change,new.after-new.prior)
g=pd.read_csv('groups.csv')
g=g.query("rule=='base' and horizon==3 and scope=='all'").copy()
x=pd.read_csv('common.csv.gz')
z=x.query("rule=='base' and horizon==3 and sample=='all'").copy()
for q in [z,x]:
    assert np.allclose(q.change,q.after-q.prior)
    d=q.query('contrast=="interaction"')
    assert np.allclose(d.change,d.both_change-d.school_only_change-d.growth_only_change+d.neither_change)
a=new.query("source_table=='pairs' and outcome in ['formal_share','formal_jobs_log','real_monthly_pay','real_hourly_pay']").copy()
b=new.query("source_table=='jobs_to_school' and horizon==3 and sample=='all' and lead_sample==False and contrast=='school_when_growing' and outcome in ['primary_completion','lower_completion','upper_completion','tertiary_gross']").copy()
w=pd.read_csv('weak_did.csv')
q=pd.read_csv('influence.csv')
v=pd.read_csv('crosscheck.csv')
e=pd.read_csv('persistence.csv')
print('validations',len(g),len(z),len(a),len(b),len(w))
wb=Workbook()
wb.remove(wb.active)
def sheet(name,d,columns,widths):
    f=wb.create_sheet(name)
    f.append(columns)
    for row in d[columns].itertuples(index=False,name=None):
        f.append([None if pd.isna(x) else x for x in row])
    f.freeze_panes='C2'
    f.auto_filter.ref=f.dimensions
    f.sheet_view.showGridLines=False
    for i,width in enumerate(widths,1):f.column_dimensions[get_column_letter(i)].width=width
    for cell in f[1]:
        cell.fill=PatternFill('solid',fgColor='184850')
        cell.font=Font(color='FFFFFF',bold=True)
        cell.alignment=Alignment(wrap_text=True,vertical='center')
    f.row_dimensions[1].height=37
    for row in f.iter_rows(min_row=2):
        for cell in row:
            if isinstance(cell.value,float):cell.number_format='0.000'
    return f
cols=['stage','group','countries','periods','start','income_start_ppp','wage0','farm0','urban0','school_gain','gdp_gain','school_after','gdp_after','job_gain','working_age_gain','job_rate_gain','wage_growth_after','nonfarm_growth_after','farm_growth_after','wage_share_after','farm_share_after','urban_share_after','school_continue','jobs_continue','employment_rate_up']
sheet('Four groups',g,cols,[26,20]+[16]*(len(cols)-2))
cols=['school','outcome','contrast','unit','prior','during','after','change','change_lo','change_hi','change_p','change_holm','both_countries','growth_only_countries','school_only_countries','neither_countries']
sheet('Three-year contrasts',z,cols,[25,28,27,20]+[16]*(len(cols)-4))
cols=['school','outcome','contrast','horizon','method','treated','controls','prior','during','after','change','change_lo','change_hi','total_holm']
sheet('Formal work and pay',a,cols,[25,27,28,13,15]+[16]*(len(cols)-5))
sheet('Jobs to schooling',b,['school','outcome','contrast','prior','during','after','change','change_lo','change_hi','total_holm'],[28,26,27]+[16]*7)
sheet('Economic contraction',w,['school','condition','outcome','horizon','method','lead_sample','treated','controls','prior','during','after','change','change_lo','change_hi','placebo'],[26,20,26,14,14]+[16]*10)
sheet('Persistence',e,['stage','condition','horizon','sample','subset','periods','countries','continued','school_prior','school_gain','school_after','school_growth'],[26,28,13,14,20]+[16]*7)
sheet('Cross checks',v,['outcome','condition','sample','horizon','countries','periods','continued','country_gain','country_continue'],[25,26,15,16]+[16]*5)
sheet('Influence',q,['school','outcome','contrast','method','check','original','change','change_lo','change_hi','placebo'],[25,20,27,15,30]+[16]*5)
sheet('All tests',new,['source_table','school','outcome','contrast','unit','horizon','sample','method','rule','lead_sample','prior','during','after','change','change_lo','change_hi','change_p','total_holm','total_by','placebo'],[20,26,28,30,20,12,14,16,20,17]+[16]*10)
wb.save('MASSMECH-economy.xlsx')
v=load_workbook('MASSMECH-economy.xlsx',read_only=True)
assert v['All tests'].max_row==39236
print('Verified workbook')
