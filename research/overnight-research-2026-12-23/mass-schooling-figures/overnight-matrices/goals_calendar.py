"""Calendar audit at global target dates. Brackets, named sources and unclassified cases."""
from pathlib import Path
import pandas as pd
p=Path(__file__).resolve().parent
cols=['code','sex','level','threshold']
e=pd.read_csv(p.parents[1]/'comparative-transitions-dec26/historical_country_transitions.csv')
a=pd.read_csv(p.parent/'observed-audit/history_crossings.csv')
e=e.query("threshold==50 and sex=='MF'").merge(a[cols+['named3']],on=cols,how='left',validate='one_to_one')
rows=[]
for date in [1990,2000]:
    for stage,g in e.groupby('level'):
        for source,z in [('all bounded',g[g.status=='bounded']),('three named',g[g.named3.eq(True)])]:
            before=z.first_above<date
            after=z.last_below>=date
            rows.append(dict(goal_year=date,level=stage,sample=source,systems_in_roster=len(g),
                classified=len(z),before=int(before.sum()),after=int(after.sum()),
                overlaps_target_year=int((~before & ~after).sum()),outside_sample=len(g)-len(z)))
d=pd.DataFrame(rows)
assert (d.before+d.after+d.overlaps_target_year==d.classified).all()
d.to_csv(p/'goals_calendar.csv',index=False)
print(d.to_string(index=False))
