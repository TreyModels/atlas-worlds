"""Apply the frozen support rule before computing any changes."""
from prepare import D,check,PLAN,gzip,csv
from decimal import Decimal
from collections import defaultdict,Counter
from pathlib import Path
import argparse
EXTRACT='61a03d84333e980febccd491d7e46d0888891438d5b2eaf9d5d325dae4a4a206'
def save(out,name,rows):
    if not rows:raise ValueError('Empty table: '+name)
    with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
def observed(r,name,est=False):
    x=r[name]
    return (x is not None and (r[name+'_m']=='' or (r[name+'_m']=='NIL' and x==0))
            and (r[name+'_q']=='' or est and r[name+'_q'] in ['NAT_EST','UIS_EST']))
def structure(series):
    return all(all(observed(r,f) and r[f]>0 for r in series) and
               len({r[f] for r in series})==1 for f in ['entry','duration'])
def data():
    check(D/'PLAN.md',PLAN)
    check(D/'primary.csv.gz',EXTRACT)
    with gzip.open(D/'primary.csv.gz','rt') as f:
        z={(r['code'],int(r['year'])):r for r in csv.DictReader(f)}
    assert len(z)==217*27
    for r in z.values():
        for v in ['T','R','A','entry','duration','staff']:
            r[v]=Decimal(r[v]) if r[v] else None
    return z
def support(out):
    out.mkdir(exist_ok=True,parents=True)
    z=data(); records=[]
    for c in sorted({code for code,t in z}):
        for t in range(2002,2022):
            w=[z[c,y] for y in range(t,t+4)]
            pair=[w[0],w[3]]
            row=dict(code=c,region=w[0]['region'],origin=t,end=t+3)
            for k in ['T','R','A','staff']:
                row[k+'_supplied']=int(all(r[k] is not None for r in pair))
                row[k+'_reported']=int(all(observed(r,k) for r in pair))
            row['positive_totals']=int(all(r['T'] and r['T']>0 and r['A'] and r['A']>0 for r in pair))
            row['valid_counts']=int(bool(row['positive_totals']) and all(r['R'] is not None and 0<=r['R']<=r['T'] for r in pair))
            row['clean_counts']=int(row['valid_counts'] and all(row[k+'_reported'] for k in ['T','R','A']))
            row['structure_known']=int(all(observed(r,k) and r[k]>0 for r in w for k in ['entry','duration']))
            row['stable']=int(structure(w))
            row['eligible']=int(row['clean_counts'] and row['stable'])
            row['with_estimates']=int(row['valid_counts'] and row['stable'] and all(observed(r,k,True) for r in pair for k in ['T','R','A']))
            assert row['with_estimates']>=row['eligible']
            row['eligible_staff']=int(row['eligible'] and row['staff_reported'] and all(r['staff']>0 for r in pair))
            row['explicit_zero']=int(row['eligible'] and any(r['R']==0 for r in pair))
            row['NIL_zero']=int(row['eligible'] and any(r['R_m']=='NIL' and r['R']==0 for r in pair))
            row['reason']=next((label for field,label in [('positive_totals','missing or invalid T or A'),('R_supplied','missing R'),
                                  ('valid_counts','R outside T'),('clean_counts','flagged T R or A'),('structure_known','unknown structure'),
                                  ('stable','changed structure')] if not row[field]),'retained')
            records.append(row)
    save(out,'eligibility',records)
    tab=[]
    for dim in ['all','region','origin','code']:
        group=defaultdict(list)
        for r in records: group[r.get(dim,'all')].append(r)
        for label,rows in sorted(group.items()):
            q=[r for r in rows if r['eligible']]
            prev={(r['code'],r['origin']) for r in q}
            row=dict(dimension=dim,label=label,total=len(rows),frame=len(set(r['code'] for r in rows)),systems=len(set(r['code'] for r in q)),
                     regions=len(set(r['region'] for r in q)),overlapping_earlier_origins=sum(any((c,t-i) in prev for i in [1,2]) for c,t in prev) if dim!='origin' else '')
            row.update({k:sum(r[k] for r in rows) for k in list(records[0])[4:-1]})
            tab.append(row)
    save(out,'coverage',tab)
    print(tab[0],flush=True)
    if tab[0]['systems']<30 or tab[0]['regions']<3:raise SystemExit('Stop at coverage')
    return z,records
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=D/'results')
    support(p.parse_args().out)
