"""OECD and UIS matched amounts. Does not import the primary analysis code."""
from replay import A,STAGES,csvread,eq,key,kw,pos
from collections import Counter,defaultdict
import hashlib,gzip

def original():
    vals={}
    p=A/'oe_data.csv.gz'
    assert hashlib.sha256(gzip.decompress(p.read_bytes())).hexdigest()=='21a88e4dae9da627857f63b75a11fc3289211c40d457abe66c588673d1956ccd'
    for r in csvread(p):
        assert r['MEASURE']=='EXP' and r['EXPENDITURE_TYPE']=='DIR_EXP' and r['EXP_DESTINATION']=='INST_EDU'
        assert r['PRICE_BASE']=='Q' and r['UNIT_MEASURE']=='USD_PPP' and r['BASE_PER']=='2015' and r['UNIT_MULT']=='6'
        stage=dict(zip(['1','2_3','5T8'],STAGES))[r['EDUCATION_LEV'][8:]]
        code=r['REF_AREA'],stage,int(r['TIME_PERIOD']),r['EXP_SOURCE']
        assert code not in vals
        vals[code]=r['OBS_STATUS'],r['OBS_VALUE']
    ledgers={}
    for r in csvread(A/'oecd_input.csv'):
        for field,src in [('g','S13'),('h','S14'),('z','_T'),('private','S1D_NON_EDU'),('other','S1D_NON_EDU_O'),('intl','S2')]:
            flag,val=vals.pop(key(r)+(src,))
            assert flag==r['flag_'+field]
            eq(val or None,r[field])
        ledgers[key(r)]=r
    assert not vals
    print('All 14,130 OECD records checked, including source and status.')
    return ledgers

def resolve(db,kind,c,s,a,b):
    starts,ends=(db.get((c,s,t),{}) for t in (a,b))
    def amounts(name):
        if any(db.get((c,s,t),{}).get('flag_'+name)=='B'for t in range(a+1,b+1)):return None
        if not all(pos(at.get(name))for at in (starts,ends)):return None
        if kind!='uis' and not all(v['flag_'+name]=='A'for v in (starts,ends)):return None
        if kind=='oecd' and not all(pos(v.get('population'))for v in (starts,ends)):return None
        return [float(v[name])*(1 if kind=='uis' else 1e6/float(v['population'])if kind=='oecd'else 1e6)for v in (starts,ends)]
    g,h,z=map(amounts,'ghz')
    out=dict(status='missing',subgrowth=None,totalgrowth=None,offset=None)
    if z:out['total_only_growth']=100*(z[1]/z[0]-1)
    if not (g and h):return out
    total0,total1=(x+y for x,y in zip(g,h))
    diff=g[0]-g[1]
    dh=h[1]-h[0]
    if diff<=1e-10*g[0]:classification='noncut'
    else:
        out['offset']=dh/diff
        classification='none'if dh<=1e-10*h[0]else 'partial' if total1<total0*(1-1e-10)else 'full'
    out.update(g0=g[0],g1=g[1],h0=h[0],h1=h[1],dg=-diff,dh=dh,status=classification,
               subgrowth=100*(total1/total0-1),ggrowth=-100*diff/g[0],hgrowth=100*dh/h[0])
    if z and all(float(v['z'])+1.5>=float(v['g'])+float(v['h'])for v in (starts,ends)):
        out['totalgrowth']=out['total_only_growth']
    return out

def run():
    oe=original()
    uis={key(r):r for r in csvread(A/'uis_input.csv')}
    event={r['id']:(r['code'],r['stage'],int(r['t']))for r in csvread(A/'dates.csv')}
    for prefix in ['uis','oecd','national']:
        db=uis if prefix=='uis'else oe
        for file in ['events','same_dates','panel']:
            rows=csvread(A/(prefix+'_'+file+'.csv'))
            if file=='events':
                assert len(rows)==162 and {(r['id'],r['period'])for r in rows}=={(i,p)for i in event for p in ['after','during','end']}
            elif file=='panel':
                assert set(map(kw,rows))=={(c,s,t) for c,s,t in db if(c,s,t+3)in db}
            else:
                assert set(map(kw,rows))=={(c,s,t+3)for c,_,t in event.values()for s in STAGES}
            ok=set()
            for r in rows:
                c,s,a=kw(r);b=int(r['end'])
                if file=='events':
                    e,f,t=event[r['id']]
                    start,stop={'after':(3,6),'during':(0,3),'end':(0,6)}[r['period']]
                    assert (e,f,t+start,t+stop)==(c,s,a,b)
                else:assert b==a+3
                values=resolve(db,prefix,c,s,a,b)
                assert values['status']==r['status'],(prefix,c,s,a,b,values['status'],r['status'])
                for n,x in values.items():
                    if n!='status' and (n in r or x is not None):eq(x,r.get(n))
                if values['status']!='missing':ok.add((c,s,a))
            if file!='events':
                for r in rows:
                    c,s,a=kw(r)
                    assert str(all((c,l,a)in ok for l in STAGES))==r['balanced']
            print(prefix,file,len(rows),'checked,',len(ok),'unique paired starts.')
if __name__=='__main__':run()
