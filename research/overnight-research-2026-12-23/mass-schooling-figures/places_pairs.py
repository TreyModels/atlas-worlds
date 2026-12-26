"""Construct outcome-blind country pairs and compare girls' secondary completion and school provision."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix
from scipy.stats import t

OUT = Path(__file__).resolve().parent

STAGES = {'lower':(18,14,'CR.MOD.2.F','20164','20064','SAP.2'),
          'upper':(21,17,'CR.MOD.3.F','20170','20070','SAP.3')}


def build_inputs(raw):
    from textbook_audit import extract

    files = [OUT/'feedback_cohorts.csv',raw/'comparative-transitions-dec26/sdg202611.zip',
             raw/'astra-inputs/OPRI-202602.zip']
    mothers = pd.read_csv(files[0])
    completions = extract(files[1],'SDG_DATA_NATIONAL.csv',[s[2] for s in STAGES.values()])
    complete_rows = []
    for stage, (_, _, key, *_) in STAGES.items():
        panel = completions[key].reindex(mothers.code.unique())
        values = panel.rename_axis(index='code', columns='year').stack().rename('percent').reset_index()
        complete_rows.append(values.assign(stage=stage, series=key))
    pd.concat(complete_rows).to_csv(OUT/'places_education_observations.csv', index=False, float_format='%.12g')
    keys = ['20182','20082']+[key for s in STAGES.values() for key in s[3:]]
    supplies = extract(files[2],'OPRI_DATA_NATIONAL.csv',keys)
    rows,observations = [],[]
    for start,end,measure in [(1970,1990,'post'),(1980,1995,'post'),(1970,1990,'lifetime')]:
        older,younger = [mothers[mothers.year.eq(y)].set_index('code') for y in (start,end)]
        d = older[['region','primary','base_income',measure]].rename(columns={'primary':'primary0',measure:'f0'}).copy()
        d['primary'] = younger.primary-d.primary0
        d['fewer'] = d.f0-younger[measure]
        for stage,(out_age,seat_age,indicator,teacher,roll,ages) in STAGES.items():
            eyears = [y+5+out_age for y in (start,end)]
            d[stage+'0'] = completions[indicator][eyears[0]]
            d[stage] = completions[indicator][eyears[1]]-d[stage+'0']
            for label,key in [('teachers','20182'),('stage_staff',teacher),('stage_pupils',roll),
                              ('all_pupils','20082'),('age',ages)]:
                endpoints = []
                for y in (start,end):
                    target = y+5+seat_age
                    w = supplies[key].reindex(index=d.index,columns=range(target-1,target+2))
                    w = w.where(w>0)
                    endpoints.append(w.median(axis=1))
                    z = w.rename_axis(index='code',columns='observed_year').stack().rename('value').reset_index()
                    observations.append(z.assign(stage=stage,series=key,target=target))
                d[stage+'_'+label] = np.log(endpoints[1]/endpoints[0])
        cols=['primary0','primary','f0','fewer','base_income','lower0','upper0','lower','upper']
        d['status'] = 'eligible'
        d.loc[d.primary.le(0),'status']='no primary gain'
        d.loc[d.fewer.le(0),'status']='no fertility decline'
        d.loc[d[cols].isna().any(axis=1),'status']='missing core record'
        rows.append(d.rename_axis('code').reset_index().assign(start=start,end=end,measure=measure))
    # A separate check with DHS-reported near-completed fertility. Survey dates vary by system.
    survey_file=OUT/'feedback_pairs.csv'
    files.append(survey_file)
    d=pd.read_csv(survey_file).query('method=="survey_long" and measure=="reported"').set_index('code')
    d=d[['region','year','end','primary0','primary','f0','fewer','base_income']].rename(
        columns={'year':'survey_first','end':'survey_last'}).copy()
    for stage,(out_age,seat_age,indicator,teacher,roll,ages) in STAGES.items():
        for code,r in d.iterrows():
            dates=[int(r.survey_first),int(r.survey_last)]
            school=completions[indicator].reindex(index=[code],columns=[v-18+out_age for v in dates]).iloc[0]
            d.loc[code,stage+'0']=school.iloc[0]
            d.loc[code,stage]=school.iloc[1]-school.iloc[0]
            for label,key in [('teachers','20182'),('stage_staff',teacher),('stage_pupils',roll),('all_pupils','20082'),('age',ages)]:
                ends=[]
                for v in dates:
                    target=v-18+seat_age
                    w=supplies[key].reindex(index=[code],columns=range(target-1,target+2)).iloc[0]
                    w=w[w>0]
                    ends.append(w.median() if len(w) else np.nan)
                    if len(w):
                        observations.append(pd.DataFrame({'code':code,'observed_year':w.index,'value':w.values,
                                                          'stage':stage,'series':key,'target':target}))
                d.loc[code,stage+'_'+label]=np.log(ends[1]/ends[0])
    d['status']='eligible'
    d.loc[d.primary.le(0),'status']='no primary gain'
    d.loc[d.fewer.le(0),'status']='no fertility decline'
    d.loc[d[cols].isna().any(axis=1),'status']='missing core record'
    rows.append(d.reset_index().assign(start=0,end=0,measure='reported_DHS'))
    data=pd.concat(rows,ignore_index=True)
    data.to_csv(OUT/'places_country_inputs.csv',index=False,float_format='%.12g')
    pd.concat(observations).drop_duplicates().to_csv(OUT/'places_resource_observations.csv',index=False,float_format='%.12g')
    (OUT/'places_input_hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                                                            for p in files},indent=2)+'\n')
    return data


def match(d,caliper,same_region,staff_caliper=None,strict=True):
    d=d.sort_values('code').reset_index(drop=True)
    edges=[]
    fertility_limit=1. if d.measure.iloc[0]=='post' else 1.5
    fields=['primary','primary0','f0','lower0','upper0','base_income']
    values=d[fields].to_numpy()
    fewer=d.fewer.to_numpy()
    regions=d.region.to_numpy()
    staff=d[staff_caliper].to_numpy() if staff_caliper else None
    scale=np.array([caliper,20,fertility_limit,20,20,1])
    survey=d.measure.iloc[0]=='reported_DHS'
    if survey:
        starts,ends=d.survey_first.to_numpy(),d.survey_last.to_numpy()
    for i in range(len(d)):
        dif=np.abs(values-values[i])
        allowed=(np.arange(len(d))>i)&(dif[:,0]<=caliper)&(np.abs(fewer-fewer[i])>=.30)
        if strict:
            allowed &= (dif[:,1:5]<=scale[1:5]).all(axis=1)
        if survey:
            allowed &= (np.abs(starts-starts[i])<=5)&(np.abs(ends-ends[i])<=5)
        if same_region:
            allowed &= regions==regions[i]
        if staff is not None:
            allowed &= np.abs(staff-staff[i])<=.20
        for j in np.flatnonzero(allowed):
            edges.append((i,j,np.sum((dif[j]/scale)**2)))
    if not edges: return pd.DataFrame()
    ij=np.array([(i,j) for i,j,_ in edges])
    m=len(edges)
    A=csc_matrix((np.ones(2*m),(ij.T.ravel(),np.tile(np.arange(m),2))),shape=(len(d),m))
    limits=LinearConstraint(A,0,1)
    options=dict(integrality=np.ones(m),bounds=Bounds(0,1),options={'mip_rel_gap':0})
    best=milp(-np.ones(m),constraints=limits,**options)
    assert best.success
    count=round(-best.fun)
    solution=milp(np.array([z[2] for z in edges]),constraints=[limits,LinearConstraint(np.ones(m),count,count)],**options)
    assert solution.success
    rows=[]
    for idx in np.flatnonzero(solution.x>.5):
        i,j,_=edges[idx]
        a,b=d.iloc[i],d.iloc[j]
        if a.fewer<b.fewer: a,b=b,a
        row=dict(high=a.code,low=b.code,region_high=a.region,region_low=b.region)
        for key in ['primary','primary0','f0','fewer','lower0','upper0','base_income','lower','upper',
                    *[s+'_'+k for s in STAGES for k in ['teachers','stage_staff','stage_pupils','all_pupils','age']]]:
            row[key]=a[key]-b[key]
        rows.append(row)
    out=pd.DataFrame(rows)
    assert len(set(out.high)|set(out.low))==2*len(out)
    assert out.primary.abs().max()<=caliper and out.fewer.min()>=.30
    return out


def intercept(d,controls):
    n=len(d)
    if not controls and n<=1:
        return d.y.mean(),np.nan,np.nan
    if controls and n<=len(controls)+3: return (np.nan,)*3
    X=np.column_stack([np.ones(n),d[controls]])
    if np.linalg.matrix_rank(X)<X.shape[1]: return (np.nan,)*3
    inv=np.linalg.pinv(X)
    beta=inv@d.y
    if not controls:
        half=t.ppf(.975,n-1)*d.y.std(ddof=1)/np.sqrt(n)
    else:
        leverage=(X*inv.T).sum(axis=1)
        if leverage.max()>=.999999: return beta[0],np.nan,np.nan
        half=t.ppf(.975,n-X.shape[1])*np.linalg.norm(inv[0]*(d.y-X@beta)/(1-leverage))
    return beta[0],beta[0]-half,beta[0]+half


def country_comparison(data):
    """Keep every eligible system with staff observations; compare nested fits on the same rows."""
    rows=[]
    for (start,end,measure),pool in data.query('status=="eligible"').groupby(['start','end','measure']):
        for stage in STAGES:
            d=pool.dropna(subset=[stage+'_teachers'])
            if len(d)<18: continue
            for add_staff in [False,True]:
                cols=['fewer','primary','primary0','f0',stage+'0','base_income']
                if measure=='reported_DHS':
                    cols+=['survey_first','survey_last']
                if add_staff:
                    cols.append(stage+'_teachers')
                regions=pd.get_dummies(d.region,drop_first=True,dtype=float)
                X=np.column_stack([np.ones(len(d)),d[cols],regions])
                inv=np.linalg.pinv(X)
                beta=inv@d[stage]
                residual=d[stage].to_numpy()-X@beta
                h=(X*inv.T).sum(axis=1)
                use=1-h>1e-8
                assert np.max(np.abs(inv[1,~use]),initial=0)<1e-7
                se=np.linalg.norm(inv[1,use]*residual[use]/(1-h[use]))
                half=t.ppf(.975,len(d)-np.linalg.matrix_rank(X))*se
                rows.append(dict(start=start,end=end,measure=measure,stage=stage,include_secondary_staff=add_staff,
                                 systems=len(d),points_per_fewer_birth=beta[1],low=beta[1]-half,high=beta[1]+half))
    pd.DataFrame(rows).to_csv(OUT/'places_country_regressions.csv',index=False,float_format='%.10g')


def analyze(data):
    summary,ledger,roster=[],[],[]
    for (start,end,measure),all_rows in data.groupby(['start','end','measure']):
        eligible=all_rows.query('status=="eligible"')
        designs=[('main',3,False,eligible),('primary_within_1',1,False,eligible),
            ('same_region',3,True,eligible),('staff_observed',3,False,eligible.dropna(subset=['lower_teachers','upper_teachers'])),
            ('stage_staff_observed',3,False,eligible.dropna(subset=['lower_stage_staff','upper_stage_staff']))]
        for st in STAGES:
            available=eligible.dropna(subset=[st+'_teachers'])
            designs.extend([(st+'_staff_available',3,False,available),
                            (st+'_staff_close',3,False,available),
                            (st+'_staff_relaxed_baselines',3,False,available)])
        for design,caliper,regional,pool in designs:
            staff_caliper=design.split('_')[0]+'_teachers' if design.endswith('_staff_close') else None
            pairs=match(pool,caliper,regional,staff_caliper,strict=not design.endswith('relaxed_baselines')) if len(pool) else pd.DataFrame()
            tags=dict(start=start,end=end,measure=measure,design=design)
            used=set() if pairs.empty else set(pairs.high)|set(pairs.low)
            roster.extend(dict(**tags,code=r.code,status=r.status if r.status!='eligible' else
                               ('matched' if r.code in used else 'no resource coverage for design' if
                                r.code not in set(pool.code) else 'unmatched under calipers and optimization'))
                          for r in all_rows.itertuples())
            if pairs.empty: continue
            ledger.append(pairs.assign(**tags))
            for stage in STAGES:
                if design.startswith(('lower_','upper_')) and not design.startswith(stage+'_'):
                    continue
                for resource in ['none','teachers','stage_staff','stage_pupils','all_pupils']:
                    f=pairs.assign(y=pairs[stage],initial=pairs[stage+'0'],agegap=pairs[stage+'_age'])
                    if resource=='none':
                        specs={'core':[],'baseline':['initial','primary','f0']}
                    else:
                        f=f.assign(resourcegap=f[stage+'_'+resource]).dropna(subset=['resourcegap'])
                        specs={'same_pairs':[],'equal_growth':['resourcegap'],
                               'equal_growth_and_initial':['resourcegap','initial']}
                        if resource in ['teachers','stage_staff']:
                            specs['equal_growth_initial_age']=['resourcegap','initial','agegap']
                    for spec,c in specs.items():
                        g=f.dropna(subset=c+['y'])
                        if len(g)==0: continue
                        beta,lo,hi=intercept(g,c)
                        summary.append(dict(**tags,stage=stage,resource=resource,spec=spec,pairs=len(g),
                            favored=int((g.y>0).sum()),mean_fertility_gap=g.fewer.mean(),
                            mean_primary_gap=g.primary.mean(),mean_abs_primary_gap=g.primary.abs().mean(),
                            mean_baseline_gap=g.initial.mean(),median_gain_gap=g.y.median(),estimate=beta,low=lo,high=hi,
                            min_resource_gap=g.resourcegap.min() if resource!='none' else np.nan,
                            max_resource_gap=g.resourcegap.max() if resource!='none' else np.nan))
    for name,df in [('matches',pd.concat(ledger)),('estimates',pd.DataFrame(summary)),('roster',pd.DataFrame(roster))]:
        df.to_csv(OUT/f'places_{name}.csv',index=False,float_format='%.10g')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    p.add_argument('--from-archive',action='store_true',help='Run the match using the published country inputs.')
    args=p.parse_args()
    if not args.from_archive: build_inputs(args.raw)
    data=pd.read_csv(OUT/'places_country_inputs.csv')
    analyze(data)
    country_comparison(data)
