"""Prepare repeated-function comparisons without reading education frequencies."""
import re
import pandas as pd
from prepare_notices import read,TARGETS
import pathlib
import unicodedata

def normalize(x):
    return x.str.replace(r'[，。,.、；;：:！!？?（）()《》“”"‘’•·\s]','',regex=True)
def extract_all():
    data=pd.concat([read(y) for y in TARGETS],ignore_index=True)
    data['desc']=normalize(data.duties)
    data['role']=data.title.str.replace(r'\((?:[一二三四五六七八九十百零〇\d]+|[A-Z])\)$','',regex=True)
    data['unchanged']=data.role.eq(data.title)
    data['region']=data.location.str.replace(r'^(北京市|上海市|天津市|重庆市)\1',r'\1',regex=True)
    data['region']=normalize(data.region)
    data['unit_key']=normalize(data.unit)
    data['dept_key']=normalize(data.department)
    data['office']=data.dept_key+'|'+data.unit_key+'|'+data.region
    data['strict']=data.office+'|'+data.title+'|'+data.desc
    data['function']=data.office+'|'+data.role+'|'+data.desc
    data['description_only']=data.office+'|'+data.desc
    data['role_only']=data.office+'|'+data.role
    data['title_only']=data.office+'|'+data.title
    data['coded']=data.department_id+'|'+data.position_id+'|'+data.office
    data['eligible']=data.desc.str.len().ge(10)&data.region.ne('')&data.unit_key.ne('')&data.dept_key.ne('')
    data['office_description']=data.dept_key+'|'+data.unit_key+'|'+data.desc
    return data
def pairs(y1,y2,d,key):
    z=d.loc[d.year.isin([y1,y2]) & d.eligible]
    t=z.groupby(['year',key]).agg(n=('openings','size'),opening=('openings','sum'),n_title=('title','nunique'),n_desc=('desc','nunique')).reset_index()
    a=t[t.year.eq(y1)].set_index(key)
    b=t[t.year.eq(y2)].set_index(key)
    pair=a.join(b,how='inner',lsuffix='0',rsuffix='1')
    return dict(key=key,start=y1,end=y2,n_cells=len(pair),n_unique=(pair.n0.eq(1)&pair.n1.eq(1)).sum(),
               ads0=pair.n0.sum(),ads1=pair.n1.sum(),openings0=pair.opening0.sum(),openings1=pair.opening1.sum(),
               n_same_duty=(pair.n_desc0.eq(1)&pair.n_desc1.eq(1)).sum())
def main():
    d=extract_all()
    print('Missing location/duties',d.groupby('year').eligible.agg(['size','sum']))
    print('Title normalization',d.groupby('year').unchanged.mean())
    row=[]
    for key in ['strict','function','description_only','role_only','title_only','coded','office_description']:
        for y1,y2 in [(2019,2026),(2020,2026)]+[(i,i+1) for i in range(2019,2026)]:
            row.append(pairs(y1,y2,d,key))
    pd.DataFrame(row).to_csv('linkage_support.csv',index=False)
if __name__=='__main__':main()
