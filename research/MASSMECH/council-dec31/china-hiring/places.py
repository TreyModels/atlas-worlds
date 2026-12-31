from pathlib import Path
import re
import json
import numpy as np
import pandas as pd
from linkage import extract_all
from notices import classify

NAMES={'11':'北京','12':'天津','13':'河北','14':'山西','15':'内蒙古','21':'辽宁','22':'吉林','23':'黑龙江',
       '31':'上海','32':'江苏','33':'浙江','34':'安徽','35':'福建','36':'江西','37':'山东','41':'河南',
       '42':'湖北','43':'湖南','44':'广东','45':'广西','46':'海南','50':'重庆','51':'四川','52':'贵州',
       '53':'云南','54':'西藏','61':'陕西','62':'甘肃','63':'青海','64':'宁夏','65':'新疆'}
def locations(v):
    rows=json.loads(Path('cities.json').read_text(encoding='utf-8-sig'))
    prefix={name:code for code,name in NAMES.items()}
    city={}
    for r in rows:
        if r['provinceCode'] not in NAMES:continue
        key=r['name']
        if key in ['市辖区','县','省直辖县级行政区划','自治区直辖县级行政区划']:continue
        city.setdefault(key,set()).add(r['provinceCode'])
    city['莱芜市']={'37'}
    city['那曲地区']={'54'}
    city={k:next(iter(v)) for k,v in city.items() if len(v)==1}
    def match(place):
        seen={code for name,code in prefix.items() if place.startswith(name)}
        branches=[branch for branch in re.split(r'[,，、;；/和及]',place) if branch]
        for branch in branches[1:]:
            seen.update(code for name,code in prefix.items() if branch.startswith(name))
        if len(seen)>1:return '?','multiple'
        for name,code in prefix.items():
            if place.startswith(name):return code,'province_prefix'
        for name,code in city.items():
            if place.startswith(name):return code,'city_prefix'
        return '?','unknown'
    x={place:match(place) for place in v.location.unique()}
    v['province']=v.location.map(lambda s:x[s][0])
    v['source']=v.location.map(lambda s:x[s][1])
    return v

def eligibility(d):
    no_degree=d.degree.eq('无要求')
    conditional=d.degree.eq('与最高学历相对应的学位')
    d['junior_school']=d.school.isin(['大专及以上','大专或本科','仅限大专'])
    d['junior_possible']=d.junior_school & d.degree_min.le(1)
    d['junior_no_degree']=d.junior_school & no_degree
    d['junior_conditional']=d.junior_school & conditional
    d['junior_incompatible']=d.junior_school & d.degree_min.gt(1)
    d['bachelor_possible']=d.bachelor_allowed & d.degree_min.le(2)
    d['bachelor_only']=d.school.eq('仅限本科')
    d['bachelor_up']=d.school.eq('本科及以上')
    d['bachelor_or_masters']=d.school.eq('本科或硕士研究生')
    d['junior_only']=d.school.eq('仅限大专')
    d['junior_up']=d.school.eq('大专及以上')
    d['junior_or_bachelor']=d.school.eq('大专或本科')
    d['graduate_minimum']=d.effective_min.ge(3)
    d['graduate_only']=d.school.isin(['仅限硕士研究生','仅限博士研究生'])
    d['tax_minimum']=d.tax&d.effective_min.ge(2)
    assert (d.junior_school==(d.junior_incompatible | d.junior_no_degree | d.junior_conditional)).all()
    assert (d.bachelor_possible==(d.bachelor_only|d.bachelor_up|d.bachelor_or_masters|d.junior_up|d.junior_or_bachelor)).all()
    return d

SLOTS=['junior_school','junior_possible','junior_no_degree','junior_conditional','junior_incompatible',
       'junior_only','junior_up','junior_or_bachelor','bachelor_possible','bachelor_only','bachelor_up',
       'bachelor_or_masters','graduate_minimum','graduate_only','degree_override','tax_minimum']
def counts(d,keys):
    slot=d[SLOTS].multiply(d.openings,axis=0).astype(int)
    slot['positions']=1
    slot['openings']=d.openings
    slot['tax_openings']=d.openings*d.tax
    slot['tax_junior_possible']=slot.junior_possible*d.tax
    slot['tax_bachelor_possible']=slot.bachelor_possible*d.tax
    groups=pd.concat([d[keys],slot],axis=1).groupby(keys).sum().reset_index()
    return groups

def endpoint(d):
    a=d.loc[d.year.eq(2020)]
    b=d.loc[d.year.eq(2026)]
    v=d.loc[d.year.ge(2020)&d.eligible].copy()
    v['n_yrs']=v.groupby('strict').year.transform('nunique')
    always=set(v.loc[v.n_yrs.eq(7),'strict'])
    total=[]
    movements=[]
    transitions=[]
    for tag,z in [('all',d),('tax',d[d.tax]),('other',d[~d.tax])]:
        for key in ['strict','title_only','description_only']:
            left=z.loc[z.year.eq(2020)&z.eligible]
            right=z.loc[z.year.eq(2026)&z.eligible]
            both=set(left[key])&set(right[key])
            for yr,g in [(2020,z[z.year.eq(2020)]),(2026,z[z.year.eq(2026)])]:
                group=pd.Series(np.where(g[key].isin(both)&g.eligible,'common','outside'),index=g.index)
                if key=='strict':group.loc[g['strict'].isin(always)&g.eligible]='all_seven'
                cells=counts(g.assign(membership=group),['membership'])
                cells['year']=yr;cells['key']=key;cells['sector']=tag
                total.append(cells)
            for field in ['junior_possible','junior_no_degree','bachelor_possible','graduate_minimum']:
                def agg(t):
                    f=t.loc[t[key].isin(both)].copy()
                    f['level_count']=f.openings*f[field]
                    c=f.groupby(key).agg(number=('openings','sum'),eligible=('level_count','sum'))
                    c['p']=c.eligible/c.number
                    return c
                s=agg(left).join(agg(right),lsuffix='0',rsuffix='1')
                common_delta=s.eligible1.sum()-s.eligible0.sum()
                role_shift=((s.p1-s.p0)*(s.number1+s.number0)/2).sum()
                size_shift=((s.number1-s.number0)*(s.p1+s.p0)/2).sum()
                old=z.loc[z.year.eq(2020)&z[field],'openings'].sum()
                new=z.loc[z.year.eq(2026)&z[field],'openings'].sum()
                assert np.isclose(common_delta,role_shift+size_shift)
                movements.append(dict(sector=tag,key=key,field=field,common=len(s),old=old,new=new,change=new-old,
                                common0=s.eligible0.sum(),common1=s.eligible1.sum(),requirements=role_shift,
                                openings=size_shift,outside=new-old-common_delta))
            if key=='strict':
                groups=left.drop_duplicates(key,keep=False).set_index(key).join(right.drop_duplicates(key,keep=False).set_index(key),lsuffix='0',rsuffix='1',how='inner')
                change=groups.level_min1-groups.level_min0
                for label,m in [('higher',change>0),('lower',change<0),('ba_up',groups.level_min0.lt(2)&groups.level_min1.ge(2))]:
                    v1=groups.loc[m]
                    same=lambda field:v1[field+'0'].eq(v1[field+'1']).sum()
                    token=lambda x:x.str.replace(r'[,，、;；。.]','',regex=True)
                    transitions.append(dict(sector=tag,direction=label,cells=len(v1),openings0=v1.openings0.sum(),openings1=v1.openings1.sum(),
                        same_major=same('major'),same_major_no_punctuation=token(v1.major0).eq(token(v1.major1)).sum(),
                        same_experience=same('experience'),same_project=same('project'),same_politics=same('politics'),
                        same_note=same('note'),same_degree=same('degree'),same_openings=same('openings')))
    pd.concat(total,ignore_index=True).to_csv('membership.csv',index=False)
    pd.DataFrame(movements).to_csv('slot-change.csv',index=False)
    pd.DataFrame(transitions).to_csv('other-conditions.csv',index=False)
    t=d.loc[d.eligible&d['strict'].isin(always)&d.year.ge(2020)].copy()
    g=t.groupby(['strict','year']).agg(rows=('openings','size'),low=('level_min','min'),high=('level_min','max'),slots=('openings','sum'))
    s=g.loc[g.groupby(level=0).rows.transform('max').eq(1)].unstack()
    m=s.low
    row=dict(functions=len(m),ever_changed=m.max(axis=1).ne(m.min(axis=1)).sum(),
        temporary_change=(m.max(axis=1).ne(m.min(axis=1))&m.iloc[:,0].eq(m.iloc[:,-1])).sum(),
        ever_ba_change=m.ge(2).nunique(axis=1).gt(1).sum(),ever_grad_change=m.ge(3).nunique(axis=1).gt(1).sum())
    pd.DataFrame([row]).to_csv('persistent.csv',index=False)
    print('Persistent one-to-one functions',row)
    ap=counts(d,['year','province'])
    ap['province_name']=ap.province.map(NAMES).fillna('Unknown')
    ap.to_csv('provincial.csv',index=False)
    q=ap.groupby('year').openings.sum()
    assert q.equals(d.groupby('year').openings.sum())
    print('Location coverage')
    print(d.groupby(['year','source']).openings.sum().unstack().fillna(0))
    print('Unmatched',d.loc[d.province.eq('?'),'location'].value_counts().head(12).to_dict())
    entry=[]
    for (province,sector),g in d.loc[d.year.isin([2020,2026])].groupby(['province','sector']):
        old=g.loc[g.year.eq(2020)]
        new=g.loc[g.year.eq(2026)]
        common=set(old.loc[old.eligible,'strict'])&set(new.loc[new.eligible,'strict'])
        one=old.loc[old.eligible].drop_duplicates('strict',keep=False).set_index('strict')
        two=new.loc[new.eligible].drop_duplicates('strict',keep=False).set_index('strict')
        same=one.join(two,lsuffix='0',rsuffix='1',how='inner')
        row=dict(province=province,sector=sector,common_functions=len(common),unique_functions=len(same),
                 higher=(same.level_min1>same.level_min0).sum(),lower=(same.level_min1<same.level_min0).sum(),
                 raised_bachelor=(same.level_min1.ge(2)&same.level_min0.eq(1)).sum(),
                 lowered_bachelor=(same.level_min1.eq(1)&same.level_min0.ge(2)).sum())
        for year,t in [(2020,old),(2026,new)]:
            selected=t.loc[t.eligible&t['strict'].isin(common)]
            for key,mask in [('all',t.openings.gt(0)),('junior',t.junior_possible),('bachelor',t.bachelor_possible)]:
                row[key+str(year)]=t.loc[mask,'openings'].sum()
                row['common_'+key+str(year)]=t.loc[mask & t.eligible & t['strict'].isin(common),'openings'].sum()
        entry.append(row)
    pd.DataFrame(entry).to_csv('provincial-change.csv',index=False)

def main():
    d=eligibility(locations(classify(extract_all())))
    d['sector']=np.where(d.tax,'tax','non_tax')
    counts(d,['year','sector']).to_csv('slots-by-sector.csv',index=False)
    counts(d,['year']).to_csv('slots.csv',index=False)
    counts(d,['year','province','sector']).to_csv('provincial-sector.csv',index=False)
    endpoint(d)
if __name__=='__main__':main()
