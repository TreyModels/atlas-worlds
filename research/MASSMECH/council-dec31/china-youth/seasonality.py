"""Month-aligned age contrasts, without joining old and revised definitions."""
import pandas as pd
d=pd.read_csv('monthly.csv',parse_dates=['month'],date_format='%Y-%m')
result=[]
for regime,s in d[d.definition!='publication_suspended'].groupby('definition'):
    agecols=[x for x in s.columns if x.startswith('age') and s[x].notna().any()]
    for year,t in s.groupby(s.month.dt.year):
        v=t.set_index(t.month.dt.month)[agecols]
        for other in agecols[1:]:
            w=v[['age16_24',other]]
            for start,stop in [(6,7),(6,8),(8,9),(8,11),(6,11)]:
                if not {start,stop}.issubset(w.index):continue
                change=w.loc[stop]-w.loc[start]
                result.append(dict(series=regime,year=year,older=other[3:].replace('_','-'),
                    month0=start,month1=stop,young_pp=change.age16_24,older_pp=change[other],
                    differential_pp=change.age16_24-change[other]))
pd.DataFrame(result).to_csv('seasonal.csv',index=False,float_format='%.3f')
result=[]
for regime,s in d[d.definition!='publication_suspended'].groupby('definition'):
    agecols=[x for x in s.columns if x.startswith('age') and s[x].notna().any()]
    for year in sorted(s.month.dt.year.unique()):
        a=s[s.month.dt.year==year].set_index(s[s.month.dt.year==year].month.dt.month)
        b=s[s.month.dt.year==year+1].set_index(s[s.month.dt.year==year+1].month.dt.month)
        for other in agecols[1:]:
            for tag,months in [('annual',range(1,13)),('Jan-Nov',range(1,12)),('Jan-Jun',range(1,7)),
                               ('Feb-Jun',range(2,7)),('Jul-Aug',range(7,9)),('Sep-Nov',range(9,12)),
                               ('outside_Jul-Aug',[1,2,3,4,5,6,9,10,11,12]),('August',[8])]:
                base=a.reindex(months)[['age16_24',other]]
                end=b.reindex(months)[['age16_24',other]]
                if base.isna().any().any() or end.isna().any().any():continue
                move=(end-base).mean()
                result.append(dict(series=regime,first=year,last=year+1,older=other[3:].replace('_','-'),window=tag,
                                   young_pp=move.age16_24,older_pp=move[other],differential_pp=move.age16_24-move[other]))
pd.DataFrame(result).to_csv('year-over-year.csv',index=False,float_format='%.4f')
print(pd.DataFrame(result).query("window in ['annual','Jan-Nov','Feb-Jun','August','outside_Jul-Aug']").round(3).to_string(index=False))
