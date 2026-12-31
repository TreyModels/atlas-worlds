from pathlib import Path
import zipfile,io,csv,hashlib
import pandas as pd,numpy as np
out=Path(__file__).resolve().parent
p=Path.home()/'overnight-research-local/astra-inputs/OPRI-202602.zip'
z=zipfile.ZipFile(p)
k=['REPR.1.CP','20062','21516','REPR.1.G1.CP','REPR.1.G2.CP','REPR.2.G1.CP','REPR.2.G2.CP','21500','21502','41933','41934']
labels=[r for r in csv.reader(io.TextIOWrapper(z.open('OPRI_LABEL.csv'),encoding='utf-8-sig')) if r[0] in k]
pd.DataFrame(labels,columns=['indicator','label']).to_csv(out/'labels.csv',index=False)
print(hashlib.sha256(p.read_bytes()).hexdigest())
raw=pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),low_memory=False)
u=raw[raw.INDICATOR_ID.isin(k)]
old=pd.read_csv('matrix-dec31/uis.csv')
keys=['INDICATOR_ID','COUNTRY_ID','YEAR']
test=old.merge(u,on=keys,how='left',validate='1:1')
print('matching archived series',len(test),np.isclose(test.VALUE_x,test.VALUE_y,equal_nan=False).sum())
a=u[u.MAGNITUDE.isna()&u.QUALIFIER.isna()].pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE').sort_index()
a=a.reindex(pd.MultiIndex.from_product([a.index.levels[0],range(1970,2026)],names=['COUNTRY_ID','YEAR']))
rows=[]
for grade,r,n in [('all','REPR.1.CP','21516'),('primary 1','REPR.1.G1.CP','21500'),('primary 2','REPR.1.G2.CP','21502'),('lower 1','REPR.2.G1.CP','41933'),('lower 2','REPR.2.G2.CP','41934')]:
 x=a[n].groupby(level=0)
 z=pd.DataFrame({'rate':a[r],'current':a[n],'next':x.shift(-1),'past':x.shift(1),'total':a['20062']})
 z=z[z.rate.between(.1,100)&(z.current>0)&(z.next>0)&(z.past>0)]
 if grade=='all':z=z[z.total>0]
 for date in ['past','current','next']:
  v=100*z[date]/z.rate
  row=dict(grade=grade,date=date,n=len(z),countries=z.index.get_level_values(0).nunique(),near_integer=(abs(v-v.round())<=.1).sum(),median_distance=abs(v-v.round()).median())
  if grade=='all':
   err=(100*z[date]/z.total-z.rate).abs()
   row.update(match_001=(err<=.001).sum(),median_rate_error=err.median(),match_01=(err<=.01).sum())
  rows.append(row)
d=pd.DataFrame(rows)
d.to_csv(out/'alignment.csv',index=False)
print(d.round(5).to_string(index=False))
