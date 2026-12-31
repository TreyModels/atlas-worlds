"""Compare direct informal employment measures separately from wage status."""
from pathlib import Path
import sys
import pandas as pd
root=Path(__file__).resolve().parent
raw=Path.home()/'overnight-research-local'/'massmech-ilo'
def collect():
    peers=pd.read_csv(root/'peers.csv')
    rows=[]
    for group,f in [('all','EMP_NIFL_SEX_RT_A'),('20-24','EMP_3IFL_SEX_AGE_RT_A')]:
        a=pd.read_csv(raw/(f+'.csv.gz'),low_memory=False)
        a=a[a.ref_area.isin(peers.code)&a.sex.eq('SEX_T')&a.time.isin([2019,2023])&a.obs_status.isna()]
        if group=='20-24':a=a[a.classif1.eq('AGE_YTHBANDS_Y20-24')]
        a=a.pivot(index=['ref_area','source'],columns='time',values='obs_value').dropna().reset_index()
        a=a.rename(columns={'ref_area':'code',2019:'informal_2019',2023:'informal_2023'})
        a['age']=group
        rows.append(a)
    out=pd.concat(rows,ignore_index=True).merge(peers[['code','during_youth']],on='code')
    out['formal_change']=out.informal_2019-out.informal_2023
    out.to_csv(root/'formal.csv',index=False,float_format='%.8g')
if __name__=='__main__':
    if '--rebuild' in sys.argv:collect()
    a=pd.read_csv(root/'formal.csv')
    print(a.groupby('age').formal_change.agg(['size','median']))
    print(a.groupby('age').formal_change.apply(lambda s:s.gt(0).sum()))
