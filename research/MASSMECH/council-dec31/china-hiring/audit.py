"""Aggregate checks on repeated titles and the junior-college threshold."""
import hashlib
from pathlib import Path
import pandas as pd
from linkage import normalize
from prepare_notices import TARGETS,read
from places import eligibility,locations
from notices import classify,normalize_qual

def verify():
    sources=pd.read_csv('notices-sources.csv')
    for row in sources.itertuples():
        blob=Path(row.filename).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==row.sha256
        assert hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()==row.blob_id
    national=pd.read_csv('slots.csv').set_index('year')
    for file in ['provincial','provincial-sector','slots-by-sector']:
        aggregate=pd.read_csv(file+'.csv').groupby('year')[national.columns].sum()
        pd.testing.assert_frame_equal(aggregate,national)
    assert national.openings.sum()==250134 and national.positions.sum()==131550
    assert national.junior_school.equals(national.junior_possible+national.junior_incompatible)
    assert national.junior_possible.equals(national.junior_no_degree+national.junior_conditional)
    assert national.bachelor_possible.equals(national.bachelor_only+national.bachelor_up+national.bachelor_or_masters+national.junior_up+national.junior_or_bachelor)
    assert pd.read_csv('provincial.csv').groupby('year').province.nunique().eq(31).all()

def titles(v):
    rows=[]
    for (y,sector),g in v.groupby(['year','tax']):
        for title,a in g.groupby('title'):
            rows.append(dict(year=y,sector='tax' if sector else 'other',title=title,lines=len(a),
                             openings=a.openings.sum(),distinct_units=a.unit.nunique(),distinct_duties=a.desc.nunique(),
                             junior=a.loc[a.junior_possible,'openings'].sum(),
                             grad_only=a.loc[a.graduate_minimum,'openings'].sum()))
    table=pd.DataFrame(rows)
    table.loc[table.groupby(['sector','title']).lines.transform('max').ge(100)].to_csv('common-titles.csv',index=False)

def upgrades(d):
    same=d[d.year.isin([2020,2026]) & d.eligible].drop_duplicates(['year','strict'],keep=False)
    start=same[same.year.eq(2020)].set_index('strict')
    end=same[same.year.eq(2026)].set_index('strict')
    equal=start.join(end,how='inner',lsuffix='0',rsuffix='1')
    assert len(equal)==894
    q=equal[equal.junior_possible0 & equal.effective_min1.ge(2)].copy()
    assert len(q)==8 and q.province0.eq('63').all() and q.tax0.all()
    assert q.school0.eq('大专及以上').all() and q.school1.eq('本科及以上').all()
    assert q.degree0.eq('无要求').all() and q.degree1.eq('与最高学历相对应的学位').all()
    assert q.duties0.eq('从事税(费)征收管理和服务工作').all() and q.duties1.eq(q.duties0).all()
    assert q.title0.str.startswith('一级行政执法员').all()
    assert q.department_id0.eq('130134').all() and q.department_id1.eq('130134').all()
    rows=[]
    terms=lambda text:set(text.split('、'))
    for unit,g in q.groupby('unit0'):
        overlap=[terms(a)&terms(b) for a,b in zip(g.major0,g.major1)]
        rows.append(dict(unit=unit,functions=len(g),slots_2020=g.openings0.sum(),slots_2026=g.openings1.sum(),
                         major_identical=normalize_qual(g.major0).eq(normalize_qual(g.major1)).sum(),
                         major_overlap=sum(map(bool,overlap)),major_disjoint=sum(not x for x in overlap),
                         removed_local_condition=(g.note0.str.contains('青海省户口或青海省生源') & ~g.note1.str.contains('青海省户口或青海省生源')).sum(),
                         experience_changes=g.experience0.ne(g.experience1).sum(),
                         service_programme_changes=g.project0.ne(g.project1).sum(),
                         new_gender_condition=(~g.note0.str.contains('男性|女性') & g.note1.str.contains('男性|女性')).sum(),
                         codes_2020=';'.join(sorted(g.position_id0)),codes_2026=';'.join(sorted(g.position_id1))))
    pd.DataFrame(rows).to_csv('qinghai-upgrades.csv',index=False)
    local=d[d.unit.isin(q.unit0) & d.year.ge(2020)].copy()
    local['target']=local['strict'].isin(q.index)
    local['jr']=local.junior_possible*local.openings
    local['target_openings']=local.target*local.openings
    local['target_jr']=local.target*local.jr
    local['target_lines']=local.target.astype(int)
    local.groupby(['unit','year']).agg(lines=('openings','size'),slots=('openings','sum'),junior=('jr','sum'),
                     linked_lines=('target_lines','sum'),linked_slots=('target_openings','sum'),linked_junior=('target_jr','sum')).reset_index().to_csv('qinghai-offices.csv',index=False)
def main():
    verify()
    from linkage import extract_all
    v=eligibility(locations(classify(extract_all())))
    titles(v)
    upgrades(v)
if __name__=='__main__':main()
