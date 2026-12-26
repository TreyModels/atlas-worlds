"""Share national source inputs, restore archived draws and build auxiliary imputations."""
from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd
from scipy.special import logit

out = Path(__file__).resolve().parent
archive = out.parent/'observed-audit'
sys.path.insert(0,str(archive))
import impute

def build_draws(panel, target, features, label, seed):
    years = np.arange(panel.year.min(),panel.year.max()+1)
    impute.YEARS = years
    data = {}
    for code, rows in panel.groupby('code'):
        q = rows.set_index('year').reindex(years)
        rate = target == 'primary_survey'
        y = q[target].where(q[target].between(0,100) if rate else q[target]>0).to_numpy()
        idx = np.flatnonzero(np.isfinite(y))
        if len(idx)<2:
            continue
        design = [(years-2000)/10]
        for field in features:
            for lag in [-6,-3,0,3,6]:
                # Completion in survey year y refers roughly to cohort year y-4.
                a = q[field].shift(-(lag-4 if rate else lag))
                z = np.log(a.where(a>0))
                design.extend([z.fillna(0).to_numpy()/10,z.isna().to_numpy(dtype=float)])
        latent = logit((y+.1)/100.2) if rate else np.log(y)
        data[code] = (idx,latent,np.column_stack(design),y)
    inv = impute.inverse_completion if rate else np.exp
    fit = impute.posterior(data)
    draws = impute.draw_paths(fit,data,np.random.default_rng(seed),inv)
    impute.save_draws(out/'draws'/f'{label}.npz',data,draws)
    val = impute.validation(data,np.random.default_rng(25617),inv)
    val['model']=label
    return val

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,default=Path.home()/'overnight-research-local-audit-dec26/study/cross-level-dec26/annual_panel.csv.gz')
    args=ap.parse_args()
    columns=['code','year','primary_age','lower_age','primary_intake','primary_survey','lower_roll','lower_staff']
    panel=pd.read_csv(args.source,usecols=columns)
    panel.to_csv(out/'source.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    age=['primary_age','lower_age']
    checks=[build_draws(panel,'primary_intake',age,'intake_age_only',8124),
            build_draws(panel,'lower_staff',age+['lower_roll','primary_intake'],'staff',8125),
            build_draws(panel,'primary_survey',age+['lower_roll','lower_staff'],'completion',8126)]
    val=pd.concat(checks,ignore_index=True)
    val.to_csv(out/'validation.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    val['band']=pd.cut(val.span,[0,5,10,np.inf],labels=['up_to_5','6_to_10','over_10'])
    val['covered']=val.truth.between(val.lo90,val.hi90)
    val['error']=(val.pred-val.truth).abs()
    val['linear_error']=(val.linear-val.truth).abs()
    val['relative_abs_error']=val.error/val.truth.where(val.truth>0)
    val.groupby(['model','band'],observed=True).agg(held=('truth','size'),systems=('code','nunique'),
        coverage=('covered','mean'),mae=('error','mean'),linear_mae=('linear_error','mean'),
        median_abs_relative_error=('relative_abs_error','median')).to_csv(out/'validation_summary.csv')
