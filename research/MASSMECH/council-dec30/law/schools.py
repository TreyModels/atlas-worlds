"""Competing timing and cycle explanations, with unmatched cases kept visible."""
from collections import defaultdict
from math import log,sqrt
from statistics import fmean,pstdev
from itertools import product

STAGES=('primary','lower','upper','tertiary')
VARS=('roll','staff','age')
CHANGES=(*VARS,'roll_per_age','staff_per_age')
PERIODS={'prior':(-4,-1),'later':(0,3),'immediate':(-1,0)}

def number(v):
    return float(v) if v and float(v)>0 else None

def growth(a,b):
    return 100*log(b/a) if a and b else None

def diff(a,b):
    return a-b if a is not None and b is not None else None

def side(a,k):
    return None if a is None else int(a>k)-int(a<k)

def avg(values):
    z=[x for x in values if x is not None]
    return fmean(z) if z else None

def do_schools(out,tables,codes,panel,structure,cons,regions,write):
    comp=tables['comp']
    free=tables['free']
    def cycle(c,t):
        q=[number(structure.get((c,t,s),{}).get('duration')) for s in STAGES[:2]]
        return sum(q) if all(q) else None

    def stable(c,t,s):
        ref='upper' if s=='tertiary' else s
        q=[structure.get((c,t+k,ref),{}) for k in (-4,-1,0,3)]
        for field in ('entry','duration'):
            v=[number(r.get(field)) for r in q]
            if not all(v) or len(set(v))!=1: return False
        return True

    def features(c,t):
        a,b=[panel.get((c,t+k,'lower'),{}) for k in (-4,-1)]
        g=growth(number(a.get('age')),number(b.get('age')))
        p=growth(number(a.get('roll')),number(b.get('roll')))
        i=number(b.get('income'))
        x=(log(i) if i else None,100*float(b['roll'])/float(b['age'])
           if None not in (g,p) else None,p,g)
        h=growth(number(cons.get((c,t-4))),number(cons.get((c,t-1))))
        return dict(code=c,year=t,region=regions.get(c) or None,
                    prior=comp.get((c,t-1)),cycle=side(cycle(c,t-1),9),
                    direction=side(g,0),x=x,consumption=h)

    keys=['region','prior','cycle','direction']
    def usable(r):
        return all(r[k] is not None for k in keys) and None not in r['x']

    rows=[]; raw=[]; matching=[]; pairs=[]
    for t in range(2004,2022):
        treated=[];controls=[]
        for c in sorted(codes):
            old=comp.get((c,t-1))
            if old not in (6,7,8): continue
            now=comp.get((c,t))
            if now==old:
                controls.append(features(c,t))
            if now is not None and now>=9 and (comp.get((c,t+1)) or 0)>=9:
                treated.append(features(c,t))
        sample=[r for r in treated+controls if usable(r)]
        sd=[pstdev(x['x'][i] for x in sample) for i in range(4)] if sample else []
        for r in treated:
            c=r['code']
            prev=cycle(c,t-1)
            current=cycle(c,t)
            new=comp[c,t]
            later=[comp.get((c,t+j)) for j in (1,2,3)]
            falls=any(x is not None and x<9 for x in later)
            reversal='yes' if falls else ('unknown' if None in later else 'no')
            fee=free.get((c,t))
            event=dict(code=c,year=t,region=r['region'],prior=r['prior'],new=new,
                confirm=later[0],stop_at_nine=int(new==9),
                prior_cycle_end=prev,at_prior_end=int(new==prev) if prev else None,
                cycle_end_now=current,changed_boundary=int(current!=prev) if current and prev else None,
                free_years=fee,free_at_least_12=int(fee>=12) if fee is not None else None,
                below_nine_within_three_years=reversal,missing_followup=sum(v is None for v in later))
            group=controls[:]
            logrow=dict(code=c,year=t,complete_event=int(usable(r)),all_unchanged=len(group))
            for k in keys:
                group=[x for x in group if r[k] is not None and r[k]==x[k]]
                logrow['same_'+k]=len(group)
            group=[x for x in group if usable(x) and usable(r)]
            logrow['eligible']=len(group)
            def distance(q):
                return sqrt(sum(((a-b)/s)**2 for a,b,s in zip(r['x'],q['x'],sd) if s>0))
            m=min(group,key=lambda x:(distance(x),x['code'])) if group else None
            match=m['code'] if m else None
            rows.append(dict(**event,match=match))
            logrow.update(match=match,distance=distance(m) if m else None)
            for j,k in enumerate(('log_income','gross_pct','prior_roll','prior_age')):
                logrow['treated_'+k]=r['x'][j]
                logrow['control_'+k]=m['x'][j] if m else None
            logrow['prior_consumption']=r['consumption']
            logrow['control_consumption']=m['consumption'] if m else None
            matching.append(logrow)
            if m:
                pairs.append((c,t,match))
            for who,ref in (('crossing',c),('unchanged',match)):
                if not ref: continue
                for s in STAGES:
                    structure_ok=stable(ref,t,s)
                    for per,(start,end) in PERIODS.items():
                        if per=='immediate' and s!='tertiary': continue
                        a,b=[panel.get((ref,t+j,s),{}) for j in (start,end)]
                        v=dict(event=c,year=t,role=who,code=ref,stage=s,period=per,
                               start=t+start,end=t+end,stable_structure=int(structure_ok))
                        for field in VARS:
                            lo,hi=number(a.get(field)),number(b.get(field))
                            v[field+'_start']=lo
                            v[field+'_end']=hi
                            v[field]=growth(lo,hi)
                            v[field+'_flags']='|'.join([a.get(field+'_flag',''),b.get(field+'_flag','')])
                            v[field+'_clean']=int(structure_ok and v[field] is not None and v[field+'_flags']=='|')
                        for field in ('roll','staff'):
                            var=field+'_per_age'
                            v[var]=diff(v[field],v['age'])
                            v[var+'_clean']=v[field+'_clean']*v['age_clean']
                            for when in ('start','end'):
                                top,bottom=v[field+'_'+when],v['age_'+when]
                                v[var+'_'+when]=100*top/bottom if top and bottom else None
                        raw.append(v)
    write(out,'events',rows)
    write(out,'matching',matching)
    write(out,'school_changes',raw)
    # Match both sides before averaging. Individual event availability is also
    # reported even when no control is admissible.
    data={(v['event'],v['year'],v['role'],v['stage'],v['period']):v for v in raw}
    assert len(data)==len(raw)
    all_events=[(z['code'],z['year']) for z in rows]
    pair_set={(c,t) for c,t,m in pairs}
    summaries=[]
    for per,s,measure,clean in product(PERIODS,STAGES,CHANGES,[False,True]):
        if per=='immediate' and (s!='tertiary' or measure!='roll'): continue
        def val(e,role,stage):
            v=data.get((*e,role,stage,per))
            if not v or (clean and not v[measure+'_clean']): return None
            return v[measure]
        for joint in ([False] if per=='immediate' else [False,True]):
            def complete(e,role):
                return all(val(e,role,j) is not None for j in (STAGES if joint else [s]))
            observed=[e for e in all_events if complete(e,'crossing')]
            paired=[e for e in observed if e in pair_set and complete(e,'unchanged')]
            summaries.append(dict(period=per,stage=s,measure=measure,clean=int(clean),all_stages=int(joint),
                events=len(all_events),observed=len(observed),systems=len({e[0] for e in observed}),
                all_event_mean=avg(val(e,'crossing',s) for e in observed),
                matches=len(pairs),paired=len(paired),
                pairs_event_mean=avg(val(e,'crossing',s) for e in paired),
                pairs_control_mean=avg(val(e,'unchanged',s) for e in paired),
                mean_gap=avg(val(e,'crossing',s)-val(e,'unchanged',s) for e in paired)))
    write(out,'delivery',summaries)
    matched=[z for z in matching if z['match'] and None not in (z['prior_consumption'],z['control_consumption'])]
    write(out,'household',[dict(events=len(rows),observed=sum(z['prior_consumption'] is not None for z in matching),
        event_mean=avg(z['prior_consumption'] for z in matching),matches=len(pairs),paired=len(matched),
        pairs_event_mean=avg(z['prior_consumption'] for z in matched),
        pairs_control_mean=avg(z['control_consumption'] for z in matched),
        mean_gap=avg(z['prior_consumption']-z['control_consumption'] for z in matched))])
