"""Availability only. Join annual report indicators to design cells using SQLite."""
from pathlib import Path
import csv, sys, io, zipfile, hashlib, time, sqlite3
from decimal import Decimal
from datetime import datetime
timer=time.perf_counter()
print('start',datetime.now().isoformat(),flush=True)
council=Path(sys.argv[1])
archive=Path(sys.argv[2])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
db=sqlite3.connect(':memory:')
db.executescript("""
pragma threads=0;
create table event(c text, t integer, label text, primary key(c,t));
create table report(c text, y integer, stage text, var text, primary key(c,y,stage,var));
create table design(period text, delta integer, primary key(period,delta));
insert into design values ('both',-4),('both',-1),('both',1),('both',4),
                          ('pre_only',-4),('pre_only',-1),('adjacent',-1),('adjacent',1);
create table require(grouping text,var text, primary key(grouping,var));
""")
def csvrows(name):
 with (council/'guarantees'/name).open(newline='') as stream:
  yield from csv.DictReader(stream)
# Use the existing legal audit only, without deriving any direction.
supported={(r['code'],int(r['t'])) for r in csvrows('windows.csv')
           if r['level']=='1T3' and r['common']=='ok' and r['nov_FREE']=='increase'}
events=[(r['code'],int(r['t']),r['other_move']) for r in csvrows('events.csv')
        if r['sample']=='main' and r['level']=='1T3' and r['extension']=='FREE']
assert supported=={(c,t) for c,t,label in events}
db.executemany('insert into event values (?,?,?)',events)
den=db.execute('''select count(*),count(distinct c),sum(label='longer'),sum(label='equal'),sum(label='shorter') from event''').fetchone()
print('original group size, systems, three prior legal categories:',den,flush=True)
assert den==(67,54,39,26,2)
for group,need in [('roll_and_age','PA'),('also_staff','PAT'),('also_private','PAQ'),('all_four','PATQ')]:
 db.executemany('insert into require values (?,?)',[(group,x) for x in need])
keydates=set(db.execute('select c,t+delta from event cross join design'))
ids={}
for stage,roll,teachers in [('1','20062','20162'),('2','20064','20164'),('3','20070','20170'),('5T8','25053','25003')]:
 for var,indicator in zip('PATQ',(roll,'SAP.'+stage,teachers,'ETOIP.'+stage+'.PR')):
  ids[indicator]=(stage,var)
def availability():
 with zipfile.ZipFile(archive) as z:
  with io.TextIOWrapper(z.open('OPRI_DATA_NATIONAL.csv'),encoding='utf-8-sig',newline='') as stream:
   for row in csv.reader(stream):
    if not row or row[0] not in ids: continue
    indicator,c,y,s,m,q=row
    if (c,int(y)) not in keydates or q or not s: continue
    stage,var=ids[indicator]
    value=Decimal(s)
    if var=='Q':
     valid=(not m and 0<=value<=100) or (m=='NIL' and value==0)
    else: valid=not m and value>0
    if valid: yield c,int(y),stage,var
db.executemany('insert into report values (?,?,?,?)',availability())
# A cell qualifies when the exact number of date × indicator matches is present.
# Only presence, never the measured outcome, is retained in the database.
sql="""
with qualified as (
 select d.period,r.stage,b.grouping,e.c,e.t,e.label
 from event e join design d join report r on e.c=r.c and e.t+d.delta=r.y
 join require b on b.var=r.var
 group by d.period,r.stage,b.grouping,e.c,e.t,e.label
 having count(*)=(select count(*) from design where period=d.period)
                 *(select count(*) from require where grouping=b.grouping)
)
select period,stage,grouping,count(*),count(distinct c),sum(label='longer'),
       sum(label='equal'),sum(label='shorter') from qualified
group by period,stage,grouping
"""
actual={r[:3]:r[3:] for r in db.execute(sql)}
expected={}
for line in (council/'implementation'/'coverage.txt').read_text().splitlines():
 parts=line.split()
 if parts[0] in ('both','pre_only','adjacent'):
  period=parts[0]
 else:
  key=(period,*parts[:2])
  assert key not in expected
  expected[key]=tuple(map(int,parts[2:]))
assert len(expected)==48
assert expected==actual,[(k,v,actual.get(k)) for k,v in expected.items() if v!=actual.get(k)]
print('All 48 rows and 240 numeric cells agree.')
for grouping in ['roll_and_age','also_staff']:
 print(grouping,'both',*[actual['both',stage,grouping] for stage in ['1','2','3','5T8']])
print('elapsed seconds %.3f' % (time.perf_counter()-timer), 'CPU seconds %.3f' % time.process_time())
