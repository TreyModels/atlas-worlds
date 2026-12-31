"""Annual civil service recruitment notices. Public job descriptions only."""
from pathlib import Path
import re,hashlib,unicodedata
import pandas as pd

FIELDS={'部门代码':'department_id','部门名称':'department','用人司局':'unit','机构性质':'agency',
        '招考职位':'title','职位属性':'attribute','职位分布':'distribution','职位简介':'duties',
        '职位代码':'position_id','机构层级':'level','考试类别':'exam','招考人数':'openings',
        '专业':'major','学历':'school','学位':'degree','政治面貌':'politics',
        '基层工作最低年限':'experience','服务基层项目工作经历':'project',
        '工作地点':'location','落户地点':'settlement','备注':'note'}
TARGETS={2019:(9657,14537),2020:(13849,24128),2021:(13172,25726),2022:(16745,31242),
        2023:(17655,37100),2024:(18948,39561),2025:(20810,39721),2026:(20714,38119)}
def plain(obj):
    if pd.isna(obj):return ''
    if isinstance(obj,float) and obj.is_integer():return str(int(obj))
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',str(obj)))
def read(y,root=Path('.')):
    file=root/f'{y}.{"xlsx" if y==2020 else "xls"}'
    parts=[]
    with pd.ExcelFile(file,engine='openpyxl' if y==2020 else 'xlrd') as book:
        for i,sheet in enumerate(book.sheet_names):
            frame=book.parse(sheet,header=None,dtype=object)
            head=next((j for j in range(min(len(frame),6)) if '招考人数' in frame.iloc[j].map(plain).tolist()),None)
            if head is None:continue
            fields=frame.iloc[head].map(plain).tolist()
            x=frame.iloc[head+1:].copy()
            x.columns=fields
            x=x[[k for k in fields if k in FIELDS]].rename(columns=FIELDS)
            missing=set(FIELDS.values())-set(x.columns)
            if missing:print(y,'missing columns',sorted(missing))
            for k in x:x[k]=x[k].map(plain)
            x=x.loc[x.openings.ne('')].copy()
            x['openings']=pd.to_numeric(x.openings,errors='raise')
            x['system']=i+1
            x['year']=y
            parts.append(x)
    v=pd.concat(parts,ignore_index=True)
    assert v.openings.gt(0).all() and v.openings.mod(1).eq(0).all()
    v['openings']=v.openings.astype(int)
    assert v[['department','unit','title','school']].ne('').all().all()
    assert not v.duplicated(['department_id','position_id']).any()
    print(y,len(v),int(v.openings.sum()),'target',TARGETS[y], 'sheet count',len(parts),'schools',sorted(v.school.unique()))
    assert (len(v),v.openings.sum())==TARGETS[y]
    return v
def main():
    source=[]
    for year in TARGETS:
        f=Path(f'{year}.{"xlsx" if year==2020 else "xls"}')
        if not f.exists():continue
        v=read(year)
        source.append(dict(year=year,filename=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                          rows=len(v),openings=v.openings.sum(),nonempty_duties=v.duties.ne('').sum(),
                          nonempty_location=v.location.ne('').sum(),different_education_codes=v.school.nunique()))
    pd.DataFrame(source).to_csv('coverage.csv',index=False)
if __name__=='__main__':main()
