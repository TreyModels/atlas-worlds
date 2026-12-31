from pathlib import Path
import pandas as pd,numpy as np,shutil,zipfile
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
from scipy.stats import false_discovery_control
out=Path('matched')
a=pd.read_csv(out/'contrasts.csv.gz')
t=pd.read_csv(out/'timing.csv.gz')
q=pd.read_csv(out/'shift_frequency.csv')
f=pd.concat([a.assign(table='four and pair'),t.assign(table='timing'),q.assign(table='shift frequency')],ignore_index=True)
p=f.change_p.fillna(1).to_numpy()
order=np.argsort(p)
f['all_holm']=np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))[np.argsort(order)]
f['all_by']=false_discovery_control(p,method='by')
print(len(f),f.change_p.count(),sum(f.all_holm<.05),sum(f.all_by<.05))
assert np.allclose(f.change,f.after-f.prior)
v=f.query("design=='four' and contrast=='interaction'")
assert np.allclose(v.change,v.both_change-v.school_only_change-v.growth_only_change+v.neither_change)
f.to_csv(out/'all_tests.csv.gz',index=False)
d=pd.read_csv(out/'matches.csv.gz',dtype={'arms':str})
assert d.groupby(['stage','sample','horizon','arms','arm']).wt.sum().sub(1).abs().max()<1e-8
e=d.groupby(['stage','sample','horizon','arms','set'])
assert e.income.agg(lambda x:abs(x-x.iloc[0]).max()).max()<40.00001
assert e.school.agg(lambda x:abs(x-x.iloc[0]).max()).max()<10.00001
z=d.query("stage=='upper_completion' and sample=='all' and horizon==3 and design=='four'")
print('four matches',z.groupby('arm').code.unique().to_dict())
g=pd.read_csv(out/'coverage.csv')
ep=pd.read_csv(out/'episodes.csv')
wb=Workbook()
wb.remove(wb.active)
def sheet(name,data,fields,width):
    s=wb.create_sheet(name)
    s.append(fields)
    for row in data[fields].itertuples(index=False,name=None):
        s.append([None if pd.isna(x) else x for x in row])
    s.freeze_panes='C2'
    s.auto_filter.ref=s.dimensions
    s.sheet_view.showGridLines=False
    for i,n in enumerate(width,1):s.column_dimensions[get_column_letter(i)].width=n
    for c in s[1]:
        c.font=Font(bold=True,color='FFFFFF')
        c.fill=PatternFill('solid',fgColor='184550')
        c.alignment=Alignment(wrap_text=True,vertical='center')
    s.row_dimensions[1].height=33
    for c in s.iter_rows(min_row=2):
        for cell in c:
            if isinstance(cell.value,float):cell.number_format='0.000'
    return s
cols=['sample','stage','horizon','direction','variant','sets','both_countries','growth_only_countries','income_gap','school_gap','prior','during','after','change','change_lo','change_hi','earlier','all_holm']
tt=f.query("table=='timing' and earlier_sample==True and variant in ['matched','trend'] and direction!='school first' and sample in ['low','middle','lower_middle','upper_middle','all']")
sheet('Labour first',tt,cols,[18,25,12,38,15]+[16]*13)
cc=['sample','stage','horizon','design','variant','contrast','outcome','sets','min_country','income_gap','school_gap','prior','during','after','change','change_lo','change_hi','earlier','all_holm']
u=f.query("table=='four and pair' and variant=='main' and horizon==3 and sample in ['all','low','middle','lower_middle','upper_middle']")
sheet('Matched groups',u,cc,[19,24,11,14,13,26,24]+[15]*12)
sheet('Overlap',g,list(g.columns),[25,12,17,15,20,12,20,20,14,18])
sheet('Episode order',ep,list(ep.columns),[25,19,16,14,14,24]+[16]*6)
z=f.query("table=='shift frequency' and variant=='levels'")
sheet('Prior shift rates',z,['sample','stage','horizon','outcome','sets','min_country','both_prior','growth_only_prior','both_after','growth_only_after','change','change_lo','change_hi'],[16,24,12,16]+[17]*9)
sheet('Every test',f,['table','sample','stage','horizon','design','variant','direction','contrast','outcome','sets','min_country','prior','during','after','change','change_lo','change_hi','earlier','change_p','all_holm','all_by'],[24,17,24,12,13,22,37,27,24]+[15]*12)
wb.save(out/'MASSMECH-matched.xlsx')
assert load_workbook(out/'MASSMECH-matched.xlsx',read_only=True)['Every test'].max_row==len(f)+1
for name in ['match.py','timing.py','episodes.py','export.py','econ.py']:shutil.copyfile(name,out/name)
print('Verified workbook')
