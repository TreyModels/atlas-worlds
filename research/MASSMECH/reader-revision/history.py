"""Check date coverage and sequence on archived first spells, for two search starts."""
from argparse import ArgumentParser
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd

out=Path(__file__).resolve().parent
p=ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('--source-chart',type=Path)
args=p.parse_args()
root=args.repo/'research/overnight-research-2026-12-23'
membership=pd.read_csv(root/'global-history-dec26/historical_membership.csv')
if args.source_chart:
    import pymupdf
    records=[]
    with pymupdf.open(args.source_chart) as doc:
        for page in doc:
            words=page.get_text('words',sort=True)
            years=[w for w in words if 100<w[0]<125 and len(w[4])==4 and w[4].isdigit() and 1820<=int(w[4])<=2010]
            for w in years:
                line=sorted((q for q in words if abs(q[1]-w[1])<1),key=lambda q:q[0])
                country=' '.join(q[4] for q in line if q[0]<w[0]-.5)
                for stage,x in [('pri',300),('sec',379),('ter',445)]:
                    token=[q[4] for q in line if abs(q[0]-x)<1]
                    assert len(token)<=1
                    records.append((country,int(w[4]),stage,token[0] if token else 'blank'))
    flags=pd.DataFrame(records,columns=['country','year','stage','source']).merge(membership[['country','code']],on='country',validate='many_to_one')
    assert len(flags)==111*39*3
    flags.to_csv(out/'female-source-labels.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print('Chart SHA256',hashlib.sha256(args.source_chart.read_bytes()).hexdigest())
flags=pd.read_csv(out/'female-source-labels.csv.gz').set_index(['code','year','stage']).source
e=pd.read_csv(root/'education-onset/history/episodes.csv').query('window==15').copy()
stages=['pri','sec','ter']
for stage in stages:
    def count(row):
        if row[stage+'_status']!='dated':return np.nan
        return sum(flags.loc[row.code,int(row[stage+'_year'])+j,stage] not in ['Estab.','blank'] for j in [0,5,10,15])
    e[stage+'_named_cells']=e.apply(count,axis=1)
e['dated_count']=e[[s+'_status' for s in stages]].eq('dated').sum(axis=1)
e['ordered']=(e.pri_year<e.sec_year)&(e.sec_year<e.ter_year)
e.to_csv(out/'historical-starts.csv',index=False)
rows=[]
for year,g in e.groupby('start'):
    print(year,g.dated_count.value_counts().to_dict())
    for rule,named in [('dated',0),('at_least_one_named_per_stage',1),('four_named_per_stage',4)]:
        eligible=g[(g.dated_count==3)&g[[s+'_named_cells' for s in stages]].ge(named).all(axis=1)]
        rows.append(dict(search_start=year,rule=rule,systems=len(eligible),ordered=eligible.ordered.sum()))
print(pd.DataFrame(rows).to_string(index=False))
pd.DataFrame(rows).to_csv(out/'historical-sensitivity.csv',index=False)
