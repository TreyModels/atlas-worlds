"""Separate China's all-age job stocks, graduate flows and annual vacancies."""
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent
def main():
    d=pd.read_csv(root.parent.parent/'did-economy'/'econ.csv.gz',low_memory=False)
    d=d[d.code.eq('CHN')&d.year.between(2019,2023)].set_index('year')
    jobs=d[['jobs','high_skill_jobs','employees','youth_jobs','adult_jobs']]*1000
    g=pd.read_csv(root.parent/'youth-graduates'/'china.csv').set_index('year')
    openings=pd.read_csv(root.parent/'china-degrees'/'access.csv').set_index('year')
    v=jobs.join(g[['college','total','short_graduates','youth_u']])
    v=v.join(openings[['openings','junior_possible','bachelor_possible','bachelor_graduates']])
    v['short_per_million']=1e6*v.junior_possible/v.short_graduates
    v['bachelor_per_million']=1e6*v.bachelor_possible/v.bachelor_graduates
    v.to_csv(root/'china.csv',float_format='%.9g')
    print(v.round(2).to_string())
    delta=(v.loc[2023]-v.loc[2019])
    print(delta.round(2))
    for count,posts in [('short_graduates','junior_possible'),('bachelor_graduates','bachelor_possible')]:
        a,b=v.loc[2019],v.loc[2023]
        print(count,'2019 posts at 2023 class size',1e6*a[posts]/b[count])
    print('Graduates over 2020-23',v.loc[2020:2023,'total'].sum())
if __name__=='__main__':main()
