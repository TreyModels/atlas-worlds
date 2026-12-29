"""Descriptive timing checks on WIDE only. No recoded DHS fields or invented CIs."""
import csv
from collections import defaultdict
from hashlib import sha256
import numpy as np
import compare as base

def read():
    for name in ['sequence_protocol','wide/protocol']:
        assert sha256((base.ROOT/(name+'.md')).read_bytes()).hexdigest()==(base.ROOT/(name+'.sha256')).read_text().split()[0]
    records=defaultdict(lambda:defaultdict(dict))
    names={}
    with (base.ROOT/'wide/cells.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            iso=r['iso3']
            if iso==base.DISCOVERY:continue
            metric=r['metric']
            if metric not in ('primary','secondary','higher'):continue
            try:
                count=float(r['minimum_count'])
                values={k:float(r[k]) for k in ['top','bottom','gap']}
            except ValueError:continue
            if not(count>=50) or not np.isfinite(list(values.values())).all():continue
            assert 0<=values['top']<=100.00001 and 0<=values['bottom']<=100.00001
            assert abs(values['top']-values['bottom']-values['gap']) < .00001
            names[iso]=r['country']
            group=records[iso,'mixed'][(int(r['year']),r['survey'])]
            assert metric not in group
            values['se']=np.nan
            group[metric]=values
    return names,records

def main():
    base.check_protocol()
    names,records=read()
    rows,_=base.comparisons(names,records,['mixed'])
    modes=['endpoints','consecutive','forward','reverse','forward_disjoint','reverse_disjoint']
    keep=[r for r in rows if r['analysis'] in modes]
    drop=['_se','_lo95','_hi95','_lo_joint','_hi_joint']
    base.write('sequence_windows.csv',[{k:v for k,v in r.items() if k!='joint' and not any(k.endswith(d) for d in drop)} for r in keep])
    rng=np.random.default_rng(base.SEED)
    summaries=[]; models=[]
    for low,up in base.PAIRS:
        pair=low+'_'+up
        for mode in modes:
            chosen=[r for r in keep if r['pair']==pair and r['analysis']==mode]
            results=base.summarize('mixed',pair,mode,chosen,rng)
            summaries.append({k:v for k,v in results.items() if not k.startswith('joint_') and k not in ('holm_p','fisher_p')})
            if mode=='endpoints':models.extend(base.regressions(pair,'mixed',chosen))
    base.write('sequence_summary.csv',summaries)
    base.write('sequence_models.csv',models)
    print('WIDE country-weighted comparisons',len(summaries))

if __name__=='__main__':main()
