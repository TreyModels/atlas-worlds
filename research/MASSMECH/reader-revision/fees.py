"""Fee-event estimates with the same underlying panel as the published seven-country comparison."""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
import pandas as pd

def main(repo, out):
    def read(name):
        return pd.read_csv(out/'inputs'/Path(name).name)
    data = read('e8-fisher-ri/data/e8_primary_ger_panel.csv')
    region = read('e8-fisher-ri/data/wdi_region_map.csv')
    policy = read('e6e8-sequencing/data/fee_dates.csv')
    old = read('e6e8-sequencing/results/e8_event_SE.PRM.ENRR_verified8.csv').set_index('event')
    ids = region.loc[region.Region.eq('Sub-Saharan Africa'),'iso3']
    panel = data.pivot(index='iso3',columns='year',values='value').reindex(ids)
    assert len(panel)==48
    year = policy.set_index('iso3').preferred_year.reindex(ids).fillna(np.inf).to_numpy()
    uncertain = panel.index.isin(policy.loc[policy.status.eq('UNRESOLVED'),'iso3'])
    assert sum(uncertain)==4
    # Audit-only country bootstrap. Resample whole histories. Keep the same draw across all event years.
    rng=np.random.default_rng(20261227)
    samples, cells, curves = [], [], []
    for exclude in [False,True]:
        use = ~uncertain if exclude else np.ones(len(ids),bool)
        counts = np.zeros((2001,len(ids)))
        counts[0,use]=1
        counts[1:,use]=rng.multinomial(sum(use), np.full(sum(use),1/sum(use)),size=2000)
        def vals(yr):
            return panel[yr].to_numpy() if yr in panel else np.full(len(panel),np.nan)
        for matched in [False,True]:
            for base in [-1,-3,-5]:
                by_event = {}
                for e in range(-5,7):
                    pieces, weights = [], []
                    for i in np.flatnonzero(np.isfinite(year)):
                        g=int(year[i])
                        event=vals(g+e); b=vals(g+base)
                        baselines = [-1,-3,-5] if matched else [base]
                        eligible = use & (year>max([g+e]+[g+k for k in baselines])) & np.isfinite(event)
                        eligible[i]=False
                        if not np.isfinite(event[i]) or any(not np.isfinite(vals(g+k)[i]) for k in baselines):
                            continue
                        for k in baselines:
                            eligible &= np.isfinite(vals(g+k))
                        if eligible.sum()<3: continue
                        dif=event[eligible]-b[eligible]
                        weight=counts[:,eligible]
                        denom=weight.sum(axis=1)
                        ctrl=np.divide(weight@dif,denom,out=np.zeros_like(denom),where=denom>0)
                        diff=event[i]-b[i]-ctrl
                        w=counts[:,i]*(denom>=3)
                        pieces.append(w*diff);weights.append(w)
                        cells.append(dict(exclude=exclude,matched=matched,base=base,event=e,case=ids.iloc[i],donors=' '.join(panel.index[eligible]),contrast=diff[0]))
                    if not weights: continue
                    den=np.sum(weights,axis=0)
                    by_event[e]=np.divide(np.sum(pieces,axis=0),den,out=np.full_like(den,np.nan),where=den>0)
                    curves.append(dict(exclude=exclude,matched=matched,base=base,event=e,countries=len(weights),value=by_event[e][0]))
                for label, vec in [('reform_year',by_event[0]),('years_1_to_6',np.mean([by_event[e] for e in range(1,7)],axis=0))]:
                    boot=vec[1:][np.isfinite(vec[1:])]
                    lo,hi=np.quantile(boot,[.025,.975])
                    samples.append(dict(exclude=exclude,matched=matched,base=base,stat=label,value=vec[0],low=lo,high=hi,valid_boot=len(boot)))
    curves=pd.DataFrame(curves)
    orig=curves.query('exclude==False and matched==False and base==-1').set_index('event')
    np.testing.assert_allclose(orig.value.reindex(old.index),old.att,rtol=1e-9)
    estimates=pd.DataFrame(samples)
    estimates.to_csv(out/'fee-estimates.csv',index=False)
    curves.to_csv(out/'fee-event-times.csv',index=False)
    pd.DataFrame(cells).to_csv(out/'fee-country-donors.csv',index=False)
    print(estimates.round(2).to_string(index=False))
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('repo',type=Path)
    main(p.parse_args().repo.resolve(),Path(__file__).resolve().parent)
