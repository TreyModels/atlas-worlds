import numpy as np
import pandas as pd
from linkage import extract_all
from itertools import pairwise

LEVEL={'大专及以上':1,'大专或本科':1,'仅限大专':1,'本科及以上':2,'本科或硕士研究生':2,'仅限本科':2,
       '硕士研究生及以上':3,'仅限硕士研究生':3,'仅限博士研究生':4}
DEGREE={'无要求':0,'与最高学历相对应的学位':0,'学士':2,'硕士':3,'博士':4}
def classify(d):
    d['level_min']=d.school.map(LEVEL)
    d['degree_min']=d.degree.map(DEGREE)
    assert d[['level_min','degree_min']].notna().all().all()
    d['effective_min']=d[['level_min','degree_min']].max(axis=1)
    d['degree_override']=d.degree_min>d.level_min
    d['note_flag']=d.note.str.contains(r'(?:本科|大专|硕士|博士|研究生|学历|学位)',regex=True)
    d['bachelor_required']=d.level_min.ge(2)
    d['postgraduate_required']=d.level_min.ge(3)
    d['bachelor_allowed']=d.school.isin(['本科及以上','仅限本科','本科或硕士研究生','大专或本科','大专及以上'])
    d['first_degree_allowed']=d.level_min.eq(1)
    d['bachelor_effective']=d.effective_min.ge(2)
    d['postgraduate_effective']=d.effective_min.ge(3)
    d['credential_req']=d.degree.ne('无要求')
    d['tax']=d.department.str.contains('税务')
    d['jobs']=1
    d['strict_detailed']=d.strict+'|'+normalize_qual(d.major)+'|'+normalize_qual(d.experience)
    return d
def normalize_qual(s):
    return s.str.replace(r'[,，、;；。.]','',regex=True)
def report_annual(d):
    frames=[]
    for label,z in [('all',d),('tax',d[d.tax]),('non_tax',d[~d.tax])]:
        for y,t in z.groupby('year'):
            for w in ['jobs','openings']:
                row=dict(year=y,sample=label,weight=w,number=t[w].sum())
                for k in ['first_degree_allowed','bachelor_required','bachelor_allowed','postgraduate_required','bachelor_effective','postgraduate_effective','degree_override','credential_req','note_flag']:
                    row[k]=t.loc[t[k],w].sum()
                    row[k+'_pct']=100*row[k]/row['number']
                frames.append(row)
    pd.DataFrame(frames).to_csv('annual.csv',index=False)
    d.groupby(['year','school','degree']).agg(positions=('jobs','sum'),openings=('openings','sum')).reset_index().to_csv('education.csv',index=False)

def get_cells(v,k,w,metric):
    s=v.loc[v.eligible,[k,w,metric]].copy()
    s['count']=s[w]*s[metric]
    x=s.groupby(k).agg(n=(w,'sum'),num=('count','sum'),lines=(w,'size'))
    x['pct']=x.num/x.n
    return x

def split(v0,v1,k,w,metric,unique=False):
    left=get_cells(v0,k,w,metric)
    right=get_cells(v1,k,w,metric)
    common=left.join(right,how='inner',lsuffix='0',rsuffix='1')
    if unique:common=common.loc[common.lines0.eq(1)&common.lines1.eq(1)]
    if common.empty:return None
    pop0=np.average(v0[metric],weights=v0[w]);pop1=np.average(v1[metric],weights=v1[w])
    q=common.n0/common.n0.sum()
    p=common.n1/common.n1.sum()
    g0=(q*common.pct0).sum();g1=(p*common.pct1).sum()
    within=((p+q)*(common.pct1-common.pct0)).sum()/2
    mix=((p-q)*(common.pct1+common.pct0)).sum()/2
    old=g0-pop0
    new=pop1-g1
    assert abs(pop1-pop0-within-mix-old-new)<1e-10
    return dict(cells=len(common),base_count=common.n0.sum(),last_count=common.n1.sum(),
                coverage0=100*common.n0.sum()/v0[w].sum(),coverage1=100*common.n1.sum()/v1[w].sum(),
                previous=100*pop0,current=100*pop1,change=100*(pop1-pop0),matched0=100*g0,matched1=100*g1,
                matched_change=100*(g1-g0),outside0=100*old,within=100*within,composition=100*mix,outside1=100*new,
                eligible_removed=common.loc[common.pct1>common.pct0,'n0'].sum(),
                eligible_added=common.loc[common.pct1<common.pct0,'n1'].sum(),
                higher_cells=(common.pct1>common.pct0).sum(),lower_cells=(common.pct1<common.pct0).sum())

def transition(v0,v1,k,tag,first,last):
    a=v0.loc[v0.eligible].drop_duplicates(k,keep=False).set_index(k)
    b=v1.loc[v1.eligible].drop_duplicates(k,keep=False).set_index(k)
    joined=a.join(b,lsuffix='0',rsuffix='1',how='inner')
    if joined.empty:return None
    n=joined
    diff=n.level_min1-n.level_min0
    changed=diff.ne(0)
    def same(f):return n[f+'0'].eq(n[f+'1'])
    return dict(sample=tag,key=k,start=first,end=last,cells=len(n),higher=diff.gt(0).sum(),lower=diff.lt(0).sum(),
        unchanged=diff.eq(0).sum(),same_major= (changed & same('major')).sum(),
        same_experience=(changed & same('experience')).sum(),same_title=(changed & same('title')).sum(),
        same_duties=(changed & same('desc')).sum(),same_place=(changed & same('region')).sum(),
        same_openings=(changed & same('openings')).sum(),same_major_and_experience=(changed & same('major') & same('experience')).sum(),
        same_both_title_and_duties=(same('title')&same('desc')).sum(),changed_with_identical_title_and_duties=(changed&same('title')&same('desc')).sum(),
        higher_start_openings=n.loc[diff.gt(0),'openings0'].sum(),higher_end_openings=n.loc[diff.gt(0),'openings1'].sum(),
        lower_start_openings=n.loc[diff.lt(0),'openings0'].sum(),lower_end_openings=n.loc[diff.lt(0),'openings1'].sum(),
        first_postgrad_gain=(n.level_min0.lt(3)&n.level_min1.ge(3)).sum(),first_postgrad_loss=(n.level_min0.ge(3)&n.level_min1.lt(3)).sum(),
        first_bachelor_gain=(n.level_min0.lt(2)&n.level_min1.ge(2)).sum(),first_bachelor_loss=(n.level_min0.ge(2)&n.level_min1.lt(2)).sum())

def records_by_year(d):
    return {int(y):g for y,g in d.groupby('year')}

def run(d):
    annual=records_by_year(d)
    s=d.loc[d.year.ge(2020)&d.eligible]
    all_seven=s.loc[s.groupby('strict').year.transform('nunique').eq(7)]
    pairs=[(2019,2026),(2020,2026),(2021,2026)]+list(pairwise(range(2019,2027)))
    rows=[]
    movements=[]
    for first,last in pairs:
        left,right=annual[first],annual[last]
        keys=['strict','description_only','strict_detailed','title_only','function','coded','office_description']
        for k in keys:
            if k not in ['strict','description_only'] and last-first==1:continue
            t=transition(left,right,k,'all',first,last)
            if t:movements.append(t)
            for w in ['openings','jobs']:
                for metric in ['bachelor_required','postgraduate_required']:
                    result=split(left,right,k,w,metric)
                    if result:rows.append(dict(start=first,end=last,key=k,sample='all',weight=w,metric=metric,**result))
        if last-first>1:
            for name,z in [('tax',d[d.tax]),('non_tax',d[~d.tax]),('notes_excluded',d[~d.note_flag]),
                           ('shorter_text',d.assign(eligible=d.desc.str.len().ge(4)&d.region.ne('')&d.unit_key.ne('')&d.dept_key.ne(''))),
                           ('all_seven',all_seven)]:
                for metric in ['bachelor_required','postgraduate_required','bachelor_effective','postgraduate_effective']:
                    if name=='all_seven' and first<2020:continue
                    left=z.loc[z.year.eq(first)];right=z.loc[z.year.eq(last)]
                    result=split(left,right,'strict','openings',metric)
                    if result:rows.append(dict(start=first,end=last,key='strict',sample=name,weight='openings',metric=metric,**result))
                result=transition(left,right,'strict',name,first,last)
                if result:movements.append(result)
    pd.DataFrame(rows).to_csv('decomposition.csv',index=False)
    pd.DataFrame(movements).to_csv('changes.csv',index=False)
    return rows,movements

def first_last(d):
    results=[]
    for key in ['strict','description_only']:
        eligible=d.loc[d.eligible]
        single=eligible.drop_duplicates(['year',key],keep=False)
        grouped=single.groupby(key)
        ends=grouped.first().join(grouped.last(),lsuffix='0',rsuffix='1')
        x=ends.loc[ends.year0.lt(ends.year1)].copy()
        x['diff']=x.level_min1-x.level_min0
        x['higher']=x['diff'].gt(0)
        x['lower']=x['diff'].lt(0)
        x['gained_ba']=x.level_min0.lt(2)&x.level_min1.ge(2)
        x['lost_ba']=x.level_min0.ge(2)&x.level_min1.lt(2)
        x['gained_post']=x.level_min0.lt(3)&x.level_min1.ge(3)
        x['lost_post']=x.level_min0.ge(3)&x.level_min1.lt(3)
        x['same_major']=x.major0.eq(x.major1)
        x['same_years']=x.experience0.eq(x.experience1)
        x['same_title']=x.title0.eq(x.title1)
        for (start,end),z in x.groupby(['year0','year1']):
            results.append(dict(key=key,start=start,end=end,n=len(z),higher=z.higher.sum(),lower=z.lower.sum(),
               higher_openings=z.loc[z.higher,'openings1'].sum(),lower_openings=z.loc[z.lower,'openings1'].sum(),
               gained_ba=z.gained_ba.sum(),lost_ba=z.lost_ba.sum(),gained_post=z.gained_post.sum(),lost_post=z.lost_post.sum(),
               stable_major_and_years=((z['diff']!=0)&z.same_major&z.same_years).sum(),
               same_title=((z['diff']!=0)&z.same_title).sum()))
    pd.DataFrame(results).to_csv('first_last.csv',index=False)

def main():
    d=classify(extract_all())
    report_annual(d)
    run(d)
    first_last(d)
if __name__=='__main__':main()
