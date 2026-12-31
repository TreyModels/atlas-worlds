from pathlib import Path
import pandas as pd, numpy as np,shutil,zipfile,hashlib
folder=Path('review')
a=pd.read_csv(folder/'review.csv')
b=pd.read_csv(folder/'estimates.csv')
assert len(a)==268 and len(b)==4380
assert a.Estimates.sum()==len(b)
assert a.Intervals.sum()==b.lo.notna().sum()
assert not b.duplicated(['ID','contrast','unit','sample','kind','method']).any()
assert np.allclose((b.post_gap-b.pre_gap).dropna(),b.loc[b.pre_gap.notna(),'did'],atol=1e-5)
assert (b.loc[b.p.notna(),'holm']>=b.p.dropna()-1e-9).all()
d=pd.read_csv(folder/'donor_windows.csv')
assert np.allclose(d.aid_change+d.other_change,d.total_change)
assert ((d.base_aid>=0)&(d.final_aid>=0)).all()
x=pd.read_csv(folder/'staffing.csv')
for _,z in x.groupby(['sample',x.contrast.str.split().str[0]]):
    for k in ['pre_gap','mid_gap','post_gap']:
        assert np.isclose(z.iloc[0][k]-z.iloc[1][k],z.iloc[2][k])
print('Validated',len(a),'questions,',len(b),'estimates,',len(d),'donor periods')
shutil.copyfile('verify268.py',folder/'verify268.py')
files=sorted(folder.iterdir())
(folder/'SHA256SUMS').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n' for f in files if f.is_file() and f.name!='SHA256SUMS'))
with zipfile.ZipFile('/tmp/MASSMECH-review.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(folder.iterdir()):
        if f.is_file():z.write(f,'did-review/'+f.name)
print(Path('/tmp/MASSMECH-review.zip').stat().st_size)
