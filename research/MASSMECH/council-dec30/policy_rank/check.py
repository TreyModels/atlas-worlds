"""Verify aggregate results independently of the optimiser. Optional PDF argument."""
import csv
import hashlib
from collections import Counter
from pathlib import Path
import sys

def load(file):
    with open(file,newline='') as f:
        return list(csv.DictReader(f))

m=load('margins.csv')
a=load('scores.csv')
# Independent visual transcription of Table 3.1.1 (a raster, no PDF text).
expected=[(19,11,7),(20,15,2),(16,16,5),(12,20,5),(15,11,11),(11,16,10),(3,21,13)]
assert [tuple(int(r[k]) for k in ('yes','partly','no')) for r in m]==expected
assert all(sum(cell)==37 for cell in expected)
h={int(r['score']):int(r['systems']) for r in a}
assert sum(h.values())==37
assert sum(i*n for i,n in h.items())==sum(2*y+p for y,p,n in expected)==302
if len(sys.argv)>1:
    import pymupdf
    source=Path(sys.argv[1])
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='486cd2d13fdee8d3c672603bde9cf2d2ccc21aa46e8beb6c20eff34c67c20792'
    with pymupdf.open(source) as doc:
        box=pymupdf.Rect(199,159,218,743)
        counts=Counter(int(w[4]) for w in doc[14].get_text('words',clip=box) if w[4].isdigit())
    assert sum(counts.values())==37 and all(counts[i]==n for i,n in h.items())
    print('Verified PDF hash and breadth frequency table.')
assert h[2]==0 and h[1]==1
out=load('results.csv')
assert len(out)==4
for r in out:
    strict=r['rank_rule']=='yes'
    rank=19 if strict else 30
    # All rank-only definite endorsements must have a score of two.
    # A partial rank-only endorsement must have a score of one.
    ceiling=2 if r['evidence']=='margins' else h[2]+(0 if strict else h[1])
    assert int(r['rank_only_min'])==0
    assert int(r['rank_only_max'])==ceiling
    assert int(r['also_other_min'])==rank-ceiling
    assert int(r['also_other_max'])==rank
pairs=load('pairwise.csv')
assert len(pairs)==12
for i,r in enumerate(pairs):
    count=19 if i<6 else 30
    y,p,no=expected[1+i%6]
    assert int(r['both_min'])==max(0,count-no)
    assert int(r['both_max'])==min(y+p,count)
print('Checked 7 margins, 15 score frequencies, 4 rank-only ranges and 12 pairwise ranges.')
