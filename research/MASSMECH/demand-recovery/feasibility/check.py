"""Coverage and exact break-even comparisons. Usage: python3 check.py path/to/research/MASSMECH"""
from pathlib import Path
import sys
import pandas as pd
root=Path(sys.argv[1]).resolve()
out=Path(__file__).resolve().parent
admissions=root.parent/'overnight-research-2026-12-23/mass-schooling-figures/oecd-admissions'
d=pd.read_csv(admissions/'system-results.csv')
d=d[d.coverage=='complete'].copy()
assert len(d)==16
x=d[['system','year','no_offer_per_100_applicants','unused_offer_per_100_applicants','studying_per_100_applicants']].copy()
x.columns=['system','year','no_offer','unused','starts']
assert ((x.no_offer+x.unused+x.starts-100).abs()<.02).all()
for pct in [5,10,20]:
    field=f'pct_no_offer_needed_for_{pct}pct_more_starts'
    x[field]=pct*x.starts/x.no_offer
    print(pct,'percent relative increase in entrants. Number of systems with arithmetic room if this percentage of those without an offer enrols:')
    print({r:int((x[field]<=r).sum()) for r in [10,25,50,75,100]})
x.to_csv(out/'offer_thresholds.csv',index=False)
print(x.sort_values(x.columns[-2])[['system','no_offer','starts',x.columns[-2]]].round(2).to_string(index=False))
dhs=pd.read_csv(root/'dhs-advantage/changes.csv').rename(columns={'iso3':'code'})
mics=pd.read_csv(root/'four-tests/01/results/predictions.csv').rename(columns={'iso':'code','variant':'stage'})
print(dhs.stage.unique(),mics.stage.unique())
pay=pd.read_csv(root/'persistence-hysteresis/premiums.csv')
gov=pd.read_csv(root/'persistence-hysteresis/government/spending.csv')
sector=pd.read_csv(root/'motor-test/aggregate.csv.gz',low_memory=False)
print(pay.definition.unique(),sector.stage.unique())
rows=[]
for survey,pairs in [('DHS',dhs),('MICS',mics)]:
    for label,stage,level in [('primary','primary','1'),('secondary','secondary','3'),('higher','tertiary','5T8')]:
        for a in pairs[pairs.stage.eq(label)].itertuples():
            q=pay[(pay.code==a.code)&(pay.stage==stage)&(pay.definition=='monthly_'+stage)&pay.premium.notna()]
            g=gov[(gov.code==a.code)&(gov.stage==stage)&(gov.real_total>0)&(gov.population>0)]
            s=sector[(sector.code==a.code)&(sector.stage==level)]
            for lag in [0,5,10]:
                # Exact dates or symmetric +/-2-year coverage bands around each shifted date.
                for radius in [0,2]:
                    def avail(source, yr):
                        return set(source[(source.year-(yr-lag)).abs()<=radius].year)
                    def both(source):
                        return any(b>i for i in avail(source,a.start) for b in avail(source,a.end))
                    def same(source):
                        return any(both(t) for _,t in source.groupby('source'))
                    v=s[s.public.notna() & s.private.notna()]
                    joint=q[q.year.isin(set(g.year)&set(v.year))]
                    rows.append([survey,stage,a.code,a.start,a.end,lag,radius,both(q),same(q),both(g),both(v),same(joint)])
res=pd.DataFrame(rows,columns=['survey','level','code','start','end','lag','radius','any_pay','same_source_pay','gov','sectors','joint_same_dates'])
res.to_csv(out/'coverage_cases.csv',index=False)
stat=res.assign(pairs=1).groupby(['survey','level','lag','radius']).sum(numeric_only=True).drop(columns=['start','end']).reset_index()
stat.to_csv(out/'coverage.csv',index=False)
print(stat[stat.radius.eq(0)].to_string(index=False))

# Independent administrative and labour-market panels. These do not require
# a wealth survey, although future calibration could use those surveys separately.
admin=[]
for stage,level in [('primary','1'),('secondary','3'),('tertiary','5T8')]:
    v=sector[sector.stage.eq(level)&sector.private.notna()&sector.public.notna()][['code','year']]
    g=gov[gov.stage.eq(stage)&(gov.real_total>0)&(gov.population>0)][['code','year']]
    q=pay[pay.definition.eq('monthly_'+stage)&pay.premium.notna()][['code','year','source','notes']].fillna('')
    two=v.merge(g,on=['code','year']).merge(q,on=['code','year']).drop_duplicates()
    three=two.merge(two.assign(year=two.year-3),on=['code','year','source'],suffixes=['_0','_3'])
    three['same_notes']=three.notes_0.eq(three.notes_3)
    for name,t in [('annual',two),('three_year_endpoints',three),('same_notes',three[three.same_notes])]:
        admin.append(dict(level=stage,rule=name,systems=t.code.nunique(),unique_windows=len(t.drop_duplicates(['code','year'])),countries=' '.join(sorted(t.code.unique()))))
coverage=pd.DataFrame(admin)
coverage.to_csv(out/'national_coverage.csv',index=False)
print(coverage.iloc[:,:4].to_string(index=False))
