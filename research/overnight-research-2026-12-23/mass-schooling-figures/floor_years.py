"""Check mean years of schooling of successive age-20–24 groups in repeated WIDE surveys."""
import argparse
from pathlib import Path
import pandas as pd

OUT=Path(__file__).resolve().parent


def extract(raw):
    path=raw/'upper-secondary-mechanisms-dec26/wide_apr2026.csv'
    cols=['iso_code','year','survey','category','eduyears_2024_m','eduyears_2024_no']
    data=pd.read_csv(path,usecols=cols,encoding='latin1',low_memory=False)
    data=data[data.category.eq('Total')].dropna(subset=['iso_code','year','survey','eduyears_2024_m'])
    data=data.rename(columns={'iso_code':'code','eduyears_2024_m':'years','eduyears_2024_no':'n'})
    assert not data.duplicated(['code','year','survey']).any()
    data.drop(columns='category').to_csv(OUT/'floor_years_inputs.csv',index=False)


def analyze():
    w=pd.read_csv(OUT/'floor_windows.csv')
    edu=pd.read_csv(OUT/'floor_years_inputs.csv')
    w=w[w.groups.ge(4)&w.coverage0.between(.7,1.002)&w.coverage1.between(.7,1.002)].copy()
    w=w[abs(100*((w.formal1/w.formal0)**(5/w.duration)-1))<=5]
    records=[]
    for r in w.itertuples():
        for survey,d in edu[edu.code.eq(r.code)].groupby('survey'):
            before=d[d.year.between(r.end-2,r.end)]
            after=d[d.year.between(r.end+2,r.end+5)]
            for a in before.itertuples():
                for b in after.itertuples():
                    records.append(dict(code=r.code,source=r.source,start=r.start,end=r.end,duration=r.duration,
                        classification=r.classification,method=r.method,survey=survey,first=a.year,last=b.year,
                        years0=a.years,years1=b.years,n0=a.n,n1=b.n,change=b.years-a.years,
                        workers=r.secondary_workers*5/r.duration,year_gap=abs(r.duration-5),
                        date_gap=r.end-a.year+abs(b.year-r.end-3)))
    d=pd.DataFrame(records)
    out=[]
    for rule in ['main','flexible_timing']:
        g=d
        if rule=='main': g=g[g.duration.eq(5)&g.method.eq('subtraction')&g.classification.eq('ISCO08')]
        for criterion in ['published','at_least_100']:
            q=g if criterion=='published' else g[g.n0.ge(100)&g.n1.ge(100)]
            q=q.assign(is_rate=q.method.eq('rate')).sort_values(['code','year_gap','end','is_rate','date_gap','source','survey'],
                ascending=[True,True,False,True,True,True,True]).drop_duplicates('code')
            out.append(q.assign(rule=rule,criterion=criterion))
    pd.concat(out).to_csv(OUT/'floor_years_matches.csv',index=False,float_format='%.10g')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    parser.add_argument('--from-archive',action='store_true')
    args=parser.parse_args()
    if not args.from_archive: extract(args.raw)
    analyze()
