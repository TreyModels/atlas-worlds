"""Verify numerical inputs on the printed tables of the exact linked editions."""
from pathlib import Path
import csv
from hashlib import sha256
import re
import sys
import pymupdf

root=Path(sys.argv[1])
hashes=dict(re.findall(r'\| (\w+\.pdf) \| ([0-9a-f]{64}) \|',Path('DESIGN.md').read_text()))
assert len(hashes)==4
for name,h in hashes.items():
    assert sha256((root/name).read_bytes()).hexdigest()==h,name

def read(words,x,y,eps=10):
    vals=[t.replace('−','-').rstrip('*').replace(',','')
          for a,b,_,_,t,*_ in words if abs(a-x)<=eps and abs(b-y)<=4]
    assert len(vals)==1,(x,y,vals)
    return vals[0]

# Positions in points from the top left of each PDF page.
mrows={'M1':148,'M2':285,'M3':175,'M4':210}
columns={'B1':(225,[197,224,432,501]), 'B2':(390,[197,224,432,501]),
         'B3':(218,[351,378,406,420]), 'B4':(280,[351,378,406,420]),
         'Z1':(423,[189,217,258,273]), 'Z2':(423,[388,416,457,476])}
total=0
with open('inputs.csv',newline='') as f:
    for r in csv.DictReader(f):
        with pymupdf.open(root/(r['source']+'.pdf')) as doc:
            words=doc[int(r['page'])-1].get_text('words')
        if r['id'] in mrows:
            y=mrows[r['id']]
            values=[read(words,x,y) for x in [184,226,260,296,331,364]]
            names=['less','morocco_mother_minus_father','conditional','morocco_conditional_mother','n','p']
        else:
            x,ys=columns[r['id']]
            values=[read(words,x,y) for y in ys]
            names=['conditional','less','n','p']
        assert values==[r[n] for n in names], (r['id'],values)
        total+=len(names)
assert total==48
print('Verified',total,'source entries plus all four PDF hashes')
