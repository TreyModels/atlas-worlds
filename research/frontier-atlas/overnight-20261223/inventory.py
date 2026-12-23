"""Inventory local derived tables using metadata and row counts only."""
from pathlib import Path
import csv
import hashlib

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
CANON=Path('/Users/treymenefee/code/atlas-of-education')
BASE=ROOT/'macroregions/recurrence-experiments'
ITEMS=[
(BASE/'collapse/paired.csv','simulated paired histories','region/seed/contrast','none','8 seeds per region','usable'),
(BASE/'collapse/outcomes.csv','simulated histories','region/seed/branch','none','8 seeds per branch and region','usable'),
(BASE/'measurement/runs.csv','simulated histories','region/seed/arm/definition','none','24 runs per group','usable'),
(BASE/'measurement/losses.csv','simulated events','loss nested in history','none','correlated within history','usable'),
(BASE/'initialization/recurrence.csv','simulated histories','region/map seed/history seed/definition','none','nested within map','usable'),
(CANON/'research/guangzhou-cfps-recal/reports/moments_crosswalk.csv','published/model crosswalk','moment','not microdata','not independent observations','context'),
(CANON/'research/guangzhou-cfps-recal/outputs/cfps_kept_A.csv','simulated calibrated settings','setting','none','selected settings','usable with selection caveat'),
(CANON/'research/guangzhou-cfps-recal/outputs/cfps_shapley_A.csv','simulated decomposition','setting','none','selected settings','usable with selection caveat'),
(CANON/'research/credential-floor/dhs-evidence/credential_floor_dhs/dhs_table_2_12.csv','published DHS aggregate','quintile','survey estimates only','no PSU or weights in table','descriptive only'),
]
with (OUT/'INVENTORY.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['path','population','unit','weights_clusters','dependence','status','rows','bytes','sha256'])
    for path,pop,unit,design,dep,status in ITEMS:
        with path.open(newline='') as src:
            count=sum(1 for _ in csv.reader(src))-1
        w.writerow([str(path),pop,unit,design,dep,status,count,path.stat().st_size,
                    hashlib.sha256(path.read_bytes()).hexdigest()])
