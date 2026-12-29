"""Parse pinned Eurostat aggregates and enumerate report coverage, without scoring changes."""
from pathlib import Path
from hashlib import sha256
from itertools import product
import json,sys
ROOT=Path(__file__).resolve().parent
G=['TOTAL','F01','F09','F0113']
T=['TOTAL','Y_LT25','Y25-29']
def read(path,digest,field):
    raw=Path(path).read_bytes()
    assert sha256(raw).hexdigest()==digest
    r=json.loads(raw)
    assert r['id']==['freq','unit','isced11',field,'sex','geo','time']
    def categories(key):
        idx=r['dimension'][key]['category']['index']
        return sorted(idx,key=idx.get)
    assert categories('freq')==['A'] and categories('sex')==['T'] and categories('unit')==['NR']
    assert categories('isced11')==(['ED5-8'] if field=='iscedf13' else ['ED1'])
    out={}
    for j,(k,c,y) in enumerate(product(*map(categories,[field,'geo','time']))):
        if c.startswith('EU') or int(y)<2015:continue
        out[c,int(y),k]=r['value'].get(str(j)),r['status'].get(str(j),'')
    return out
def get():
    grad=read(sys.argv[1],'392dc9e55f63f2475a2fff80f12a5bead8f985d5a0ee8cf64002b20ec889f840','iscedf13')
    teach=read(sys.argv[2],'1a356a9fa358fdc0cbfbdc4c85cb3df2f23c0015d02ee33887178aa75046cb1b','age')
    codes=sorted(set(c for c,y,k in grad)|set(c for c,y,k in teach))
    return grad,teach,codes
if __name__=='__main__':
    a,b,codes=get()
    for label,dates in [('all six',range(-2,4)),('before and after',[-2,-1,2,3]),('single year',[0])]:
        for flag in [False,True]:
            def ok(cell):
                v,s=cell
                return v is not None and (not s or (flag and s=='d'))
            def choose(c,t):
                return all(ok(a.get((c,t+j,k),(None,''))) for j in ([0] if label=='single year' else [0,1]) for k in G) and all(ok(b.get((c,t+j,k),(None,''))) for j in dates for k in T)
            yes=[(c,t) for c in codes for t in (range(2015,2026) if label=='single year' else range(2017,2023)) if choose(c,t)]
            print(label,'allow d',flag,'complete',len(yes),'systems',len(set(c for c,t in yes)))
