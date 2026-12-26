"""Audit archived sparse-data searches and the separate 20-imputation matrix."""
from pathlib import Path
import json
import subprocess
import pandas as pd
import numpy as np
from zipfile import ZipFile,ZIP_DEFLATED

out=Path(__file__).resolve().parent
raw=Path.home()/'atlas-work-2026-11-23/server_backup/impute_out'
d=json.loads((raw/'matrix_ext.json').read_text())
rows=[]
for family in ['main','placebo']:
    for key,item in d[family].items():
        x,y,trend=key.split('|')
        row=dict(family=family,x=x,y=y,trend=int(trend),draws=len(item['per']))
        for name,fields in [('obs',['b','se','rows','systems']),('imp',['b','se','rows','systems'])]:
            a=item[name]
            for i,col in enumerate(fields):row[name+'_'+col]=a[i] if a else np.nan
        rows.append(row)
frame=pd.DataFrame(rows)
assert len(frame)==1088
frame.to_csv(out/'legacy_observed_imputed.csv',index=False,float_format='%.9g')
def git_data(commit,path):
    return subprocess.check_output(['git','show',commit+':'+path],cwd=out)
with ZipFile(out/'legacy_summaries.zip','w',ZIP_DEFLATED) as dest:
    for name in ['pair_table','bootstrap','transport']:
        p=f'research/records/2026-11-23-corr-battery/data/{name}.csv'
        dest.writestr('battery1/'+name+'.csv',git_data('9363079cb',p))
    p='research/records/2026-11-23-grouping-multiverse-400/results/edge_table400.csv'
    dest.writestr('battery2/edge_table400.csv',git_data('1152cec',p))
    dest.write(Path.home()/'overnight-research-local/historical/grouping_full/fixed_reference_final.csv','corrected/fixed_reference_final.csv')
    for f in raw.glob('*.json'):dest.write(f,'imputation/'+f.name)
