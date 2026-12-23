"""Exploratory exact sign-flip tests of saved paired simulation contrasts."""
from pathlib import Path
import csv
import itertools
import math
import statistics as st
from stats_helpers import mcse, sign_flip, holm

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
SOURCE=ROOT/'macroregions/recurrence-experiments/collapse/paired.csv'


def main():
    groups={}
    with SOURCE.open() as f:
        for row in csv.DictReader(f):
            for metric in ('delta_endpoint_overlap','delta_collection_ratio'):
                groups.setdefault((row['region'],row['comparison'],metric),{})[row['seed']]=float(row[metric])
    results=[]
    for key, byseed in sorted(groups.items()):
        vals=list(byseed.values())
        if len(vals)>16:
            raise ValueError('Exact enumeration limited to 16 paired histories')
        results.append(dict(zip(('region','comparison','metric'),key)) | dict(
            n=len(vals),mean=st.mean(vals),mcse=mcse(vals),p_sign_flip=sign_flip(vals)))
    for row,p in zip(results,holm([r['p_sign_flip'] for r in results])):
        row['p_holm']=p
    with (OUT/'paired-tests.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]))
        w.writeheader(); w.writerows(results)


if __name__=='__main__':
    main()
