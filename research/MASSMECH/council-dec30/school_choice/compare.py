"""Read national PISA table cells from Office XML. Python standard library."""
from statistics import NormalDist
from pathlib import Path
import csv,sys,collections,zipfile,hashlib,math
from xml.etree import ElementTree as ET

root=Path(__file__).resolve().parent
workbook=Path(sys.argv[1])
def verify(path,h):assert hashlib.sha256(path.read_bytes()).hexdigest()==h,path
verify(workbook,'a664b8c06cec44722b01426da97a11dbcbfe817056faec1ce0872597462d7b84')
verify(root/'PLAN.md','95c72a5229c763c535418a987bc8442e9ccd0332490ca27ee5f34f378ba6b181')
def save(name,rows):
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(x,'.12g') if isinstance(x,float) else x for k,x in r.items()})
with zipfile.ZipFile(workbook) as z:
    strings=[''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    doc=ET.fromstring(z.read('xl/worksheets/sheet26.xml'))
sheet={}
for c in doc.findall('.//{*}c'):
    x=c.findtext('{*}v')
    if x is not None:
        sheet[c.attrib['r']]=strings[int(x)] if c.get('t')=='s' else float(x)
assert sheet['A1']=='Table II.B1.6.25'
assert 'advantaged and disadvantaged' in sheet['B7']
assert sheet['A48']=='OECD average' and sheet['E48']>0>sheet['T48'] and sheet['AC48']>0
print('OECD orientation check, excluded',*[sheet[k+'48'] for k in ('E','T','AC')])
items={'reputation':('E','F','G'),'cost':('T','U','V'),'attainment':('AC','AD','AE')}
for i,label in zip(items,('reputation','Expenses','achievement')):
    assert label in sheet[items[i][0]+'8']
def label(x):
    return '+' if x>0 else '-' if x<0 else '0'
def clear(x,y):return '+' if x>0 else '-' if y<0 else '?'
def available(x):return type(x)==float and math.isfinite(x)
records=[];use=[]
for n in [*range(11,48),*range(50,94)]:
    country=sheet['A'+str(n)].strip()
    z=dict(row=n,system=country,group='OECD' if n<48 else 'partners',warning=int('*' in country))
    for i,(a,b,c) in items.items():
        x,se,coverage=[sheet.get(j+str(n),'') for j in (a,b,c)]
        assert coverage in ('','†','‡'),coverage
        z[i]=x
        z[i+'_se']=se
        z[i+'_coverage']=coverage
        z[i+'_available']=int(available(x) and available(se) and se>0)
    ok=z['reputation_available'] and z['cost_available']
    z['eligible']=ok
    for count in [2,3]:
        z['unflagged'+str(count)]=int(ok and not z['warning'] and all(z[k+'_available'] and not z[k+'_coverage'] for k in list(items)[:count]))
    records.append(z)
    if ok:use.append(z)
assert len(records)==81 and len(use)==16
save('coverage.csv',records)
out=[];summ=[]
for m in (1,32,48):
    crit=NormalDist().inv_cdf(1-.05/(2*m))
    part=[]
    for r in use:
        v={k:r[k] for k in ('row','system','group','warning','unflagged2','unflagged3')}
        v.update(family=m,critical=crit,point_pair=label(r['reputation'])+label(r['cost']))
        for k in items:
            if (m!=48 and k=='attainment') or not r[k+'_available']:
                x=a=b=None
            else:
                x=r[k]
                margin=crit*r[k+'_se']
                a=x-margin;b=x+margin
            v[k]=x;v[k+'_lower']=a;v[k+'_upper']=b
            v[k+'_sign']=clear(a,b) if x is not None else ''
        v['pair']=v['reputation_sign']+v['cost_sign']
        for k in ('cost','attainment'):
            if v[k]!=None:
                v['relative_'+k]=v['reputation']-v[k]
                a=v['reputation_lower']-v[k+'_upper']
                b=v['reputation_upper']-v[k+'_lower']
                v['relative_'+k+'_lower']=a;v['relative_'+k+'_upper']=b;v['relative_'+k+'_sign']=clear(a,b)
            else:
                for f in ('','_lower','_upper','_sign'):v['relative_'+k+f]=None
        out.append(v);part.append(v)
    for g in ('all','OECD','partners','unflagged'):
        rset=[v for v in part if g=='all' or g==v['group'] or (g=='unflagged' and v['unflagged3' if m==48 else 'unflagged2'])]
        res=dict(family=m,group=g,n=len(rset))
        for typ in ['point_pair','pair']:
            freq=collections.Counter(o[typ] for o in rset)
            for pattern,column in [("+-","expected"),("-+","opposite"),("++","positive"),("--","negative")]:
                res[typ+'_'+column]=freq[pattern]
            res[typ+'_tied_or_open']=sum(x for name,x in freq.items() if '?' in name or '0' in name)
        for k in ('cost','reputation','attainment','relative_cost','relative_attainment'):
            for v,col in [('+','positive'),('-','negative'),('?','open')]:
                res[k+'_'+col]=sum(z[k+'_sign']==v for z in rset) if k.find('attainment')<0 or m==48 else None
        summ.append(res)
        print(m,g,len(rset),res['point_pair_expected'],res['pair_expected'],res['reputation_positive'],res['cost_negative'],res['relative_cost_positive'],res['relative_attainment_positive'],res['relative_attainment_negative'])
    if m>1:
        print('Clear paired signs',*[v['system'] for v in part if v['pair']=='+-'])
save('intervals.csv',out)
save('summary.csv',summ)
