"""Coverage only. No calculation on pupils, shares, staff or populations."""
import csv
import hashlib
import io
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

archive=Path(sys.argv[2])
digest={
    'nov': 'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac',
    'feb': '7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'
}[sys.argv[1]]
assert hashlib.sha256(archive.read_bytes()).hexdigest() == digest
events = [('MWI',1994),('UGA',1997),('KEN',2003),('GHA',2005),('MWI',1991),('GHA',2003),('MWI',1995)]
series = ('ETOIP.1.PR','ETOIP.1.PU','20062','20162','SAP.1')
keys = {(c,str(t+d),i) for c,t in events for d in range(-3,3) for i in series}
reports = {}
origins = defaultdict(set)
with zipfile.ZipFile(archive) as z:
    for name in ('DATA_NATIONAL','METADATA'):
        with z.open('OPRI_'+name+'.csv') as f:
            for r in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
                if not r or r[0] not in series:
                    continue
                k = r[1], r[2], r[0]
                if k not in keys:
                    continue
                if name == 'DATA_NATIONAL':
                    assert k not in reports
                    reports[k] = (bool(r[3].strip()),r[4],r[5])
                elif r[3] == 'Source:Data sources':
                    origins[k].add(r[4])
def status(k):
    if k not in reports: return '-'
    present, mag, qual = reports[k]
    return ('+' if present else 'blank') + mag + qual
print(sys.argv[1],digest)
for c,t in events:
    print(c,t,'offsets -3 -2 -1 0 1 2')
    for i in series:
        dates = [(c,str(t+d),i) for d in range(-3,3)]
        print(i,*(status(k) for k in dates), 'sources [-2,-1,0]', [sorted(origins[k]) for k in dates[1:4]])
