"""National generational links in girls' attainment, fertility and later completion."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student
from textbook_audit import OUT, extract

WPP = 'WPP2024_Fertility_by_Age5.csv.gz'
URLS = {
    WPP: 'https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/'+WPP,
    'dhs_totals.json':'https://api.dhsprogram.com/rest/dhs/data?indicatorIds=FE_FRTY_W_MNC&perpage=5000&f=json',
    'dhs_surveys.json':'https://api.dhsprogram.com/rest/dhs/surveys?surveyType=DHS&perpage=5000&f=json',
    'dhs_codes.json':'https://api.dhsprogram.com/rest/dhs/countries?perpage=500&f=json'}
SCHOOL = ['primary','secondary','male_primary','male_secondary']
OUTCOMES = ['lower','upper']


def schooling(folder, inputs):
    pieces = []
    for sex,prefix in [('F',''),('M','male_')]:
        path = folder/f'BL2013_{sex}_v2.2.csv'
        inputs.append(path)
        d = pd.read_csv(path).query('agefrom==20 and ageto==24').copy()
        d[prefix+'primary'] = d.lpc+d.ls+d.lh
        d[prefix+'secondary'] = d.lsc+d.lh
        cols = [prefix+'primary',prefix+'secondary']
        d = d.rename(columns={'WBcode':'code','region_code':'region'})
        d.loc[d.country.eq('Republic of Moldova'),'code'] = 'MDA'
        d.loc[d.country.eq('Serbia'),'code'] = 'SRB'
        for col in cols:
            d[col] = d[col].where(d[col].between(0,100.015)).clip(upper=100)
        pieces.append(d.set_index(['code','year','region'])[cols])
    s = pd.concat(pieces,axis=1).reset_index()
    assert not s.duplicated(['code','year']).any()
    assert s[SCHOOL].min().min()>=0 and s[SCHOOL].max().max()<=100.05
    return s


def cohort_fertility(path):
    pieces = []
    for chunk in pd.read_csv(path,usecols=['ISO3_code','Time','AgeGrpStart','ASFR','Variant'],
                             chunksize=250000,low_memory=False):
        pieces.append(chunk.loc[chunk.ISO3_code.notna() & chunk.Time.le(2023) &
                                chunk.AgeGrpStart.between(15,45) & chunk.Variant.eq('Medium')])
    data = pd.concat(pieces)
    wide = data.pivot(index='ISO3_code',columns=['AgeGrpStart','Time'],values='ASFR')
    rows = []
    for anchor in range(1950,2011,5):
        # Average five birth years. Within an age band use its annual rate at each age.
        def births(lo,hi):
            keys = [(5*(age//5),year+age) for year in range(anchor-24,anchor-19) for age in range(lo,hi+1)]
            return wide.reindex(columns=pd.MultiIndex.from_tuples(keys)).sum(axis=1,min_count=len(keys))/5000
        rows.append(pd.DataFrame(dict(post=births(25,39),lifetime=births(15,49),
                                      early=births(15,24),late=births(40,49),year=anchor)))
    return pd.concat(rows).rename_axis('code').reset_index()


def lookup(series, frame, year):
    index = pd.MultiIndex.from_arrays([frame.code,year],names=['code','year'])
    return series.reindex(index).to_numpy()


def with_youth(frame, child_birth, child, gdp, early_year):
    d = frame.copy()
    # Midpoints of the modelled UIS completion reference ages, approximated globally.
    for level,age in [('lower',18),('upper',21)]:
        d[level] = lookup(child[level],d,child_birth+age)
        d[level+'_year'] = child_birth+age
        d[level+'_prior'] = d[level]-lookup(child[level],d,child_birth+age-5)
    d['base_income'] = np.log(lookup(gdp,d,early_year))
    return d


def dhs_cohorts(raw, school, child, gdp):
    def records(name):
        doc = json.loads((raw/name).read_bytes())
        assert int(doc['TotalPages'])==1 and len(doc['Data'])==doc['RecordCount']
        return pd.DataFrame(doc['Data'])
    iso = records('dhs_codes.json').set_index('DHS_CountryCode').ISO3_CountryCode
    d = records('dhs_totals.json').query('SurveyType=="DHS" and IsTotal==1').copy()
    assert d.IndicatorId.eq('FE_FRTY_W_MNC').all()
    metadata = records('dhs_surveys.json').set_index('SurveyId')
    d['all_women'] = d.SurveyId.map(metadata.UniverseOfWomen).eq('All Women')
    d['code'] = d.DHS_CountryCode.map(iso)
    d = d[d.code.isin(school.code)].rename(columns={'SurveyYear':'year','Value':'reported'})
    d['reported'] = pd.to_numeric(d.reported)
    d = d.merge(school[['code','region']].drop_duplicates(),on='code',validate='many_to_one')
    assert not d.duplicated(['code','year']).any()
    for col in SCHOOL:
        # For women aged 40..49 at interview, their age-22 observation was 18..27 years back.
        vals = []
        for code,group in d.groupby('code'):
            education = school[school.code.eq(code)].sort_values('year')
            values = [np.mean(np.interp(y-np.arange(18,28),education.year,education[col],
                                        left=np.nan,right=np.nan)) for y in group.year]
            vals.append(pd.Series(values,index=group.index))
        d[col] = pd.concat(vals)
    # Round 44.5 - 27 to 18 years before interview. School records concern all residents.
    return with_youth(d,d.year-18,child,gdp,d.year-37)


def differences(frame, method, birth_var, gap=5):
    eligible = ['code','region','year','primary','secondary',birth_var,'lower','upper','base_income']
    # Use common support of both outcomes when choosing the longest DHS pair.
    if method.startswith('survey_'):
        frame = frame.dropna(subset=eligible).sort_values(['code','year'])
        a = frame.drop_duplicates('code').set_index('code')
        b = frame.drop_duplicates('code',keep='last').set_index('code')
        which = (b.year-a.year)>=10
        a,b = a[which],b[which]
    else:
        a = frame.set_index(['code','year']).sort_index()
        b = frame.assign(year=frame.year-gap).set_index(['code','year']).reindex(a.index)
        yr = a.index.get_level_values('year')
        if method.startswith('global_long'):
            a,b = a[yr==1970],b[yr==1970]
        a = a.assign(year=a.index.get_level_values('year')).reset_index(level='year',drop=True)
        b = b.assign(year=a.year.to_numpy()+gap).reset_index(level='year',drop=True)
    out = a[['region','year','base_income']].copy()
    for field in ['fertility_prior','lower_prior','upper_prior']:
        if field in a:
            out[field] = a[field]
    out['end'] = b.year.to_numpy()
    out['span'] = out.end-out.year
    for col in [*SCHOOL,*OUTCOMES,birth_var]:
        out[col+'0'] = a[col]
        out[col] = b[col].to_numpy()-a[col]
    out['fewer'] = -out[birth_var]
    out['f0'] = out[birth_var+'0']
    return out.reset_index().dropna(subset=['fewer'])


def linear(d,x,y,controls,categories,cluster):
    cols = [np.ones((len(d),1)),d[controls].to_numpy()]
    cols.extend(pd.get_dummies(d[k].astype(str),drop_first=True,dtype=float).to_numpy() for k in categories)
    z = np.column_stack(cols)
    xy = d[[x,y]].to_numpy()
    b,_,rank,_ = np.linalg.lstsq(z,xy,rcond=None)
    u,v = (xy-z@b).T
    coef = u@v/(u@u)
    res = v-coef*u
    if cluster:
        groups = d.code.nunique()
        score = pd.Series(u*res).groupby(d.code.to_numpy()).sum()
        se = np.linalg.norm(score)/(u@u)*np.sqrt(groups/(groups-1)*(len(d)-1)/(len(d)-rank-1))
        df = groups-1
    else:
        mat = np.column_stack([z,u])
        h = (mat*np.linalg.pinv(mat).T).sum(axis=1)
        ok = 1-h>1e-8
        se = np.linalg.norm(u[ok]*res[ok]/(1-h[ok]))/(u@u)
        df = len(d)-rank-1
    return coef,se,df


def fit(frame, method, birth_var, variant, stage, outcome):
    d = frame.copy()
    within = method=='global_five'
    d['x'] = d[stage]/10
    d['boys'] = d['male_'+stage]/10
    d['regperiod'] = d.region+' '+d.year.astype(str)
    ca = ['base_income',stage+'0','f0']
    cb = [*ca,outcome+'0']
    cat = ['code','year'] if within else ['region']
    if method.startswith('survey_'):
        ca += ['year','span']
        cb += ['year','span']
    if variant=='prior_trends':
        ca+=['fertility_prior']
        cb+=['fertility_prior',outcome+'_prior']
    if variant=='boys':
        ca+=['boys']; cb+=['boys']
    if variant=='regional_period':
        cat = ['code','regperiod']
    if variant=='changes_common':
        d = d.dropna(subset=ca+cb)
    if variant in ['changes_only','changes_common']:
        ca,cb = [],[]
    d = d.dropna(subset=['x','fewer',outcome,*ca,*cb,*cat])
    if within:
        d = d[d.groupby('code').code.transform('size')>=2]
    if len(d)<20: return []
    slopes = {}
    for leg,x,y,controls in [('school_to_fewer','x','fewer',ca),
                             ('fewer_to_school','fewer',outcome,[*cb,'x']),
                             ('school_to_school','x',outcome,cb)]:
        slopes[leg] = linear(d,x,y,controls,cat,within)
    rows = []
    for leg,(coef,se,df) in slopes.items():
        half = student.ppf(.975,df)*se
        rows.append(dict(method=method,fertility=birth_var,variant=variant,stage=stage,outcome=outcome,
                         leg=leg,systems=d.code.nunique(),pairs=len(d),estimate=coef,low=coef-half,high=coef+half,
                         p_positive=student.sf(coef/se,df)))
    # Intersection-union test of two positive links; either null makes the chain null.
    pjoint = max(q['p_positive'] for q in rows[:2])
    for q in rows:
        q['p_both_positive'] = pjoint
    return rows


def main(raw):
    folder = raw/'comparative-transitions-dec26'
    cache = raw/'fertility-feedback'
    inputs = [cache/name for name in URLS]
    s = schooling(folder,inputs)
    zipfile = folder/'sdg202611.zip'
    sdg = extract(zipfile,'SDG_DATA_NATIONAL.csv',['CR.MOD.2','CR.MOD.3'])
    child = {level:sdg[key].rename_axis(index='code',columns='year').stack() for level,key in
             [('lower','CR.MOD.2'),('upper','CR.MOD.3')]}
    income = next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))
    gdp = pd.read_csv(income).dropna(subset=['Code']).rename(columns={'Code':'code','Year':'year'}).set_index(['code','year'])['GDP per capita']
    inputs += [income,zipfile]
    fert = cohort_fertility(cache/WPP)
    s = s.merge(fert,on=['code','year'],validate='one_to_one')
    d = with_youth(s,s.year+5,child,gdp,s.year-15)
    survey = dhs_cohorts(cache,s,child,gdp)
    widefile = raw/'upper-secondary-mechanisms-dec26/wide_apr2026.csv'
    inputs.append(widefile)
    fields = ['comp_lowsec_v2','comp_upsec_v2']
    cols = ['iso_code','year','survey','category']+[k+suf for k in fields for suf in ['_m','_no']]
    obs = pd.read_csv(widefile,encoding='latin1',usecols=cols,low_memory=False)
    obs = obs.query('survey=="DHS" and category=="Total"').rename(columns={'iso_code':'code'})
    for field,outcome in zip(fields,OUTCOMES):
        obs[outcome]=100*obs[field+'_m'].where(obs[field+'_no']>=100)
    observed = survey.drop(columns=OUTCOMES).merge(obs[['code','year',*OUTCOMES]],on=['code','year'],
                                                   validate='one_to_one')
    alt = with_youth(s,s.year+10,child,gdp,s.year-15)
    oldtfr=raw/'education-onset/history/fertility.csv'
    inputs.append(oldtfr)
    national=pd.read_csv(oldtfr).dropna(subset=['Code']).set_index(['Code','Year'])['Total fertility rate']
    for panel in [d,alt]:
        panel['fertility_prior']=lookup(national,panel,panel.year-15)-lookup(national,panel,panel.year-10)
    windows,rows = [],[]
    for method,source,gap,measures in [('global_five',d,5,['post','lifetime']),
                                       ('global_long',d,20,['post','lifetime']),
                                       ('global_long_later_birth',alt,20,['post']),
                                       ('survey_long',survey,None,['reported']),
                                       ('survey_allwomen',survey[survey.all_women],None,['reported']),
                                       ('survey_observed',observed,None,['reported'])]:
        for measure in measures:
            f = differences(source,method,measure,gap)
            windows.append(f.assign(method=method,measure=measure))
            for variant in ['base','changes_only','changes_common','boys']+(['prior_trends'] if method.startswith('global') else [])+(['regional_period'] if method=='global_five' else []):
                for stage in SCHOOL[:2]:
                    for level in OUTCOMES:
                        rows.extend(fit(f,method,measure,variant,stage,level))
            if method=='global_long' and measure=='post':
                for region in sorted(f.region.unique()):
                    omit=fit(f[f.region.ne(region)],method,measure,'base','primary','lower')
                    rows.extend(dict(q,variant='omit '+region) for q in omit)
    estimates = pd.DataFrame(rows)
    family = ['method','fertility','variant']
    chains = estimates.query('leg=="school_to_fewer"').copy()
    def holm(p):
        ordered=p.sort_values()
        return (ordered*np.arange(len(p),0,-1)).cummax().clip(upper=1).reindex(p.index)
    chains['holm_both'] = chains.groupby(family).p_both_positive.transform(holm)
    estimates = estimates.merge(chains[[*family,'stage','outcome','holm_both']],on=[*family,'stage','outcome'],validate='many_to_one')
    for name,frame in [('estimates',estimates),('pairs',pd.concat(windows,ignore_index=True)),
                       ('survey',survey[['code','region','year','SurveyId','reported',*SCHOOL,*OUTCOMES,'base_income']]),
                       ('observed',observed[['code','region','year','SurveyId','reported',*OUTCOMES,'all_women']]),
                       ('cohorts',d)]:
        frame.to_csv(OUT/f'feedback_{name}.csv',index=False,float_format='%.9g')
    (OUT/'feedback_inputs.json').write_text(json.dumps({p.name:dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                                                            url=URLS.get(p.name)) for p in inputs},indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    main(parser.parse_args().raw)
