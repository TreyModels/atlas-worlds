"""Index jobs, hours, wages and other topics separately; expose national totals."""
import sqlite3
import pandas as pd
from fetch import here,cache,catalogue
db=sqlite3.connect(cache/'results.sqlite')
data=pd.read_sql('select id,mode,direction,count(p) as tested,sum(holm<=.05) as holm_hits,sum(bh<=.05) as bh_hits from scores group by id,mode,direction',db)
data=data.merge(catalogue[['id','subject.label','database.label']],on='id',validate='many_to_one')
out=data.groupby(['subject.label','mode','direction']).agg(tested=('tested','sum'),holm_hits=('holm_hits','sum'),bh_hits=('bh_hits','sum'),tables=('id','nunique')).reset_index()
out.to_csv(here/'topic_counts.csv',index=False)
# Keep both-sex aggregate strata (or indicators with no sex or classification split).
q=pd.read_sql("""select * from scores where stratum='total' or stratum='SEX_T'
or (stratum like 'SEX_T|%TOTAL%' or stratum like '%YGE15%')""",db)
def whole(s):
    return all(k in ['total','SEX_T','real_CPI','log advanced/intermediate'] or k.endswith(('_TOTAL','_YGE15')) for k in s.split('|'))
q=q[q.stratum.map(whole)].merge(catalogue[['id','indicator.label','subject.label']],on='id',validate='many_to_one')
q.to_csv(here/'national_subsets.csv.gz',index=False)
