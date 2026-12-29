"""Run the analytic and independent vertex solutions against public PDFs."""
from pathlib import Path
import subprocess, csv, sys, tempfile

root=Path(__file__).resolve().parent
pdf=Path(sys.argv[1]).resolve()
def index(name,fields):
    with (root/'results'/name).open() as f:
        return {tuple(row[k] for k in fields):row for row in csv.DictReader(f)}

with tempfile.TemporaryDirectory() as out:
    subprocess.run([sys.executable,'-B',str(root/'check.py'),str(pdf),'--out',out],check=True)
    for name in ('summary.csv','pairs.csv','bounds.csv'):
        assert (Path(out)/name).read_bytes()==(root/'results'/name).read_bytes(),name

lines=subprocess.check_output([sys.executable,'-B',str(root.parent/'review'/'finance_on_paid.py'),
        str(pdf/'mozambique.pdf'),str(pdf/'kenya.pdf'),'--detail'],text=True)
pairs=index('pairs.csv',['method','missing_pct','first','second'])
intervals=index('bounds.csv',['method','missing_pct','system'])
assert len(pairs)==546 and len(intervals)==84
for line in lines.splitlines():
    fields=line.split('\t')
    if fields[0] not in ('pair','paid'):continue
    key=(fields[1],str(round(100*float(fields[2]))),fields[3])
    if fields[0]=='pair':
        r=pairs.pop((*key,fields[4]))
        assert r['result']==fields[5].replace('concordant','same'),r
    else:
        r=intervals.pop(key)
        assert max(abs(float(r[name])-float(x)) for name,x in zip(('paid_low','paid_high'),fields[4:]))<5.01e-7
assert not pairs and not intervals
print('All three files reproduced. Vertex check matched 546 pair decisions and 84 paid intervals.')
