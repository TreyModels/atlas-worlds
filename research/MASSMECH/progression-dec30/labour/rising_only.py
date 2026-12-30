import pandas as pd
from local_fit import fit
w=pd.read_csv('status_windows.csv')
rows=[]
for (age,kind,level),s in w.query("horizon==3 and dx>0").groupby(['age','type','level']):
    s=s.copy()
    s['y0']=s.incidence0
    s['dy']=s.incidence1-s.incidence0
    r=fit(s,'adjusted')
    if r:rows.append(dict(age=age,type=kind,level=level,**r))
f=pd.DataFrame(rows)
f.to_csv('rising_only.csv',index=False)
print(f.query("type=='informal' or (age=='Y25-54' and type=='nonemployee') or (age=='YGE15' and type=='self')").round(2).to_string(index=False))
