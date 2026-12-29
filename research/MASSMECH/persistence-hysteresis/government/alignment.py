"""Descriptive check after first summaries. See alignment.md."""
import hashlib
from pathlib import Path
import pandas as pd
D=Path(__file__).resolve().parent
assert hashlib.sha256((D/'alignment.md').read_bytes()).hexdigest()==(D/'alignment.sha256').read_text().split()[0]
e=pd.read_csv(D/'first.csv')
e=e[e.rule=='main']
out=[]
for rows,subset in [('post',['after']),('during_and_post',['during','after','end'])]:
    codes=e[e.stage!='all'].dropna(subset=subset).groupby('code').size()
    a=e[e.code.isin(codes[codes==3].index)]
    for sample,h in [('first',a),('continued',a[a.continued==True]),('recovered',a[a.recovered==True])]:
        for stage in ['primary','secondary','tertiary','all']:
            v=h[h.stage==stage].dropna(subset=subset)
            for k in subset:
                out.append(dict(rows=rows,sample=sample,stage=stage,outcome=k,n=len(v),n_up=(v[k]>0).sum(),
                                n_retained=(v[k]>=-5).sum(),median=v[k].median(),
                                systems=' '.join(sorted(v.code))))
pd.DataFrame(out).to_csv(D/'alignment.csv',index=False,float_format='%.11g')
