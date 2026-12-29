"""Optional rebuild of the derived nearest non-border comparison from the same GeoDist file."""
from models import *
import sys,io,zipfile,hashlib
z=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(z).hexdigest()=='1854825bab1abe7197f6e47295a7ced5f72c83bc95076768f733c4969ed86780'
p=pd.read_excel(io.BytesIO(zipfile.ZipFile(io.BytesIO(z)).read('dist_cepii.xls')),usecols=['iso_o','iso_d','dist','contig'])
roster=pd.read_csv(R/'policy_roster.csv')
eligible=roster[roster.border].set_index('code').region
p=p[p.iso_o.isin(eligible.index)&p.iso_d.isin(eligible.index)&p.iso_o.ne(p.iso_d)]
p=p[p.iso_o.map(eligible)==p.iso_d.map(eligible)]
out=[]
for i,x in p.groupby('iso_o'):
    count=int(x.contig.sum())
    for j in x[x.contig.eq(0)].sort_values(['dist','iso_d']).head(count).iso_d:
        out.append([i,j])
pd.DataFrame(out,columns=['code','nearby']).to_csv(D/'data/nearby.csv',index=False)
