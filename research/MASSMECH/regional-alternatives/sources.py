"""Convert the public GeoDist workbook and the WDI archive into a fixed binary network and annual durations."""
from pathlib import Path
import sys,io,zipfile,json,hashlib
import pandas as pd
base=Path(sys.argv[1])
def raw(n,h):
    data=(base/n).read_bytes()
    assert hashlib.sha256(data).hexdigest()==h
    return data
xls=zipfile.ZipFile(io.BytesIO(raw('cepii.zip','1854825bab1abe7197f6e47295a7ced5f72c83bc95076768f733c4969ed86780'))).read('dist_cepii.xls')
x=pd.read_excel(io.BytesIO(xls),usecols=['iso_o','iso_d','contig','comlang_off'])
a=pd.read_csv('data/national.csv.gz',low_memory=False)
country=a.groupby('code').region.first()
roster=sorted(set(country.index)&set(x.iso_o)&set(x.iso_d))
b=x[x.iso_o.isin(roster)&x.iso_d.isin(roster)&(x.iso_o<x.iso_d)].copy()
b=b[b.iso_o.map(country)==b.iso_d.map(country)]
assert not b.duplicated(['iso_o','iso_d']).any() and not b.isna().any().any()
b.to_csv('data/links.csv',index=False)
v=json.loads(raw('years.json','06cfa9ea3c00080179fa8c19076d4c038babd360fc8a8b707e2b6449ff8348b0'))
assert v[0]['pages']==1
q=pd.DataFrame([[r['countryiso3code'],int(r['date']),r['value']] for r in v[1] if r['countryiso3code'] in roster and int(r['date'])>=1998 and r['value'] is not None],columns=['code','year','years']).sort_values(['code','year'])
assert not q.duplicated(['code','year']).any()
q.to_csv('data/duration.csv',index=False)
print(len(roster),len(b),q.code.nunique(),q.groupby('code').size().eq(28).sum(),q.years.min(),q.years.max())
print(q.groupby('code').size().groupby(country).agg(['count',lambda z:sum(z==28)]))
