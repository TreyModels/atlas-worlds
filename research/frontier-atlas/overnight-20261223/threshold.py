from pathlib import Path
import csv
import math
import statistics as st

out=Path(__file__).resolve().parent
src=out.parents[2]/'macroregions/recurrence-experiments/measurement/runs.csv'
groups={}
with src.open() as f:
    for row in csv.DictReader(f):
        if float(row['threshold_km2'])!=1000000: continue
        key=(row['region'],row['arm'],row['seed'])
        groups.setdefault(key,{})[(int(row['duration']),float(row['exit_ratio']))]=row
effects={}
for (region,arm,seed),d in groups.items():
    for metric in ('n_losses','n_returns'):
        effects.setdefault((region,arm,metric),[]).append(int(d[10,.8][metric])-int(d[0,1.][metric]))
with (out/'definition-effects.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['region','arm','metric','n_histories','mean_change','mcse'])
    for key,v in sorted(effects.items()):
        w.writerow([*key,len(v),st.mean(v),st.stdev(v)/math.sqrt(len(v)) if len(v)>1 else ''])
