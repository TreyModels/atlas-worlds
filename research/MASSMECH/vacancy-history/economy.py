"""National series in the preceding MASSMECH archive. No survey linkage."""
from pathlib import Path
import hashlib, sys
import numpy as np
import pandas as pd
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else here.parent
p=root/'motor-test/aggregate.csv.gz'
q=root/'surplus-motor/fiscal/annual.csv.gz'
a=pd.read_csv(p,dtype={'stage':str}).query("code=='PHL' and 1993<=year<=2022")
f=pd.read_csv(q).query("code=='PHL' and 1993<=year<=2022").set_index('year')
assert a.groupby('year').size().eq(4).all()
b=a[a.stage=='1'].set_index('year').sort_index()
assert np.allclose(f.income,b.loc[f.index,'income'],equal_nan=True)
c=b[['income','wage_emp','fertility','electricity','govGDP','govpc']].copy()
c['tax_pct']=f.tax_share
c['implied_tax_pc']=c.income*c.tax_pct/100
c['implied_tax_pc_index_1993']=100*c.implied_tax_pc/c.implied_tax_pc.loc[1993]
c['real_gdp_pc_index_1993']=100*c.income/c.income.loc[1993]
c.to_csv(here/'economy.csv',float_format='%.6f')
s=a[['year','stage','roll','private_share','public_share','private','public','age']].copy()
s['private_per100']=s.private*100/s.age
s['public_per100']=s.public*100/s.age
s.sort_values(['year','stage']).to_csv(here/'providers.csv',index=False,float_format='%.6f')
(here/'input_hashes.txt').write_text(''.join(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+str(path.relative_to(root))+'\n' for path in [p,q]))
