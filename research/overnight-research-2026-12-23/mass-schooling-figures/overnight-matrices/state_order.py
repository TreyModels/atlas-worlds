"""Apply Table A5's two-sided named-source threshold brackets to all eight dated state measures."""
from pathlib import Path
import pandas as pd
root = Path(__file__).resolve().parent
bounds = pd.read_csv(root.parent/'funding_provenance.csv').dropna(subset=['last_below','funding'])
dates = pd.read_csv(root.parents[1]/'surplus-actors-dec26/state_dates.csv')
policies = list(dates.columns[3:])
d = bounds.merge(dates.drop(columns='funding'),on=['country','code'],validate='one_to_one')
assert len(d)==18
rows=[]
for c in d.itertuples():
    for p in policies:
        date=getattr(c,p)
        if pd.isna(date): status='undated'
        elif pd.isna(c.named_left) or pd.isna(c.named_right): status='unbounded'
        elif date<=c.named_left: status='before'
        elif date>c.named_right: status='after'
        else: status='in_bracket'
        rows.append(dict(country=c.country,policy=p,date=date,left=c.named_left,right=c.named_right,status=status))
out=pd.DataFrame(rows)
assert out.query("policy=='funding'").status.value_counts().to_dict()==dict(before=10,unbounded=7,in_bracket=1)
out.to_csv(root/'state_order_cells.csv',index=False)
both=out.pivot(index='country',columns='policy',values='status')
common=both.index[both.isin(['before','after','in_bracket']).all(axis=1)]
s=pd.concat([out.assign(sample='original 18'),out[out.country.isin(common)].assign(sample='all policies dated and bounded')])
counts=s.groupby(['sample','policy','status']).size().unstack(fill_value=0)
counts.to_csv(root/'state_order_counts.csv')
print(counts)
