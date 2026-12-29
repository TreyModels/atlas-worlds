"""Verify study 04 dates against the source population calendar. Standard library."""
from pathlib import Path
from decimal import Decimal as D
from collections import Counter,defaultdict
from hashlib import sha256
from zipfile import ZipFile
import csv,io,sys,gzip

root=Path(__file__).resolve().parent
archive,pop,study=map(Path,sys.argv[1:])
def digest(p,h):assert sha256(p.read_bytes()).hexdigest()==h,p
digest(root/'PLAN.md','229b17c9da7ef864f56c16815cdedac7b25a88a6a0b8a288683b2a53ab941dfd')
digest(root/'INPUTS.sha256','520076216124dae4ebfd9be56cf878245cf4ab40e7fb5e106d0e24b210ef0fe1')
for line in (root/'INPUTS.sha256').read_text().splitlines():
    h,p=line.split()
    digest({'OPRI.zip':archive,'january.csv.gz':pop}.get(p,study/p),h)
def read(path):
    with (study/path).open(newline='') as f:yield from csv.DictReader(f)
def save(path,data):
    with (root/path).open('w',newline='') as f:
        w=csv.DictWriter(f,data[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(data)
def integer(v):
    n=D(v)
    assert int(n)==n and n>0
    return int(n)
years=list(range(2000,2020))
levels={1:('299905','299932'),2:('999975','999976'),3:('999977','999978')}
thresholds=[D('0.95'),D('1.0')]
A={(r['code'],int(r['year'])):r for r in read('data/annual.csv')}
C=sorted({c for c,t in A})
P={r['code'] for r in read('data/enrolment.csv') if r['stage']=='primary' and D(r['f1'])<D(r['f0'])}
B={(r['code'],int(r['year'])):D(r['Births'])*1000 for r in read('data/births.csv')}
prior={(r['code'],int(r['stage']),D(r['cut'])):(int(r['born']),int(r['resident'])) for r in read('dates.csv')}
assert len(A)==2200 and len(P)==97 and len(prior)==452
def cohort(c,a,d,k):
    # January t+k corresponds to the last birth year t+k-a-1. Original formula k=1.
    required=range(2000+k-a-d,2019+k-a)
    if any((c,y) not in B for y in required):return None
    return [sum(B[c,y] for y in range(t+k-a-d,t+k-a)) for t in years]
def first(x,q):
    below=[v<q*x[0] for v in x]
    return next((years[i] for i in range(1,19) if below[i] and below[i+1]),2020)
def school(c,s,t):
    row=A[c,t]
    cols=(*levels[s],'SAP.'+str(s))
    if not all(row[x] and D(row[x])>0 for x in cols):return None
    return tuple(integer(row[x]) for x in cols)
frame={};replay=[]
for c in sorted(P):
    for s in levels:
        obs=[school(c,s,t) for t in years]
        if None in obs or len({o[:2] for o in obs})!=1:continue
        a,d=obs[0][:2]
        original=cohort(c,a,d,1)
        assert original is not None
        frame[c,s]=(a,d)
        for q in thresholds:
            old,res=prior[c,s,q]
            replay.append(dict(code=c,stage=s,threshold=q,original_birth=old,original_resident=res,
                               rebuilt_birth=first(original,q),rebuilt_resident=first([o[2] for o in obs],q)))
save('replication.csv',replay)
diff=[r for r in replay if r['original_birth']!=r['rebuilt_birth'] or r['original_resident']!=r['rebuilt_resident']]
print('Original dates compared',len(replay),'disagreements',len(diff))
assert len(replay)==len(prior) and not diff,diff

source=defaultdict(set)
with ZipFile(archive) as z,z.open('OPRI_METADATA.csv') as f:
    for w in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
        if w[0] in ('SAP.1','SAP.2','SAP.3') and w[3]=='Data Status:Data reporting' and '2000'<=w[2]<='2019':
            tag=w[4].partition('POPULATION DATA:')[2].strip()
            if tag:source[w[1],int(w[0][-1]),int(w[2])].add(tag)
un='UN-DESA World Population Prospects 2024'
single={}
with gzip.open(pop,'rt',encoding='utf-8-sig',newline='') as f:
    reader=csv.reader(f)
    header=next(reader)
    assert [header[i] for i in (3,11,12,15,16,19)]==['ISO3_code','Variant','Time','AgeGrpStart','AgeGrpSpan','PopTotal']
    countries=set(C)
    for r in reader:
        if r[3] in countries and r[11]=='Medium' and '1999'<=r[12]<='2020' and r[16]=='1' and r[19]:
            key=(r[3],int(r[12]),int(r[15]))
            assert key not in single
            single[key]=D(r[19])*1000
def chars(K):return '|'.join(map(str,sorted(K))) or 'none'
clocks=[];year_rows=[];accepted={}
names={-1:'prior',0:'nominal',1:'next'}
for c in C:
    for s in levels:
        joint=set(names)
        year_un=0;done=0
        for t in years:
            labels=source[c,s,t]
            a,d,y=school(c,s,t) or (None,None,None)
            row=dict(code=c,stage=s,year=t,source=' | '.join(sorted(labels)),entry=a,duration=d,residents=y)
            fits=set();exact=set()
            for k,name in names.items():
                ages=[single.get((c,t+k,i)) for i in range(a,a+d)] if a else []
                test=sum(ages) if ages and None not in ages else None
                row[name]=test
                if test is not None and abs(test-y)<=d:fits.add(k)
                if test is not None and test==y:exact.add(k)
            done+=int(a is not None and all(row[n] is not None for n in names.values()))
            year_un+=int(labels=={un})
            joint &= fits
            row.update(exact=chars(exact),within_tolerance=chars(fits))
            year_rows.append(row)
        verified=(c,s) in frame and year_un==20 and done==20 and len(joint)==1
        if verified:accepted[c,s]=next(iter(joint))
        clocks.append(dict(code=c,stage=s,original=int((c,s) in frame),complete_years=done,un_years=year_un,
                           offsets=chars(joint),verified=int(verified),verified_offset=accepted.get((c,s))))
save('calendar.csv',year_rows)
save('histories.csv',clocks)
for s in levels:
    counts=[r for r in year_rows if r['stage']==s and r['source']==un and r['entry']]
    print('UN',s,'n',len(counts),'exact',Counter(r['exact'] for r in counts),'within',Counter(r['within_tolerance'] for r in counts))
    print('Eligible histories',sum(t==s for c,t in frame),'verified',Counter(k for (c,t),k in accepted.items() if s==t))
if not accepted:sys.exit(0)

def close(a,b):return int(max(a,b)<2020 and abs(a-b)<=2)
trans=[];sums=[]
for s in levels:
    members=sorted(c for c,i in frame if i==s)
    groups={'verified':[(c,accepted[c,s]) for c in members if (c,s) in accepted]}
    if sum(accepted.get((c,s))==0 for c in members)*2>len(members):
        groups['assume_nominal']=[(c,0) for c in members]
    for name,g in groups.items():
        for q in thresholds:
            block=[]
            for c,k in g:
                a,d=frame[c,s]
                orig=cohort(c,a,d,1)
                changed=cohort(c,a,d,k)
                if changed is None:
                    print('Insufficient calendar support',name,c,s,k)
                    continue
                old,res=prior[c,s,q]
                updated=first(changed,q)
                item=dict(stage=s,sample=name,threshold=q,code=c,offset=k,verified_offset=accepted.get((c,s)),
                          old_base=round(orig[0],3),new_base=round(changed[0],3),resident_base=school(c,s,2000)[2],
                          old=old,new=updated,resident=res,old_close=close(old,res),new_close=close(updated,res))
                block.append(item);trans.append(item)
            if not block:continue
            summary=dict(stage=s,sample=name,threshold=q,n=len(block))
            for phase in ['old','new']:
                hit=[(r[phase]<2020,r['resident']<2020) for r in block]
                for label,pattern in [('both',(True,True)),('birth_only',(True,False)),('resident_only',(False,True)),('neither',(False,False))]:
                    summary[phase+'_'+label]=hit.count(pattern)
                summary[phase+'_births']=sum(a for a,b in hit)
                summary[phase+'_residents']=sum(b for a,b in hit)
                summary[phase+'_close']=sum(r[phase+'_close'] for r in block)
            summary.update(changed=sum(r['old']!=r['new'] for r in block),
                           lost_date=sum(r['old']<2020==r['new'] for r in block),
                           added_date=sum(r['new']<2020==r['old'] for r in block),
                           lost_close=sum(r['old_close']>r['new_close'] for r in block),
                           added_close=sum(r['old_close']<r['new_close'] for r in block))
            sums.append(summary)
save('dates.csv',trans)
save('summary.csv',sums)
for r in sums:print(*r.values())
for r in trans:
    if r['code']=='JAM' and r['threshold']==D('.95'):print('JAM',*r.values())
