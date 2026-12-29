"""Additional archive coverage only. No use of enrolment levels, shares, or outcome changes."""
import sys, csv,io
from zipfile import ZipFile
from pathlib import Path
from hashlib import sha256
archive, roster = map(Path, sys.argv[1:])
assert sha256(roster.read_bytes()).hexdigest()=='1a08d4652371f7a3c79a54725b79c48429a793e3d88252d170715018ddd8e2ab'
assert sha256(archive.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
with roster.open() as f:
 years={r['iso3']:int(r['preferred_year']) for r in csv.DictReader(f) if r['status']=='VERIFIED'}
assert len(years)==8
series=['ETOIP.1.PR','ETOIP.1.PU','20062','20162','SAP.1']
available=set()
with ZipFile(archive) as z, z.open('OPRI_DATA_NATIONAL.csv') as raw:
 for r in csv.reader(io.TextIOWrapper(raw,encoding='utf-8-sig',newline='')):
  if r and r[0] in series and r[1] in years and r[3].strip() and not r[4] and not r[5]:
   available.add((r[0],r[1],int(r[2])))
print('Rows present with unflagged national entries. Years t-2,t-1,t. No comparisons of levels.')
print('system anchor',*series)
for c,t in years.items():
 print(c,t,*[sum((s,c,u) in available for u in (t-2,t-1,t)) for s in series])
