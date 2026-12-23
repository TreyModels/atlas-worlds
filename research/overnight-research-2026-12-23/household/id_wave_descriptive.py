import csv
from pathlib import Path
rows=[]
for sex in ('women','men'):
 data={}
 for wave in (2007,2012,2017):
  with open(f'id_{wave}_{sex}_ideal_cells.csv') as f:
   for r in csv.DictReader(f):data[(wave,r['age'],r['residence'],r['education'])]=r
 for age in ('15-19','20-24'):
  for res in ('urban','rural'):
   for edu in ('none_primary','some_secondary_plus'):
    vals=[data[(w,age,res,edu)] for w in (2007,2012,2017)]
    means=[float(x['ideal_mean']) if x['ideal_mean'] else None for x in vals]
    rows.append({'sex':sex,'age':age,'residence':res,'education':edu,'mean_2007':means[0],'mean_2012':means[1],'mean_2017':means[2],'difference_2012_2007':round(means[1]-means[0],3) if all(x is not None for x in means[:2]) else None,'difference_2017_2012':round(means[2]-means[1],3) if all(x is not None for x in means[1:]) else None,'status':'descriptive_repeated_cross_sections_2017_report_discrepancy'})
with open('id_youth_wave_descriptive.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('complete aggregate cells',len(rows),'no temporal inference')
