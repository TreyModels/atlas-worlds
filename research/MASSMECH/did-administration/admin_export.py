from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
import numpy as np,pandas as pd,shutil,zipfile,hashlib
root=Path('administration')
d=pd.read_csv(root/'admin_tests.csv')
a=pd.read_csv(root/'country_year.csv.gz')
o=pd.read_csv(root/'survey_jobs.csv.gz')
s=pd.read_csv(root/'signal.csv')
t=pd.read_csv('matched/timing.csv.gz')
t=t.query("stage=='upper_completion' and sample=='lower_middle' and horizon==3 and earlier_sample==True and variant=='matched'").copy()
assert len(d)==1466 and d.change_p.count()==842
assert np.allclose(d.change,d.after-d.prior)
assert (d.holm<.05).sum()==0
assert a.admin_share.notna().sum()==4001
assert a.loc[a.admin_share.notna(),'code'].nunique()==166
assert a.loc[a.clerical_share.notna(),'code'].nunique()==178
assert not a.duplicated(['code','year']).any()
assert not o.duplicated(['code','year','source']).any()
v=pd.read_csv(root/'signal_cases.csv')
assert np.allclose(v.groupby('arm').wt.sum(),1)
assert v['set'].nunique()==107
assert np.allclose((v.wt*(v.upper_completion_after-v.upper_completion_prior)*(2*(v.arm==3)-1)).sum(),s.iloc[0].change)
# Coverage is counted separately for source-specific survey estimates.
r=[]
for source,df,fields in [('ILO modelled',a,['admin_share','clerical_share']),('Survey',o,['admin_share','clerical_share','public_share','advanced_public_share'])]:
    for k in fields:
        q=df.dropna(subset=[k])
        r.append(dict(source=source,measure=k,countries=q.code.nunique(),country_years=q[['code','year']].drop_duplicates().shape[0],records=len(q),first=q.year.min(),last=q.year.max()))
pd.DataFrame(r).to_csv(root/'data_coverage.csv',index=False)
print(pd.DataFrame(r).to_string(index=False))
wb=Workbook()
wb.remove(wb.active)
def tab(name,df,cols,widths):
    w=wb.create_sheet(name)
    w.append(cols)
    for r in df[cols].itertuples(index=False,name=None):w.append([None if pd.isna(x) else x for x in r])
    w.freeze_panes='C2'
    w.sheet_view.showGridLines=False
    w.auto_filter.ref=w.dimensions
    for j,sz in enumerate(widths,1):w.column_dimensions[get_column_letter(j)].width=sz
    for cell in w[1]:
        cell.fill=PatternFill('solid',fgColor='194454')
        cell.font=Font(bold=True,color='FFFFFF')
        cell.alignment=Alignment(wrap_text=True,vertical='center')
    w.row_dimensions[1].height=32
    for row in w.iter_rows(min_row=2):
        for cell in row:
            if isinstance(cell.value,float):cell.number_format='0.000'
tab('Coverage',pd.DataFrame(r),list(r[0]),[21,28,15,16,15,12,12])
fields=['stage','sample','origin','measure','direction','horizon','variant','both_countries','growth_only_countries','sets','prior','during','after','change','change_lo','change_hi','holm']
tab('Jobs and schooling',d,fields,[26,19,15,25,17,13,15]+[15]*10)
tab('Lower-middle signal',s,['variant','sets','both_countries','growth_only_countries','prior','during','after','change','change_lo','change_hi','earlier','income_pre_gap'],[53]+[16]*11)
tab('Alternative shifts',t,['direction','sets','both_countries','growth_only_countries','prior','during','after','change','change_lo','change_hi','earlier','holm'],[45]+[16]*11)
tab('Country years',a,['code','year','class','public_admin_jobs','admin_share','clerical','clerical_share','jobs','education_jobs','gdp_pc','population','admin_rate','clerical_rate','employment_rate','wage_share','farm_share','primary_completion','lower_completion','upper_completion','tertiary_gross'],[12,12,35]+[18]*17)
tab('Survey jobs',o,['code','year','source','workforce','admin','admin_share','workers','clerks','clerical_share','public','employment','public_share','advanced','public_total','advanced_public_share'],[12,12,18]+[16]*12)
tab('Matched cases',v,['code','year','arm','set','wt','school','income','f','w','fc','wc','upper_completion_prior','upper_completion_during','upper_completion_after'],[12,12,12,15]+[18]*10)
wb.save(root/'MASSMECH-administration.xlsx')
assert load_workbook(root/'MASSMECH-administration.xlsx',read_only=True)['Jobs and schooling'].max_row==1467
for f in ['admin.py','weak.py','admin_export.py','match.py','timing.py','econ.py']:shutil.copyfile(f,root/f)
print('verified workbook')
