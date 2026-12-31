"""Read historical regional tables without filling unsupported rows."""
from pathlib import Path
import pandas as pd
import numpy as np
import re
root=Path(__file__).resolve().parent
sources=pd.read_csv(root/'sources.csv').set_index('year')
old=pd.read_csv(root.parent/'china-progression/tables.csv').set_index('year')
stock=pd.read_csv(root.parent/'china-continuation/stocks.csv').set_index('year')
prov=pd.read_csv(root.parent/'china-provinces/moe.csv')
names=set(prov.province)
rows=[]
for file in sorted((root/'tables').glob('*.txt')):
    year,stage=file.stem.split('-')
    year=int(year)
    fieldmap={
        'junior':{'graduates':0,'entrants':1,'roll':2,'female_roll':3,'first_grade':4,'second_grade':5,'third_grade':6,'fourth_grade':7},
        'ordinary':{'graduates':0,'entrants':1,'roll':2,'female_roll':3,'first_grade':4,'second_grade':5,'third_grade':6},
        'vocational':{'graduates':0,'entrants':2,'roll':6,'first_grade':7,'second_grade':8,'third_grade':9,'fourth_grade':10},
        'capacity':{'schools':0,'classes':4,'grade1_classes':5}
    }
    tab=[]
    for line in file.read_text().splitlines():
        cells=line.split('\t')
        if len(cells)<8: continue
        province=''.join(re.findall('[一-龥]',cells[0]))
        if province=='合计':province='总计'
        if province not in names:continue
        n=[int(k.replace(',','')) if k.replace(',','').isdigit() else 0 for k in cells[1:]]
        if n[0]<=0:continue
        rec={'year':year,'stage':stage,'province':province,'source':sources.loc[year,stage]}
        rec.update({k:n[i] for k,i in fieldmap[stage].items()})
        tab.append(rec)
    x=pd.DataFrame(tab)
    assert len(x)==32 and set(x.province)==names,(file,len(x),set(x.province)^names)
    before=x[x.province=='总计'].iloc[0]
    for col in fieldmap[stage]:
        assert before[col]==x[x.province!='总计'][col].sum(),(file,col,before[col],x[x.province!='总计'][col].sum())
    if stage=='ordinary':
        assert before.entrants==old.loc[year,'ordinary_entrants'] and before.roll==stock.loc[year,'ordinary_stock']
        assert before.graduates==stock.loc[year,'ordinary_graduates']
    elif stage=='junior':
        assert before.graduates==old.loc[year,'junior_graduates']
    elif stage=='vocational':
        assert before.entrants==old.loc[year,'vocational_bulletin']-old.loc[year,'technical_entrants']
        assert before.graduates==stock.loc[year,'vocational_graduates']-stock.loc[year,'technical_graduates']
        assert before.roll==stock.loc[year,'vocational_stock']-stock.loc[year,'technical_stock']
    if stage!='capacity':
        cols=['first_grade','second_grade','third_grade']+(['fourth_grade'] if stage!='ordinary' else [])
        assert x[cols].sum(axis=1).eq(x.roll).all(),(file,'grades')
    print(year,stage,'verified')
    rows.extend(tab)
d=pd.DataFrame(rows)
d.to_csv(root/'moe.csv',index=False)
print(d.groupby('year').stage.unique())
