"""Coverage and source consistency only. No cross-wave arithmetic on applicant shares."""
import argparse, csv, hashlib, io, math, re, sys
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--cache',type=Path,help='Read original workbooks from this local directory. Otherwise download to memory.')
parser.add_argument('--roster',type=Path,help='Archived oecd-source.csv. Otherwise use a pinned Atlas copy.')
parser.add_argument('--out',type=Path,default=ROOT/'results')
p=parser.parse_args()
p.out.mkdir(parents=True,exist_ok=True)
PDF='https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/09/education-at-a-glance-2025-sources-methodologies-and-technical-notes_0050a1ae/fcfaf2d1-en.pdf'
assert hashlib.sha256((ROOT/'PLAN.md').read_bytes()).hexdigest()=='8b4d767efd6b7f4b9e2d9aeabbec1764f3a082b802911a9e06be2837b235ba57'
def read(path,sep=','):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter=sep))
def save(name,rows):
    with (p.out/name).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
refs={r['file']:r for r in read(ROOT/'sources.csv')}
def load(name):
    item=refs[name]
    path=p.roster if name=='oecd-source.csv' else p.cache/name if p.cache else None
    if path: blob=path.read_bytes()
    else:
        for url in [item['url'],item['alternate']]:
            if not url: continue
            try:
                with urlopen(url,timeout=40) as resp: blob=resp.read()
                if hashlib.sha256(blob).hexdigest()==item['sha256']: break
            except OSError as ex:
                print(str(ex),file=sys.stderr)
        else: raise RuntimeError('Restore pinned file '+name)
    if hashlib.sha256(blob).hexdigest()!=item['sha256']: raise ValueError('Hash mismatch '+name)
    return blob
def sheet(blob,index,title):
    with ZipFile(io.BytesIO(blob)) as z:
        named=ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets')[index-1].get('name')
        assert named.replace('\xa0',' ')==title
        strings=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        result={}
        for cell in ET.fromstring(z.read(f'xl/worksheets/sheet{index}.xml')).findall('.//{*}c'):
            v=cell.findtext('{*}v')
            if v:
                result[cell.get('r')]=strings[int(v)].strip() if cell.get('t')=='s' else float(v)
        return result
def row(tab,j,cols):
    return [tab.get(k+str(j),'') for k in cols]
def close(x,y):
    return math.isclose(float(x),float(y),abs_tol=1e-10,rel_tol=0)
def period(x):
    return str(int(x)) if isinstance(x,float) else x
def url(n):
    return refs[n]['url']
a=sheet(load('B4.xls'),1,'Figure B4.a.')
b=sheet(load('D6b.xlsx'),1,'Figure D6.b.')
c=sheet(load('D6c.xlsx'),1,'Figure D6.c.')
bundle=load('2019tables.xlsx')
b2=sheet(bundle,16,'Figure D6.b.')
c2=sheet(bundle,17,'Figure D6.c.')
assert 'Authorities responsible' in sheet(bundle,9,'Table D6.4. (Web only).')['A7']
d=sheet(load('D6.xlsx'),5,'Table D6.4.')
metadata=sheet(load('notes25.xlsx'),24,'Table D.D6.2.')
roster=list(csv.DictReader(io.StringIO(load('oecd-source.csv').decode('utf-8-sig'))))
assert len(roster)==20 and len({r['system'] for r in roster})==20
app={r['system']:int(r['table_row']) for r in roster}
for r in roster:
    j=int(r['table_row'])
    assert d['A'+str(j)]==r['system']
    for i,(val,flag) in enumerate(zip(row(d,j,'CEG'),row(d,j,'DFH')),1):
        raw=r['column'+str(i)]
        assert (close(val,raw) if raw else val=='') and flag==r['flag'+str(i)]
    assert r['year']==('2023' if d.get('B'+str(j))==1 else '2024')
early={}; revision=[]
for j in range(37,50):
    name=a['A'+str(j)].rstrip('1')
    assert b['A'+str(j+6)].rstrip('12')==name
    early[name]=j
    assert row(b,j+6,'ABCD')==row(b2,j+6,'ABCD')
    assert row(a,j,'BCD')==row(b,j+6,'BCD') and all(isinstance(k,float) for k in row(a,j,'BCD'))
    revision.append(dict(system=name,B4a=f'B{j}:D{j}',D6b=f'B{j+6}:D{j+6}',same_cells=3,
        clarification='2017 reference year (A45 and A32)' if name=='Portugal' else 'none'))
assert b['A45']=='Portugal2' and '2017' in b['A32']
# Same-wave denominator check only. The rounded percentage of international
# applicants implies an interval for a single common mixing weight.
intl={}
for j in range(44,60,2):
    assert all(row(c,n,'ABCDE')==row(c2,n,'ABCDE') for n in [j,j+1])
    name,pct=c['A'+str(j)].split(' (')
    if name not in early: continue
    x=row(c,j,'CDE'); y=row(c,j+1,'CDE'); z=row(b,early[name]+6,'BCD')
    w=float(pct.rstrip('%)'))/100
    assert y!=z
    assert all(abs(v-(w*s+(1-w)*t))<=.0005*abs(s-t)+1e-8 for s,t,v in zip(x,y,z))
    intl[name]=f'A{j}:E{j+1}'
assert len(intl)==7
# Within the 2023/24 wave verify the French category labels against the
# national note (PDF page 379). Accepting a proposition is not observed study.
assert all(close(v,100*n/577603) for v,n in zip(row(d,21,'CEG'),[476552,549966-476552,577603-549966]))
assert 'accepted' in d['C7'].lower() and 'international' in d['C5'].lower()
# Australia and Portugal are supplemental, early-only rows. Both lack
# later applicant-status percentages. Preserve all archived systems.
app.update({'Australia':11,'Portugal':39})
notes={metadata['A'+str(i)]:i for i in range(4,56) if 'A'+str(i) in metadata}
judgements=read(ROOT/'judgements.tsv','\t')
assert len(judgements)==len(app) and {r['system'] for r in judgements}==set(app)==set(early)|{r['system'] for r in roster}
criteria=['people','cohort','programmes','fields','providers','international','withdrawals','offers','starts']
out=[]
for review in judgements:
    name=review['system']
    j=app[name]; source_row=notes[name]
    assert d['A'+str(j)]==name
    i=early.get(name)
    old='2017' if name=='Portugal' else '2015/16' if i else ''
    complete=all(isinstance(x,float) for x in row(d,j,'CEG')) and not any(row(d,j,'DFH'))
    if not i or not complete: assert all(review[k]=='-' for k in criteria)
    else: assert all(review[k] in {'Y','N','?'} for k in criteria)
    keep=bool(i and complete and all(review[k]=='Y' for k in criteria))
    entry={'system':name,'archived_roster':int(name not in {'Portugal','Australia'}),'early_school_year':old,
        'B4a_2018':f'A{i}:D{i}' if i else '', 'D6b_2019':f'A{i+6}:D{i+6}' if i else '',
        'D6c_international_check':intl.get(name,''),'late_school_year':period(metadata['C'+str(source_row)]),
        'D6_4_2025':f'A{j}:H{j}','D_D6_2_source':f'A{source_row}:C{source_row}',
        'flags':','.join(v for v in row(d,j,'DFH') if v),'later_three':int(complete),
        'two_numeric_rows':int(bool(i and complete)),'verified':int(keep),
        **{k:review[k] for k in criteria},'reason':review['reason'],'earlier_table':url('B4.xls'),
        'later_table':url('D6.xlsx'),'source_table':url('notes25.xlsx'),
        'country_note':PDF+'#page='+review['PDF_page'] if review['PDF_page'] else ''}
    out.append(entry)
save('inclusion.csv',out)
save('republication.csv',revision)
q=sum(r['verified'] for r in out)
summary=dict(archived=len(roster),complete_later=sum(x['later_three'] for x in out),early=len(early),
             same_name=sum(bool(r['early_school_year']) and r['archived_roster'] for r in out),
             complete_both=sum(x['two_numeric_rows'] for x in out),verified=q,required=6,
             decision='STOP' if q<6 else 'eligible for separate accounting exercise')
save('support.csv',[summary])
print(summary)
