"""Exploratory exact sign-flip tests of saved paired simulation contrasts."""
from pathlib import Path
import csv
import itertools
import math
import statistics as st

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
        observed=abs(st.mean(vals))
        extreme=sum(abs(sum(s*x for s,x in zip(signs,vals))/len(vals)) >= observed-1e-12
                    for signs in itertools.product((-1,1),repeat=len(vals)))
        results.append(dict(zip(('region','comparison','metric'),key)) | dict(
            n=len(vals),mean=st.mean(vals),mcse=st.stdev(vals)/math.sqrt(len(vals)),
            p_sign_flip=extreme/(2**len(vals))))
    # Holm adjustment over the full declared family of region, contrast and metric.
    running=0
    for rank,i in enumerate(sorted(range(len(results)),key=lambda i:results[i]['p_sign_flip'])):
        running=max(running,min(1,(len(results)-rank)*results[i]['p_sign_flip']))
        results[i]['p_holm']=running
    with (OUT/'paired-tests.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]))
        w.writeheader(); w.writerows(results)


if __name__=='__main__':
    main()
