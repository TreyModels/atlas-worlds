"""Fixed saved-output contrasts, with map or paired-seed cluster units."""
from pathlib import Path
import csv
import itertools
import math
import random
import statistics as st
import sys
from stats_helpers import mcse, sign_flip, holm

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
M=ROOT/'research/frontier-atlas/mechanism-tests'
B=ROOT/'macroregions/recurrence-experiments'


def read(path):
    with path.open() as f: return list(csv.DictReader(f))


def write(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


def summarize(groups):
    result=[]
    rng=random.Random(20261224)
    for key,clusters in sorted(groups.items()):
        vals=[st.mean(v) for _,v in sorted(clusters.items())]
        n=len(vals)
        boot=sorted(st.mean(rng.choices(vals,k=n)) for _ in range(2000)) if n>1 else []
        result.append(dict(contrast='|'.join(key),n_clusters=n,mean=st.mean(vals),
            mcse=st.stdev(vals)/math.sqrt(n) if n>1 else '',
            bootstrap_low=boot[49] if boot else '',bootstrap_high=boot[1949] if boot else ''))
    return result


def add(groups,key,cluster,value):
    groups.setdefault(tuple(key),{}).setdefault(cluster,[]).append(float(value))


def initialization():
    groups={}
    for r in read(B/'initialization/paired.csv'):
        for metric in ('delta_largest_km2','delta_states','delta_revenue','delta_assigned_km2'):
            add(groups,[r['region'],r['family'],r['level'],metric],r['map_seed'],r[metric])
    write('initialization-effects.csv',summarize(groups))


def coverage():
    groups={}
    for r in read(M/'coverage/fill-pairs.csv'):
        for metric in ('delta_initial_domain_receipts','delta_endpoint_largest_km2',
                       'delta_mean_largest_km2','delta_formed'):
            add(groups,[r['region'],r['target'],r['fiscal'],metric],r['map_seed'],r[metric])
    write('coverage-effects.csv',summarize(groups))


def route():
    groups={}
    for r in read(M/'route-robustness/paired.csv'):
        for metric in ('delta_unified_years','delta_attempts','delta_wins','delta_available',
                       'delta_final_states','delta_ever_unified'):
            add(groups,[r['region'],r['profile'],r['rule'],metric],r['seed'],r[metric])
    write('route-effects.csv',summarize(groups))


def collapse():
    rows=read(M/'collapse-components/outcomes.csv')
    factors=('coordinated','fast_recovery','preserve_authority')
    groups={}
    for r in rows:
        for factor in factors:
            for metric in ('endpoint_overlap','early_collection'):
                key=(r['region'],r['capacity'],factor,metric,r['seed'])
                groups.setdefault(key,{}).setdefault(r[factor],[]).append(float(r[metric]))
    tests={}
    for key,values in groups.items():
        if set(values) != {'True','False'} or len(values['True']) != len(values['False']):
            raise ValueError('Incomplete factorial cell '+str(key))
        tests.setdefault(key[:-1],[]).append(st.mean(values['True'])-st.mean(values['False']))
    result=[]
    for key,vals in sorted(tests.items()):
        n=len(vals)
        if n>16: raise ValueError('Too many seeds for exact sign flips')
        p=sign_flip(vals)
        result.append(dict(region=key[0],capacity=key[1],factor=key[2],metric=key[3],
            n_seeds=n,mean=st.mean(vals),mcse=st.stdev(vals)/math.sqrt(n),p_sign_flip=p))
    for row,p in zip(result,holm([r['p_sign_flip'] for r in result])):
        row['p_holm']=p
    write('collapse-factorial.csv',result)


if __name__=='__main__':
    {'initialization':initialization,'coverage':coverage,'route':route,'collapse':collapse}[sys.argv[1]]()
