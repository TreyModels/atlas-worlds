from pathlib import Path
import csv
from collections import defaultdict
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
groups=defaultdict(lambda:[0,0])
for base in [ROOT/'macroregions/recurrence-experiments',ROOT/'research/frontier-atlas/mechanism-tests',
             ROOT/'research/frontier-atlas/fractured-land-remeasurement/variants/fiscal']:
    for p in base.rglob('*'):
        if p.is_file() and p.suffix.lower() in ('.csv','.json','.npz','.rds','.md') and '__pycache__' not in p.parts:
            key=(str(p.relative_to(ROOT).parent),p.suffix.lower())
            groups[key][0]+=1; groups[key][1]+=p.stat().st_size
with (OUT/'TREE-INVENTORY.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['directory','extension','files','bytes'])
    for key,values in sorted(groups.items()): w.writerow([*key,*values])
