"""Load pinned national inputs in memory. No local redistribution of the SDG archive."""
import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
UIS = 'https://download.uis.unesco.org/bdds/202602/SDG.zip'
REV = '3e609ddefc7de3d318f4d0ade20e40c9b410f544'
TRAJ = f'https://raw.githubusercontent.com/TreyModels/atlas-worlds/{REV}/research/MASSMECH/trajectories/data/'
HASH = {
    'SDG.zip': '8f68d5d01e2f3d8cdb20dd5149da126fc21d7915f86a003cf56e88a40e1bfce5',
    'panel.csv.gz': 'd86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f',
    'school_structure.csv.gz': '5a18b89641ee361baf47bca7a2ca80f992885bb4b5d4d7049cf54f6a184e1704',
    'consumption.csv.gz': '257eee94cdfcf90dbe5ac2ac060ab9d8782d0bc74bfa2ff3495b63dfda9a7271'
}
def args():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--archive', type=Path, help='Local copy of UIS February 2026 SDG.zip')
    ap.add_argument('--trajectories', type=Path, default=ROOT.parents[1]/'trajectories'/'data')
    ap.add_argument('--consumption', type=Path, default=ROOT.parent/'consumption'/'data'/'consumption.csv.gz')
    ap.add_argument('--out', type=Path, default=ROOT/'results')
    return ap.parse_args()

def load(name, path, url=None):
    if path is not None and path.is_file():
        data = path.read_bytes()
    elif url and (path is None or name != 'SDG.zip'):
        with urlopen(url,timeout=120) as r:
            data = r.read()
    else:
        raise FileNotFoundError(str(path))
    digest=hashlib.sha256(data).hexdigest()
    if digest!=HASH[name]:
        raise ValueError(f'{name} has changed ({digest}). Restore the pinned vintage.')
    return data

def law(path):
    # Read directly, without the council's intermediate CSV. Do not infer reports
    # from missing rows. Only one marked estimate in these two indicators.
    items={'YEARS.FC.COMP.1T3':'comp','YEARS.FC.FREE.1T3':'free'}
    tables={'comp':{},'free':{}}
    codes={'comp':set(),'free':set()}
    counts={}
    source=load('SDG.zip',path,UIS)
    with ZipFile(io.BytesIO(source)) as z, z.open('SDG_DATA_NATIONAL.csv') as f:
        for line in f:
            if not line.startswith(b'"YEARS.FC.'): continue
            name,c,y,v,m,q=next(csv.reader([line.decode('utf-8')]))
            if name not in items: continue
            item=items[name]
            k=(c,int(y))
            codes[item].add(c)
            if k in tables[item]:
                raise ValueError(('duplicate',name,k))
            valid=(not q and m in ('','NIL') and v.isdigit() and (m!='NIL' or int(v)==0))
            tables[item][k]=int(v) if valid else None
            tag=(item,m,q,valid)
            counts[tag]=counts.get(tag,0)+1
    assert len(tables['comp'])==5894 and len(tables['free'])==4891
    return tables,codes,counts

def csv_rows(blob):
    return csv.DictReader(io.StringIO(gzip.decompress(blob).decode('utf8')))
def auxiliaries(params):
    panel,structure,cons,regions={},{},{},{}
    for name in ('panel.csv.gz','school_structure.csv.gz'):
        data=load(name,params.trajectories/name,TRAJ+name)
        dest=panel if name=='panel.csv.gz' else structure
        for r in csv_rows(data):
            c=r['code']
            key=(c,int(r['year']),r['stage'])
            assert key not in dest
            dest[key]=r
            if dest is panel:
                assert regions.setdefault(c,r['region'])==r['region']
    for r in csv_rows(load('consumption.csv.gz',params.consumption)):
        key=r['code'],int(r['year'])
        assert key not in cons
        cons[key]=r['cons_pc']
    return panel,structure,cons,regions
