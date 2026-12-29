import pandas as pd
from pathlib import Path
import hashlib
import classify as c

def verify():
    design=Path('design.md').read_bytes()
    assert hashlib.sha256(design).hexdigest()==Path('design.sha256').read_text().split()[0]
    coverage = pd.read_csv('coverage.csv')
    annual = pd.read_csv('annual_main.csv')
    floors = pd.read_csv('floors_main.csv')
    assert coverage.posts.sum()==2474
    assert coverage.raw_titles.sum()==34271
    assert coverage.unique_ads.sum()==34220
    assert coverage.in_sample.sum()==32559
    assert (annual.n==coverage.in_sample).all()
    assert (annual.n==floors.drop(columns='year').sum(axis=1)).all()
    assert (annual.college==annual.degree+annual.level).all()
    assert (annual.shs==floors.senior_complete).all()
    assert annual.literal_grade.sum()==0
    assert annual.shs.iloc[4:].sum()==71
    assert annual.shs_mention.iloc[4:].sum()==266
    assert annual.junior.iloc[4:].sum()==12
    assert annual.n.iloc[4:].sum()==17495
    assert pd.read_csv('sources.csv').posts.sum()==2474
    assert len(pd.read_csv('posts.csv'))==2474
    assert pd.read_csv('cells.csv').ads.sum()==32559
    assert pd.read_csv('crosswalk.csv').ads.sum()==32559
    pairs = pd.read_csv('matched.csv')
    assert len(pairs)==299
    assert pairs.firm_id.nunique()==109
    assert pairs.pre_n.sum()==615 and pairs.post_n.sum()==1768
    assert (pairs.post_shs>0).sum()==1
    assert (pairs.post_shs_mention>0).sum()==5
    assert (pairs.pre_high.eq(1)&pairs.post_shs.gt(0)).sum()==0
    assert (pairs.pre_high==1).sum()==40
    assert pairs.loc[pairs.pre_high==1,'firm_id'].nunique()==24
    assert (pairs.pre_high.eq(1)&pairs.post_high.gt(0)).sum()==35
    assert (pairs.pre_high.eq(1)&pairs.post_high.eq(1)).sum()==26
    assert (pairs.pre_high.eq(1)&pairs.post_college.gt(0)).sum()==0
    assert (pairs.pre_high.eq(1)&pairs.post_college.eq(1)).sum()==0
    stats=pd.read_csv('comparisons.csv')
    for outcome in ['college','degree','narrow_degree','level','high','shs']:
        chosen=stats[(stats['sample']=='main')&(stats.comparison=='post')&(stats.outcome==outcome)]
        cell=chosen[(chosen.unit=='cell')&(chosen.weights=='equal')].iloc[0]
        assert abs(cell.change-(pairs['post_'+outcome]-pairs['pre_'+outcome]).mean())<0.000002
        group=chosen[chosen.unit=='occupation'].iloc[0]
        groups=pd.read_csv('groups.csv')
        g=groups[groups.occupation.isin([1,2,3,4,5,7,8,9])]
        pre=g[g.period=='pre'].set_index('occupation')
        post=g[g.period=='post'].set_index('occupation')
        calculated=(pre.n*(post[outcome]/post.n-pre[outcome]/pre.n)).sum()/pre.n.sum()
        assert abs(group.change-calculated)<0.000002
    for text,expected in [('at least senior high school graduate','senior_complete'),
                           ('high school graduate or college level','generic_complete'),
                           ('at least junior high school completed','junior_complete'),
                           ('college level or vocational graduate','trade'),
                           ('preferably college graduate','preference_only'),
                           ('graduate of any 4 year course or its equivalent experience','experience_waiver'),
                           ('college level or graduate of senior high school','senior_complete'),
                           ('at least high school / senior high school graduate','generic_complete'),
                           ('college graduate','degree')]:
        assert c.education(text)['floor']==expected,text
    print('Verified coverage, classification counts, overlap, weighted comparisons and rule checks.')
if __name__=='__main__':
    verify()
