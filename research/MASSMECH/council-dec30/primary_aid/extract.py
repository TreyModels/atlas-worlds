"""Rebuild the national inputs. Supply crs.csv and the November 2026 OPRI archive."""
import contextlib
import csv
from decimal import Decimal
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys
from zipfile import ZipFile

root=Path(__file__).resolve().parent
assert sha256((root/'support.py').read_bytes()).hexdigest()=='33561193fee892158d80bebdc80c2ac251cfdbe59b90912ca8e06389e1b4d2f8'
assert sha256((root/'PLAN.md').read_bytes()).hexdigest()=='ba1577af08b7885cfa9686f3b0cf121287ca8fdaa0bc769364a1c41583acd9e4'
with contextlib.redirect_stdout(io.StringIO()) as log:
    state=runpy.run_path(str(root/'support.py'))
assert log.getvalue()==(root/'support.txt').read_text()
assert state['rule']=='all_dates'
candidates=sorted(state['ok'])
assert len(candidates)==202 and len({c for c,t in candidates})==47
needed={(c,t+j) for c,t in candidates for j in (0,1)}
aid={}
with open(sys.argv[1],encoding='utf-8-sig',newline='') as stream:
    for r in csv.DictReader(stream):
        if tuple(r[k] for k in ('DONOR','MEASURE','FLOW_TYPE','MODALITY','SECTOR','OBS_STATUS'))!=('ALLD','100','D','_T','11220','A'):continue
        key=r['code'],int(r['year'])
        if key in needed:
            assert key not in aid and (r['UNIT_MEASURE'],r['UNIT_MULT'],r['PRICE_BASE'],r['BASE_PER'])==('USD','6','Q','2024')
            aid[key]=Decimal(r['usd_million_2024'])
            assert aid[key].is_finite()
assert set(aid)==needed
series={'20162':'staff','20062':'pupils','SAP.1':'population'}
offsets={-4:'before0',-1:'before1',2:'after0',5:'after1'}
keys={(c,t+j,k) for c,t in candidates for j in offsets for k in series}
obs={}
with ZipFile(sys.argv[2]) as z,z.open('OPRI_DATA_NATIONAL.csv') as f:
    for k,c,t,x,m,q in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
        if k not in series or not x or m or q:continue
        key=c,int(t),k
        if key in keys:
            assert key not in obs and Decimal(x)>0
            obs[key]=x
assert set(obs)==keys
with (root/'national.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['code','t','aid0','aid1',*[v+'_'+suffix for v in series.values() for suffix in offsets.values()]])
    for c,t in candidates:
        w.writerow([c,t,aid[c,t],aid[c,t+1],*[obs[c,t+j,k] for k in series for j in offsets]])
print('Rebuilt',len(candidates),'candidate dates, before checking payment corrections.')
