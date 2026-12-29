"""Check joint-stage support, at all three stages on exactly the same dates."""
from replay import A,D,STAGES,csvread,eq,kw,key,pos
from collections import defaultdict,Counter
from statistics import median
from detail import resolve

oe={key(r):r for r in csvread(A/'oecd_input.csv')}
dates={(r['code'],int(r['t'])+3) for r in csvread(A/'dates.csv') if r['prior_pair']=='True'}
summary={(r['measure'],r['sample'],r['stage'],r['condition']):r for r in csvread(D/'balanced_summary.csv')}
quality={(r['source'],r['sample'],r['stage'],r['condition']):r for r in csvread(A/'summary.csv')}

def acceptable(row):
    if not row:return False
    def has(labels):return all(row['flag_'+l]=='A' and row[l] for l in labels)
    def ok(total,pieces,tol):
        if not has([total]+pieces):return True
        return abs(float(row[total])-sum(float(row[s])for s in pieces))<=tol
    return (has(['g','h','z']) and all(pos(row[k])for k in 'ghz') and
            float(row['z'])+1.5>=float(row['g'])+float(row['h']) and
            ok('z',['g','private','intl'],2) and ok('private',['h','other'],1.5))

for kind in ['oecd','national']:
    d={k:resolve(oe,kind,*k,k[2]+3)for k in oe}
    balanced={(c,y)for c,s,y in oe if all(d.get((c,u,y),{}).get('totalgrowth')is not None for u in STAGES)}
    for sample in ['panel','same_dates','strict_three']:
        base=balanced
        if sample=='same_dates':base=base & dates
        if sample=='strict_three':
            base={(c,y)for c,y in base if all(acceptable(oe.get((c,s,t)))for s in STAGES for t in range(y,y+4))}
        for s in STAGES:
            full=Counter()
            for condition in ['cut','noncut']:
                selected={(c,y):d[c,s,y]for c,y in base if (d[c,s,y]['dg']<0)==(condition=='cut')}
                r=(quality if sample=='strict_three' else summary)[kind,sample,s,condition]
                eq(r['windows'],len(selected));eq(r['countries'],len({c for c,t in selected}))
                for label in ['none','partial','full']:eq(r[label],sum(x['status']==label for x in selected.values()))
                eq(r['household_up'if sample=='strict_three'else 'hh_up'],sum(x['dh']>0 for x in selected.values()))
                eq(r['total_up'if sample=='strict_three'else 'all_sources_net_up'],sum(x['totalgrowth']>0 for x in selected.values()))
                for (c,y),v in selected.items():
                    if v['status']=='full':full[c]+=1
                if sample!='strict_three':
                    expected=0
                    for c,y in selected:
                        seq=[oe.get((c,s,i),{}) for i in range(y,y+4)]
                        if all(x.get('flag_z')=='A'and pos(x['z'])and pos(x['population'])for x in seq):
                            vals=[float(x['z'])/(1 if kind=='national'else float(x['population']))for x in seq]
                            expected+=all(v>u for u,v in zip(vals,vals[1:]))
                    eq(r['all_sources_up_each_year'],expected)
            print(kind,sample,s,'full replacements by country',dict(full))
