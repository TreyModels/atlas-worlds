"""Match the two printed tables to the analysis output in their fixed order."""
from decimal import Decimal as D
from pathlib import Path
import csv
import re

tables = [line.split('|')[1:-1] for line in Path('README.md').read_text().splitlines()
          if re.match(r'^\| (Morocco|Burkina Faso|Malawi),',line)]
with open('results.csv',newline='') as f:
    scores=list(csv.DictReader(f))
assert len(tables)==len(scores)==10
for line,r in zip(tables,scores):
    assert len(line)==7
    assert line[0].strip().startswith(dict(M='Morocco',B='Burkina Faso',Z='Malawi')[r['id'][0]])
    rounded=[D(n.strip().replace('−','-').replace(',','')) for n in line[1:]]
    expected=[D(r[field]) for field in ('less_vs_control_pp','more_vs_control_pp','conditional_increment_pp','n','p','holm')]
    assert expected==rounded,(line,r)
print('Verified the 60 numerical entries in the two tables.')
