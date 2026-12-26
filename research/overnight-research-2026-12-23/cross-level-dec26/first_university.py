"""Compare secondary enrolment around the first recorded university founding."""
from pathlib import Path
import sys
import pandas as pd

out = Path(__file__).resolve().parent
v = pd.read_csv(Path(sys.argv[1])/"cross-level-dec26/universities.csv").rename(columns={"country_text_id":"code"}).sort_values(["code","year"])
v = v[~v.code.isin(["PSE","PSG"])]
h = pd.read_csv(out.parent/"global-history-dec26/historical_cells.csv").query('stage=="sec"')
v["prev"] = v.groupby("code").v2canuni.shift()
v["step"] = v.groupby("code").year.diff()
first = v[(v.prev==0)&(v.v2canuni>0)&(v.step==1)&v.code.isin(h.code)]
assert not first.code.duplicated().any()
v = v.set_index(["code","year"]).v2canuni
h = h.set_index(["code","year"]).sort_index()
rows = []
for rec in first.itertuples():
    c, stamp = rec.code, rec.year
    base = (stamp-1)//5*5
    if base-5 < 1820 or base+10 > 2010:
        continue
    dates = [base-5,base,base+5,base+10]
    def values(series):
        return pd.concat([series.xs(y,level="year").rename(i) for i,y in enumerate(dates)],axis=1).dropna()
    level = values(h.enrolment)
    flags = values(h.named)
    region = h.xs(base,level="year").region
    if c not in level.index:
        continue
    # Require both baseline and final zero in a cumulative register.
    no_university = (v.xs(base,level="year").eq(0) & v.xs(base+10,level="year").eq(0))
    for strict in [False,True]:
        eligible = level.loc[level[1].sub(level.loc[c,1]).abs().le(5)].index
        eligible = eligible.intersection(region[region.eq(region[c])].index)
        eligible = eligible.intersection(no_university[no_university].index)
        if strict:
            eligible = eligible.intersection(flags[flags.all(axis=1)].index)
            if not flags.loc[c].all():
                continue
        if len(eligible)==0:
            continue
        comp = level.loc[eligible].mean()
        diff = level.loc[c]-comp
        rows.append(dict(code=c,first_recorded=stamp,baseline=base,region=region[c],named_only=strict,
                         controls=" ".join(eligible),before5=diff[1]-diff[0],after5=diff[2]-diff[1],
                         after10=diff[3]-diff[1]))
events = pd.DataFrame(rows)
events.to_csv(out/"first_university_events.csv",index=False,float_format="%.6g")
summary = events.groupby("named_only").agg(events=("code","size"),before5=("before5","mean"),
                                           after5=("after5","mean"),after10=("after10","mean"),
                                           median_after10=("after10","median"))
summary.to_csv(out/"first_university_summary.csv",float_format="%.6g")
