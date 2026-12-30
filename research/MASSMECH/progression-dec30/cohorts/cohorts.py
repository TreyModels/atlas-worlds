import csv
from pathlib import Path
def load(file):
    with open(file,newline='') as f:
        return list(csv.DictReader(f))
def save(file,rows):
    with open(file,'w',newline='') as f:
        writer=csv.DictWriter(f,lineterminator='\n',fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
grades=load('grades.csv')
def observed(country,year):
    row=next(r for r in grades if r['country']==country and r['school_year'].startswith(str(year)))
    return [int(row[key]) for key in ('first_grade','second_grade','third_grade','fourth_grade') if int(row[key])]
def yr(y):
    return f'{y}/{(y+1)%100:02}'
def estimate(p=.925,r=.021):
    return (456476-958502*r)/(p-r)
def compare(country,variant,start,end,entry,base,final,first_grade):
    out=[]
    for i,(a,b) in enumerate(zip(base,final),1):
        x,y=entry[start-i],entry[end-i]
        forecast=a*y/x
        out.append(dict(country=country,variant=variant,grade=first_grade+i,first_year=yr(start),last_year=yr(end),earlier_cohort=yr(start-i),later_cohort=yr(end-i),earlier_intake=round(x,2),later_intake=round(y,2),earlier_roll=a,later_roll=b,earlier_ratio=round(a/x,5),later_ratio=round(b/y,5),observed=b-a,expected=round(forecast-a,2),difference=round(b-forecast,2)))
    return out
rows=[]
idn='Indonesia'
a=observed(idn,2014)
b=observed(idn,2016)
i={2012:1404920+1468325,2013:1496275+1413277,2014:a[0],2015:observed(idn,2015)[0]}
rows+=compare(idn,'annual_grade_counts',2014,2016,i,a[1:],b[1:],10)
rows+=compare(idn,'retrospective_2013_grade_count',2014,2016,{**i,2013:1333173+1359900},a[1:],b[1:],10)
rows+=compare(idn,'published_new_entrants',2014,2016,{2012:1399090+1409229,2013:1327303+1397216,2014:2825609,2015:3222207},a[1:],b[1:],10)
rows+=compare(idn,'annual_first_year_new_entrants',2014,2016,{2012:1399050+1464371,2013:1494952+1409229,2014:1438298+1440972,2015:3222207},a[1:],b[1:],10)
n='Nepal'
for variant,p,r in [('reconstructed_2016',.925,.021),('rounding_low',.9255,.0215),('rounding_high',.9245,.0205)]:
    entry={2014:505447,2015:512034,2016:estimate(p,r),2017:514244,2018:548976}
    rows+=compare(n,variant,2017,2019,entry,observed(n,2017)[1:],observed(n,2019)[1:],9)
t='Türkiye'
entry={2014:747481+628037,2015:734469+619845,2016:687336+561415,2017:1288497,2018:654775+571770,2019:725035+603602}
rows+=compare(t,'annual_grade_counts',2017,2020,entry,observed(t,2017)[1:],observed(t,2020)[1:],9)
save('cohort_grades.csv',rows)
summary=[]
for country,variant in dict.fromkeys((r['country'],r['variant']) for r in rows):
    group=[r for r in rows if r['country']==country and r['variant']==variant]
    obs,exp,diff=[sum(r[k] for r in group) for k in ['observed','expected','difference']]
    assert abs(obs-exp-diff)<.01
    summary.append(dict(country=country,variant=variant,observed=obs,expected=round(exp),difference=round(diff),share_pct=round(exp/obs*100,1)))
save('cohort_totals.csv',summary)
for r in summary: print(r)
# Direct on-time cohort ratios, using first-year rolls as the denominator.
track=[]
def follow(c,cohort,counts):
    for step,roll in enumerate(counts):
        track.append(dict(country=c,cohort=yr(cohort),school_year=yr(cohort+step),grade=(10 if c==idn else 9)+step,roll=roll,share_of_first_year_pct=round(100*roll/counts[0],2)))
follow(idn,2014,[a[0],observed(idn,2015)[1],b[2]])
follow(idn,2015,[observed(idn,2015)[0],b[1],3047473])
follow(n,2017,[514244,478536,341291])
follow(n,2018,[548976,488664])
follow(t,2017,[1288497,1060808,989248,999324])
save('cohort_paths.csv',track)
