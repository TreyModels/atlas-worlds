"""Post hoc check on within-year accounting in alternate OECD currency series.
Source https://sdmx.oecd.org/public/rest/v1/data/OECD.EDU.IMEP,DSD_EAG_UOE_FIN@DF_UOE_FIN_SOURCE,1.0/EXP..ISCED11_1+ISCED11_2_3+ISCED11_5T8.S13+S14+_T+S1D_NON_EDU+S1D_NON_EDU_O+S2.INST_EDU.DIR_EXP.Q+V.XDC?format=csvfile
"""
from pathlib import Path
import csv,gzip,hashlib,io
from collections import defaultdict
D=Path(__file__).resolve().parent
assert hashlib.sha256((D/'currency_check.md').read_bytes()).hexdigest()==(D/'currency_check.sha256').read_text().split()[0]
series=defaultdict(lambda:defaultdict(dict))
for path,h in [(D/'oe_xdc.csv.gz','1d4f76bd302c260eafc867f4cf162b9593b8b4f493c7e2a855f1f006cef6b75b'),
               (D.parent/'accounts/oe_data.csv.gz','21a88e4dae9da627857f63b75a11fc3289211c40d457abe66c588673d1956ccd')]:
    raw=gzip.decompress(path.read_bytes())
    assert hashlib.sha256(raw).hexdigest()==h
    for r in csv.DictReader(io.StringIO(raw.decode('utf8'))):
        if r['OBS_STATUS']!='A' or not r['OBS_VALUE']:continue
        k=r['REF_AREA'],r['TIME_PERIOD'],r['EDUCATION_LEV']
        u=r['PRICE_BASE']+'_'+r['UNIT_MEASURE']
        series[u][k][r['EXP_SOURCE']]=float(r['OBS_VALUE'])*10**int(r['UNIT_MULT'])
out=[]
for total,parts in [('_T',['S13','S1D_NON_EDU','S2']),('S1D_NON_EDU',['S14','S1D_NON_EDU_O'])]:
    errs=defaultdict(dict)
    for unit,values in series.items():
        for k,v in values.items():
            if v.get(total,0)>0 and set(parts)<=set(v):
                errs[unit][k]=abs(1-sum(v[i]for i in parts)/v[total])
    common=set.intersection(*(set(d) for d in errs.values()))
    for unit,d in sorted(errs.items()):
        out.append(dict(total=total,unit=unit,n=len(d),above_1pct=sum(v>.01 for v in d.values()),common_n=len(common),common_above_1pct=sum(d[k]>.01 for k in common)))
with (D/'units.csv').open('w',newline='')as f:
    w=csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader();w.writerows(out)
