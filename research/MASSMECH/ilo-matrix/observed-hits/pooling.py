"""How many would clear the fixed cutoff if the between-draw variance were ignored?"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
out=Path(__file__).resolve().parent
a=pd.read_csv(out/'steps.csv')
z=np.arctanh(a.r)
df=np.minimum(a.systems-1,19/np.maximum(a.fmi,1e-100)**2)
se=(np.arctanh(a.hi)-np.arctanh(a.lo))/(2*t.ppf(.975,df))
np.testing.assert_allclose(2*t.sf(abs(z/se),df),a.p,rtol=1e-7,atol=1e-13)
a['se_within_only']=se*np.sqrt(1-a.fmi)
a['p_within_only']=2*t.sf(abs(z/a.se_within_only),a.systems-1)
a['within_only_pass']=a.p_within_only<=.05/339414
a.to_csv(out/'pooling.csv.gz',index=False)
print(a.groupby('step').within_only_pass.sum())
