"""Extract two releases of duration estimates and November primary entrance ages."""
import csv,gzip,io,sys,zipfile
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

nov,feb,panel,opri=map(Path,sys.argv[1:])
for path,digest in zip([nov,feb,panel,opri],[
        'cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea',
        '8f68d5d01e2f3d8cdb20dd5149da126fc21d7915f86a003cf56e88a40e1bfce5',
        'd86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f',
        'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac']):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError('Version mismatch for '+path.name)
with gzip.open(panel,'rt') as f:
    codes=sorted({r['code'] for r in csv.DictReader(f)})
assert len(codes)==217
Path('systems.txt').write_text(''.join(c+'\n' for c in codes))
frame=set(codes)
ids={'YEARS.FC.'+k+'.'+level for k in ['FREE','COMP'] for level in ['1T3','02']}
data={}
sources=defaultdict(set)
for name,path,archive in [('feb',feb,'SDG'),('nov',nov,'SDG'),('age',opri,'OPRI')]:
    with zipfile.ZipFile(path) as z:
        for kind in ('DATA_NATIONAL','METADATA'):
            if name=='age' and kind=='METADATA': continue
            with z.open(archive+'_'+kind+'.csv') as f:
                rows=csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline=''),strict=True)
                header=next(rows)
                for cells in rows:
                    if not cells: continue
                    if cells[0] not in (ids if name!='age' else {'299905'}):continue
                    item,c,t=cells[:3]
                    if c not in frame or not 2000<=int(t)<=2025: continue
                    key=name,c,t,item
                    if kind=='METADATA':
                        if cells[3]=='Source:Data sources':
                            sources[key].add(cells[4].strip())
                        else:
                            assert cells[3:]==['Data Status:Data reporting','NA']
                    else:
                        assert key not in data and len(cells)==6
                        data[key]=cells[3:]
with open('reports.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['edition','code','year','id','value','magnitude','qualifier','source'])
    for key in sorted(data):
        vals=sources[key]
        source=next(iter(vals)) if len(vals)==1 else ('conflict' if vals else '')
        w.writerow([*key,*data[key],source])
