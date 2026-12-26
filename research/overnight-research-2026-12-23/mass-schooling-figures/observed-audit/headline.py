"""Re-estimate the 16 economic comparisons on both releases and exactly shared school support."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t

out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
import textbook_audit as model
base=Path(sys.argv[1]);raw=Path(sys.argv[2]);package=Path.home()/'massification_package/massification-2026-11-20'
def get_schools(r):
    return model.extract(r/'comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',model.STAGES)
school=get_schools(raw);obs=get_schools(base/'raw')
g=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset=['Code'])
eci=pd.read_csv(package/'09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings==True')
econ={'log_real_gdp_pc':np.log(g.pivot(index='Code',columns='Year',values='GDP per capita').where(lambda x:x>0)),
      'eci_sitc':eci.pivot(index='country_iso3_code',columns='year',values='eci_sitc'),model.TAX:model.wdi(raw,model.TAX),model.WAGE:model.wdi(raw,model.WAGE)}
rows=[]
def windows(edu,economic):
    frames=[]
    for a in range(2000,2015):
        years=[a-5,a,a+10]
        s=edu.reindex(columns=years).set_axis(['s0','s1','s2'],axis=1)
        e=economic.reindex(columns=years).set_axis(['e0','e1','e2'],axis=1)
        frames.append(s.join(e,how='inner').dropna().rename_axis('code').reset_index().assign(year=a))
    return pd.concat(frames,ignore_index=True).set_index(['code','year'])
for measure,m in econ.items():
    for stage in model.STAGES:
        d0=windows(school[stage],m); d1=windows(obs[stage],m)
        for tag,df in [('published',d0),('survey_or_unflagged',d1),('published_on_identical_cells',d0.loc[d0.index.intersection(d1.index)]),
                       ('survey_on_identical_cells',d1.loc[d1.index.intersection(d0.index)])]:
            d=df.reset_index();d=d[d.groupby('code').code.transform('size')>=2]
            for i,j in [('s','e'),('e','s')]:
                for timing in ['both_baselines','early_only','anchor_only']:
                    f=d.assign(x=d[i+'1']-d[i+'0'],y=d[j+'2']-d[j+'1'],pre=d[j+'1']-d[j+'0'])
                    controls=[i+'0',j+('1' if timing=='anchor_only' else '0')]+(['pre'] if timing=='both_baselines' else [])
                    c=f.code.nunique();n=len(f)
                    rank=np.linalg.matrix_rank(np.column_stack([np.ones(n),f[controls],pd.get_dummies(f[['code','year']].astype(str),drop_first=True)]).astype(float)) if n else 0
                    ok=c>=2 and n>rank+1
                    fit=model.estimate(f[['code','year','x','y',*controls]],controls,True) if ok else {}
                    rows.append(dict(source=tag,stage=stage,economy=measure,direction=i+'_to_'+j,timing=timing,
                                     systems=c,windows=n,**{k:v for k,v in fit.items() if k not in ('systems','windows')},
                                     first_anchor=d.year.min(), last_anchor=d.year.max(),
                                     x_mean=f.x.mean(),x_sd=f.x.std(),y_mean=f.y.mean(),y_sd=f.y.std(),
                                     codes=' '.join(sorted(d.code.unique()))))
result=pd.DataFrame(rows)
for _,idx in result[result.direction=='s_to_e'].groupby(['source','timing']).groups.items():
    f=result.loc[idx].p_slope_zero.fillna(1).sort_values()
    result.loc[f.index,'holm_16']=(f*np.arange(16,0,-1)).cummax().clip(upper=1)
result.to_csv(out/'economic.csv',index=False,float_format='%.9g')
arch=pd.read_csv(out.parent/'textbook_macro_audit.csv').query("version=='reported'")
test=result.query("source=='published' and timing=='both_baselines'").merge(arch,left_on=['economy','direction','stage'],right_on=['outcome','direction','stage'])
assert len(test)==32 and np.allclose(test.estimate_x,test.estimate_y,atol=1e-6)
