from lead_inputs import source, sources, pd, here
from numpy import sign

rows = []
def add(lead, group, **values):
    rows.append(dict(lead=lead, group=group, **values))

for r in source(1).itertuples():
    strict = r.reverse + r.forward
    add(1, f'{r.proxy} {r.window} {r.delta_demand}', n=r.n_in_window,
        strict=strict, earlier=r.reverse, later=r.forward,
        strict_share=r.reverse/strict if strict else None,
        share=r.reverse/r.n_in_window,
        overturn=max(0,r.reverse-r.forward+1), unresolved=r.n_in_window-strict)

episodes = source(2,'episodes')
for duration, data in episodes.groupby('window'):
    dated = data.query("pri_status=='dated' and fertility_status=='dated'")
    orders = dated.assign(order=sign(dated.pri_year-dated.fertility_year)).pivot(
        index='code', columns='start', values='order').dropna()
    for start, values in orders.items():
        add(2,f'{duration} years from {start}', n=len(values),
            earlier=(values<0).sum(), later=(values>0).sum(), ties=(values==0).sum(),
            changed=orders.nunique(axis=1).gt(1).sum())
    for start, sample in data.groupby('start'):
        triples = sample.query("pri_status=='dated' and sec_status=='dated' and ter_status=='dated'")
        gap = pd.concat([triples.sec_year-triples.pri_year,
                         triples.ter_year-triples.sec_year],axis=1).min(axis=1)
        add(3,f'{duration} years from {start}', n=len(gap),
            ordered=(gap>0).sum(), separated=(gap>duration).sum())

cross = source(3,'historical').query("sex=='F' and threshold==50 and status=='bounded'")
for level in ['sec','ter']:
    values = cross.loc[cross.level.eq(level),'previous_level_at_last_below'].dropna()
    add(3,level,n=len(values), below50=(values<50).sum(),
        middle=values.between(50,90,inclusive='left').sum(), above90=(values>=90).sum())

for path in sources.loc[sources.lead.eq(4),'source']:
    name = path.split('/')[-1]
    data = source(4,name).set_index('code').closed.dropna()
    assert data.index.is_unique
    medians = [data.drop(code).median() for code in data.index]
    add(4,name,n=len(data),negative=(data<0).sum(),median=data.median(),
        low=min(medians),high=max(medians),stable=all(sign(m)==sign(data.median()) for m in medians))

coverage = source(5,'coverage').query("stage=='pri'").set_index('threshold')
for r in source(5).query("sample=='bounded' and policy in ['funding','compulsory']").itertuples():
    dated = r.before+r.after+r.in_bracket
    n = coverage.loc[r.threshold,'bounded']
    assert n>=dated
    add(5,f'{r.policy} {r.threshold}',n=n,dated=dated,earlier=r.before,
        share=r.before/dated,low=r.before/n,high=(n-dated+r.before)/n)

for key, data in source(6).groupby(['model','mode','direction']):
    a,b = data.set_index('shift').loc[[0,2]].itertuples()
    add(6,' '.join(key), n=a.systems, windows=a.windows, separated_n=b.systems,
        separated_windows=b.windows, adjacent=a.pct_per_10pct,separated=b.pct_per_10pct,
        attenuated=abs(b.pct_per_10pct)<abs(a.pct_per_10pct),
        positive=b.low>0,low=b.low,high=b.high)

for r in source(7).itertuples():
    add(7,f'{r.test} {r.direction}',n=r.systems,estimate=r.adjacent_minus_separated,
        low=r.low,high=r.high,positive=r.low>0)

for r in source(8).itertuples():
    add(8,f'{r.grade} {r.label}',estimate=r.b,holm=r.holm,passed=r.holm<.05)

est = source(9).query("pair in ['stock','flow','stock_official','flow_official']").dropna(subset=['percent','low','high'])
for key, data in est.groupby(['pair','direction','shift']):
    add(9,' '.join(map(str,key)),n=len(data),positive_count=(data.percent>0).sum(),
        negative=(data.percent<0).sum(),positive_intervals=(data.low>0).sum(),
        negative_intervals=(data.high<0).sum())
keys = ['test','shift','horizon','direction','systems','windows','gap_cap','age_controls','prior_growth']
matched = est.query("pair in ['stock','stock_official']").merge(est.query("pair in ['flow','flow_official']"),on=keys,suffixes=('_stock','_flow'))
for r in matched.itertuples():
    add(9,f'{r.test} {r.direction} {r.shift}',n=r.systems,windows=r.windows,
        stock=r.percent_stock,flow=r.percent_flow)

systems = source(10,'systems')
registers = source(10,'matched').merge(systems[['code','N2005','N2020']],on='code',validate='1:1')
for column in ['prediction','stress_prediction']:
    for call, direction in [('rise',1),('fall',-1)]:
        n = systems[column].eq(call).sum()
        data = registers.loc[registers[column].eq(call)]
        hits = (sign(data.change)==direction).sum()
        baseline = (sign(data.change)==sign(data.N2020-data.N2005)).sum()
        add(10,f'{column} {call}',n=n,dated=len(data),hits=hits,baseline=baseline,
            low=hits/n,high=(hits+n-len(data))/n)
pd.DataFrame(rows).to_csv(here/'results-01.csv',index=False)
