"""Recalculate published contrasts using only aggregate tables. Python 3.10+."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def save(name, rows):
    with (ROOT / name).open("w", newline="") as target:
        writer = csv.DictWriter(target, lineterminator='\n', fieldnames=dict.fromkeys(k for row in rows for k in row))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 5) if isinstance(v,float) else v for k,v in row.items()})

# Leight and Pan, pp. 981-82, 988. Coefficients are on probability, not percent.
exposure = []
for key, increment, coefficient, se in [
    ("2A.1 local", .102,-.803,.111), ("2A.5 local", .102,-.400,.218),
    ("2A.1 migration", .043,-.556,.217), ("2A.5 migration", .043,-.496,.196),
    ("3A.1 local lower skill", .102,-1.317,.233), ("3A.2 local higher skill", .102,-.723,.134),
    ("3A.3 migration lower skill", .043,-.659,.232), ("3A.4 migration higher skill", .043,.139,.533)]:
    estimate, error = 100 * increment * coefficient, 100 * increment * se
    exposure.append(dict(column=key, increment=increment, beta=coefficient, se=se,
                         effect_pp=estimate, lo=estimate-1.96*error, hi=estimate+1.96*error))
save("china_trade.csv",exposure)
for lo,hi,p in [(4,5,.023),(6,7,.150)]:
    print(exposure[lo]["column"], exposure[lo]["effect_pp"]-exposure[hi]["effect_pp"], "published equality p",p)

# Gunes and Ural Marchand, December 2019 draft, Table 8 and fn 40.
# Coefficients = probability change per point. No assumption of independent estimates.
contrasts = []
for key, b1, e1, b2, e2 in [
    ("8.4 IV", .003,.001,-.018,.004), ("8.5 IV", .003,.001,-.014,.006),
    ("8.6 IV", .003,.001,-.013,.005), ("8.7 occupation IV", .005,.001,-.017,.005),
    ("fn 40 alternate cutoff", .004,.002,-.015,.005)]:
    gap = 100*(b1-b2)
    max_se = 100*(e1+e2)
    # Worst-case rounding: reduce the gap and increase the SE sum by 0.001 each.
    contrasts.append(dict(column=key, lower_school_pp=100*b1, higher_school_pp=100*b2, gap_pp=gap,
                          max_se=max_se, lower_normal=gap-1.96*max_se,
                          lower_normal_with_rounding=gap-.1-1.96*(max_se+.1)))
save("turkey_contrasts.csv", contrasts)

# CCGES, Yue et al. 2023 Tables 1-3, Qiu et al. 2024 Fig 1 and Table 2.
inputs = [
    # year, schools, respondents, confirmed employer, flex, further domestic, overseas,
    # awaiting employment, intended study, confirmed destination (all)
    (2003,45,18723,40.7,4.0,15.1,None,35.8,1.7,59.8),
    (2005,34,21220,47.2,3.6,16.8,2.3,22.4,4.8,69.9),
    (2007,28,16388,40.4,13.9,14.1,2.7,22.6,2.9,71.1),
    (2009,29,21753,34.5,11.1,18.3,3.2,26.4,3.1,67.1),
    (2011,30,19768,43.3,12.6,13.7,2.6,21.9,2.4,72.3),
    (2013,30,15060,43.5,11.7,14.0,2.8,23.4,2.0,72.0),
    (2015,28,15421,33.3,25.4,18.6,5.8,12.8,2.2,83.1),
    (2017,33,18076,38.8,19.4,20.4,5.9,10.1,3.0,84.6),
    (2019,32,16571,37.7,13.4,24.9,4.1,12.3,3.9,80.1),
    (2021,34,20269,32.1,11.4,29.3,3.7,14.0,5.3,76.5),
    (2023,45,27343,34.8,6.6,25.0,2.5,21.0,4.0,68.9)]
degree_mix = [
    (39.3,57.0,3.0,.7),(16.6,78.5,4.1,.7),(38.5,53.9,6.6,1.0),
    (26.3,61.9,11.2,.6),(38.9,55.3,5.5,.3),(22.4,68.0,9.2,.4),
    (20.5,66.7,11.5,1.2),(27.9,62.8,8.5,.8),(23.4,62.6,13.0,1.0),
    (14.8,68.9,15.1,1.2),(20.0,62.0,16.9,1.1)]
destinations = [
    (33.8,75.7,89.1,74.6),(56.5,72.1,82.5,77.2),(70.3,69.6,82.8,85.8),
    (66.3,67.2,67.6,73.8),(76.7,68.7,75.3,83.0),(79.7,67.4,86.2,86.2),
    (87.4,81.5,84.5,81.3),(88.9,82.7,85.2,83.1),(85.1,78.2,80.5,84.6),
    (80.6,74.4,82.2,77.9),(74.8,67.0,68.3,83.3)]
def standardized(weights, rates):
    return sum(w*r for w,r in zip(weights,rates,strict=True))/sum(weights)
waves = []
for record, mix, rates in zip(inputs,degree_mix,destinations,strict=True):
    year, schools, n, employer, flex, domestic, overseas, waiting, intent, confirmed = record
    study = domestic + (overseas or 0)
    assert abs(confirmed-employer-flex-study)<.21
    assert abs(confirmed-standardized(mix,rates))<.31
    row = dict(year=year, schools=schools, respondents=n, employer=employer, flexible=flex,
               both_work=employer+flex, domestic=domestic if overseas is not None else None,
               overseas=overseas, further_study=study, awaiting_work=waiting,
               intending_study=intent if year>=2007 else None, confirmed=confirmed,
               fixed_2021_mix=standardized(degree_mix[-2],rates),
               fixed_2017_mix=standardized(degree_mix[-4],rates))
    for label, share, rate in zip(["short_cycle","bachelor","master","doctorate"],mix,rates):
        row[label+"_share"]=share
        row[label+"_destination"]=rate
    waves.append(row)
save("china_graduates.csv",waves)
changes=[]
for a,b in zip(waves,waves[1:]):
    changes.append(dict(start=a["year"], end=b["year"], **{
        k:b[k]-a[k] for k in a if k not in ["year","schools","respondents"] and a[k] is not None}))
save("china_changes.csv",changes)
print("2017 to 2023:")
for r in changes[-3:]:
    print(r["end"], *(round(r[k],3) for k in ["employer","both_work","further_study","awaiting_work","confirmed","fixed_2021_mix"]))
