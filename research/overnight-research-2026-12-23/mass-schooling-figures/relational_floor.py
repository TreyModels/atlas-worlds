"""Country-level observable implications of credential escalation in flat formal employment."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, t

OUT = Path(__file__).resolve().parent
KEYS = ['ref_area','source','time','classif1','classif2']
SCHOOL = {'secondary':'CR.MOD.3', 'tertiary':'GER.5T8'}


def read_ilo(path):
    d = pd.read_csv(path, compression='gzip', usecols=KEYS+['sex','obs_value','obs_status'])
    d = d[d.sex.eq('SEX_T') & d.source.str.startswith(('BA:', 'BB:')) & d.obs_status.isna() &
          d.obs_value.ge(0)]
    assert not d.duplicated(KEYS).any()
    return d.set_index(KEYS).obs_value


def extract_raw(raw):
    from textbook_audit import extract
    folder = raw/'relational-floor'
    files = [folder/'occupation.gz',folder/'informal_occupation.gz',folder/'mismatch.gz',
             raw/'comparative-transitions-dec26/sdg202611.zip']
    files.append(folder/'informal_rate.gz')
    total, informal, check = [read_ilo(f) for f in files[:3]]
    rate=read_ilo(files[4])
    # Refuse an invalid negative formal count, permitting only rounding to zero.
    direct = total.rename('all').to_frame().join(informal.rename('informal'),how='inner')
    direct = (direct['all']-direct.informal).rename('formal').to_frame().assign(method='subtraction')
    other=informal.rename('n').to_frame().join(rate.rename('rate'),how='inner')
    other=other[other.rate.between(1,100)&other.n.ge(1)]
    reconstructed=(other.n*(100-other.rate)/other.rate).rename('formal').to_frame().assign(method='rate')
    joined=pd.concat([direct,reconstructed]).reset_index()
    joined = joined[joined.classif1.str.fullmatch(r'OCU_ISCO(08|88)_([1-9]|TOTAL)') &
                    joined.classif2.isin(['EDU_AGGREGATE_'+s for s in ('TOTAL','INT','ADV')])].copy()
    joined = joined[joined.formal.ge(-0.002)].copy()
    joined['formal'] = joined.formal.clip(lower=0)
    wide = joined.pivot(index=KEYS[:4]+['method'], columns='classif2', values='formal').reset_index()
    wide.columns = [str(k).replace('EDU_AGGREGATE_','') for k in wide.columns]
    wide = wide.rename(columns=dict(ref_area='code',time='year',classif1='occupation'))
    confirm = check.xs(('SKN_NORM_TOTAL','IFL_NATURE_FORMAL'),level=('classif1','classif2')).rename('published_formal')
    wide = wide.join(confirm.rename_axis(['code','source','year']),on=['code','source','year'])
    wide['classification']=wide.occupation.str.split('_').str[1]
    wide['occupation']=wide.occupation.str.split('_').str[2]
    norm=check.xs('IFL_NATURE_FORMAL',level='classif2').unstack('classif1')
    norm=norm[['SKN_NORM_TOTAL','SKN_NORM_OVER']].rename(columns={'SKN_NORM_TOTAL':'formal','SKN_NORM_OVER':'overeducated'})
    norm.rename_axis(['code','source','year']).reset_index().to_csv(OUT/'floor_normative_counts.csv',index=False,float_format='%.6f')
    wide.to_csv(OUT/'floor_formal_cells.csv.gz',index=False,float_format='%.6f',compression={'method':'gzip','mtime':0})
    school = extract(files[3],'SDG_DATA_NATIONAL.csv',list(SCHOOL.values()))
    pd.concat([school[k].stack().rename(v) for v,k in SCHOOL.items()],axis=1).rename_axis(
        ['code','year']).reset_index().to_csv(OUT/'floor_schooling.csv',index=False,float_format='%.10g')
    (OUT/'floor_hashes.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},indent=2)+'\n')


def make_windows():
    d = pd.read_csv(OUT/'floor_formal_cells.csv.gz')
    edu = pd.read_csv(OUT/'floor_schooling.csv').set_index(['code','year'])
    rows=[]
    for (code,source,classification,method),g in d.groupby(['code','source','classification','method']):
        years = {y:f.set_index('occupation') for y,f in g.groupby('year')}
        for span in (3,4,5,6,7):
            for y in sorted(years):
                if y+span not in years: continue
                a,b = years[y],years[y+span]
                key='TOTAL'
                if key not in a.index or key not in b.index: continue
                n0,n1 = a.loc[key,'TOTAL'],b.loc[key,'TOTAL']
                if not min(n0,n1)>0 or pd.isna(n1): continue
                row=dict(code=code,source=source,classification=classification,start=y,end=y+span,duration=span,method=method,formal0=n0,formal1=n1,
                         growth=100*(n1/n0-1),check0=a.loc[key,'published_formal'],check1=b.loc[key,'published_formal'])
                common=a.drop(index=key)[['TOTAL','ADV','INT']].add_suffix('0').join(
                    b.drop(index=key)[['TOTAL','ADV','INT']].add_suffix('1'),how='inner').dropna()
                for i in (0,1):
                    total=common[f'TOTAL{i}']
                    cred=common[f'ADV{i}']+common[f'INT{i}']
                    common=common[(total>0)&(cred<=total+0.002)]
                row['groups']=len(common)
                row['coverage0']=common.TOTAL0.sum()/n0
                row['coverage1']=common.TOTAL1.sum()/n1
                row['occupations']=' '.join(common.index.str.replace('OCU_ISCO08_','',regex=False))
                if len(common):
                    w=common.TOTAL0/common.TOTAL0.sum()
                    for stage,fields in [('tertiary',['ADV']),('secondary',['ADV','INT'])]:
                        frac=[common[[v+str(i) for v in fields]].sum(axis=1)/common['TOTAL'+str(i)] for i in (0,1)]
                        row[stage+'_workers']=100*w.dot(frac[1]-frac[0])
                for stage in SCHOOL:
                    for lag in (0,5,8,10):
                        row[stage+str(lag)] = edu[stage].get((code,y+(lag+span-5 if lag else 0)),np.nan)
                rows.append(row)
    norm=pd.read_csv(OUT/'floor_normative_counts.csv')
    for (code,source),g in norm.groupby(['code','source']):
        g=g.set_index('year')
        for y in g.index:
            if y+5 not in g.index: continue
            a,b=g.loc[y],g.loc[y+5]
            if not (a.formal>0 and b.formal>0): continue
            row=dict(code=code,source=source,classification='ILO_normative',method='published',duration=5,start=y,end=y+5,
                     formal0=a.formal,formal1=b.formal,growth=100*(b.formal/a.formal-1))
            row['normative_change']=100*(b.overeducated/b.formal-a.overeducated/a.formal)
            for stage in SCHOOL:
                for lag in (0,5,8,10):
                    row[stage+str(lag)] = edu[stage].get((code,y+lag),np.nan)
            rows.append(row)
    windows=pd.DataFrame(rows)
    windows.to_csv(OUT/'floor_windows.csv',index=False,float_format='%.11g')
    return pd.read_csv(OUT/'floor_windows.csv')


def slope(x,y):
    if len(x)<6 or x.std()<1e-8: return (np.nan,)*4
    X=np.column_stack([np.ones(len(x)),x])
    inv=np.linalg.pinv(X)
    b=inv@y
    h=(X*inv.T).sum(axis=1)
    if max(h)>=1-1e-8: return (np.nan,)*4
    se=np.linalg.norm(inv[1]*(y-X@b)/(1-h))
    half=t.ppf(.975,len(x)-2)*se
    return b[1],b[1]-half,b[1]+half,spearmanr(x,y).statistic


def analyze(windows):
    results,selected=[],[]
    for rule,lo,hi,cov,h,when in [
        ('main',-5,5,.70,3,'latest'),('either_isco',-5,5,.70,3,'latest'),('wider_sources',-5,5,.70,3,'latest'),
        ('flexible_timing',-5,5,.70,3,'latest'),
        ('published_normative',-5,5,.70,3,'latest'),('pre_pandemic',-5,5,.70,3,'latest'),('strict_growth',-2,2,.70,3,'latest'),
        ('wider_growth',-10,10,.70,3,'latest'),('low_positive',0,5,.70,3,'latest'),
        ('high_coverage',-5,5,.90,3,'latest'),('five_year_followup',-5,5,.70,5,'latest'),
        ('earliest',-5,5,.70,3,'earliest'),('fast_growth',10,np.inf,.70,3,'latest'),
        ('any_growth',-np.inf,np.inf,.70,3,'latest')]:
        for stage in SCHOOL:
            equivalent_growth=100*((windows.formal1/windows.formal0)**(5/windows.duration)-1)
            g=windows[equivalent_growth.between(lo,hi)].copy()
            if rule!='flexible_timing': g=g[g.duration.eq(5)]
            if rule not in ('wider_sources','flexible_timing','published_normative'):
                g=g[g.method.eq('subtraction')]
            if rule=='published_normative':
                g=g[g.classification.eq('ILO_normative')].dropna(subset=['normative_change'])
                exposure='normative_change'
            else:
                if rule not in ('either_isco','wider_sources','flexible_timing'): g=g[g.classification.eq('ISCO08')]
                g=g[g.groups.ge(4)&g.coverage0.between(cov,1.002)&g.coverage1.between(cov,1.002)]
                exposure=stage+'_workers'
            if rule=='pre_pandemic': g=g[g.end+h<=2019]
            g=g.dropna(subset=[stage+str(i) for i in (0,5,5+h)])
            g['years_from_five']=(g.duration-5).abs()
            g['is_rate']=g.method.eq('rate')
            g=g.sort_values(['code','years_from_five','end','is_rate','classification','source'],
                ascending=[True,True,when=='earliest',True,True,True]).drop_duplicates('code')
            g['worker_change']=g[exposure]*5/g.duration
            g['school_change']=g[stage+str(5+h)]-g[stage+'5']
            g['prior_change']=g[stage+'5']-g[stage+'0']
            g['school_acceleration']=g.school_change-h/g.duration*g.prior_change
            selected.append(g.assign(rule=rule,stage=stage))
            for measure in ['school_change','school_acceleration']:
                x,y=g.worker_change,g[measure]
                beta,l,u,r=slope(x,y)
                results.append(dict(rule=rule,stage=stage,outcome=measure,systems=len(g),
                    workers_up=sum(x>0),workers_up_two=sum(x>2),school_up=sum(y>0),both_up=sum((x>0)&(y>0)),
                    median_workers=x.median(),median_school=y.median(),slope=beta,low=l,high=u,spearman=r))
    pd.concat(selected).to_csv(OUT/'floor_selected.csv',index=False,float_format='%.10g')
    pd.DataFrame(results).to_csv(OUT/'floor_results.csv',index=False,float_format='%.10g')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    p.add_argument('--from-archive',action='store_true')
    args=p.parse_args()
    if not args.from_archive: extract_raw(args.raw)
    analyze(make_windows())
