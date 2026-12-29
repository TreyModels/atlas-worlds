"""Build the 217-system extract for the primary accounting exercise.
Source: UNESCO Institute for Statistics, OPRI February 2026 (CC BY-SA 3.0 IGO).
https://download.uis.unesco.org/bdds/202602/OPRI.zip
"""
from pathlib import Path
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key]='1'
import gzip, csv, io, hashlib, argparse
from zipfile import ZipFile
D=Path(__file__).resolve().parent
PLAN='61e96237247806a885d3e7e65a4fb5d179c3514d3fd3f888388f8367bbadb2c8'
SOURCE='7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'
PANEL='d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'
IDS={'20062':'T','21516':'R','SAP.1':'A','20162':'staff','299905':'entry','299932':'duration'}
def check(p,sha):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=sha:raise ValueError('Wrong vintage or changed file: '+p.name)
def prepare(source,panel,out):
    check(D/'PLAN.md',PLAN);check(source,SOURCE);check(panel,PANEL)
    regions={}
    with gzip.open(panel,'rt') as f:
        for r in csv.DictReader(f):
            if r['stage']=='primary':
                assert regions.setdefault(r['code'],r['region'])==r['region']
    assert len(regions)==217 and all(regions.values())
    # One row per system and year. Blank counts retain all available source flags.
    data={(c,y):dict(code=c,year=y,region=regions[c]) for c in sorted(regions) for y in range(1998,2025)}
    with ZipFile(source) as archive:
        with archive.open('OPRI_DATA_NATIONAL.csv') as f:
            rows=csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig'))
            assert next(rows)==['INDICATOR_ID','COUNTRY_ID','YEAR','VALUE','MAGNITUDE','QUALIFIER']
            for ident,c,y,value,m,q in rows:
                if ident not in IDS or c not in regions or not 1998<=int(y)<=2024: continue
                r=data[c,int(y)]
                name=IDS[ident]
                assert name not in r
                r[name]=value;r[name+'_m']=m;r[name+'_q']=q
    fields=['code','year','region']+[name+ext for name in IDS.values() for ext in ('','_m','_q')]
    content=io.StringIO()
    writer=csv.DictWriter(content,fieldnames=fields,lineterminator='\n')
    writer.writeheader();writer.writerows(data.values())
    out.write_bytes(gzip.compress(content.getvalue().encode(),mtime=0))
    print(len(data),'country-years',hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path);p.add_argument('panel',type=Path)
    p.add_argument('--out',type=Path,default=D/'primary.csv.gz')
    args=p.parse_args()
    prepare(args.archive,args.panel,args.out)
