"""Combine the joint model output and check design invariants and source preservation."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
result=[]; audits=[]; inventory=[]
for name in ['CR1','CR2','CR3','GERter']:
    for metric in ['log_gdp','complexity','wage_share']:
        folder=root/f'{name}-{metric}'
        d=pd.read_csv(folder/'results.csv').assign(stage=name,economic=metric)
        assert len(d)==40
        for _,g in d.groupby(['sample','gap','school_delta','economic_delta']):
            assert g.systems.nunique()==g.windows.nunique()==1 and len(g)==2
        result.append(d)
        path=np.load(folder/'joint_paths.npz');obs=path['reported'];values=path['values']
        assert np.isfinite(values[obs]).all() and np.all(np.ptp(values[obs],axis=1)==0)
        report=pd.read_csv(folder/'validation.csv')
        dual=pd.read_csv(folder/'simultaneous_validation.csv')
        for j in range(2):
            v=report[report.field==j]
            u=dual[dual.field==j]
            audits.append(dict(stage=name,economic=metric,field=['school','economic'][j],
                               systems=v.code.nunique(),cells=len(v),mae=(v.est-v.truth).abs().mean(),
                               linear_mae=(v.linear-v.truth).abs().mean(),raw_coverage=v.raw_cover.mean(),
                               calibration_coverage=v.cover.mean(),dual_mask_countries=u.code.nunique(),
                               dual_mask_cells=len(u),dual_coverage=u.covered.mean(),
                               dispersion_factor=path['calibration'][j]))
            present=np.isfinite(values[:,:,j,0])
            assert np.all(np.isfinite(values[:,:,j])==present[:,:,None])
            for i,mask in enumerate(obs[:,:,j]):
                ok=mask.copy()
                ix=np.flatnonzero(mask)
                for l,r in zip(ix[:-1],ix[1:]):
                    if r-l<=10:ok[l:r+1]=True
                assert np.array_equal(ok,present[i])
            inventory.append(dict(stage=name,economic=metric,field=['school','economic'][j],systems=len(obs),
                                  reported=int(obs[:,:,j].sum()),imputed=int((present & ~obs[:,:,j]).sum())))
combined=pd.concat(result,ignore_index=True)
def adjust(df,n):
    p=df.p.dropna().sort_values()
    return pd.Series(np.minimum(1,np.maximum.accumulate(p.to_numpy()*(n-np.arange(len(p))))),index=p.index)
combined['holm_480']=adjust(combined,len(combined))
base=combined.query("sample=='imputed' & school_delta==0 & economic_delta==0")
combined['holm_48_baseline']=adjust(base,len(base))
# Economic shifts change no analysis cell here. Collapse identical comparisons for a second family.
if combined.with_economic_imputation.fillna(0).eq(0).all():
    unique=combined.query('economic_delta==0')
    combined['holm_unique_sensitivity']=adjust(unique,len(unique))
combined.to_csv(root/'results.csv',index=False)
pd.DataFrame(audits).to_csv(root/'validation_summary.csv',index=False)
pd.DataFrame(inventory).to_csv(root/'field_coverage.csv',index=False)
