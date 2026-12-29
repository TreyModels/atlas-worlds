"""Post-run, independent arithmetic checks. No fitting, test-set search or rewriting."""
import pilot as p
import numpy as np
import pandas as pd

def main():
    p.check('PROTOCOL.sha256')
    p.check('CODE.sha256')
    ri,r,y,masks=p.load_design()
    draw=p.shocks(0,0,r.shape[1])
    support=pd.read_csv(p.HOME/'feature_counts.csv')
    worst=0.
    for stage in p.BOUNDS:
        # Re-use the first training batch, never the test batch, for feature checks.
        raw,_=p.histories(stage,draw,ri,r,y)
        # Under a common intervention the same inputs must lead to identical observables.
        # Duplicate row 0 in row 48 while retaining different labels for both periods.
        same={k:v.copy() for k,v in draw.items()}
        for v in same.values():
            assert v.shape[-2]==49
            v[...,-1,:]=v[...,0,:]
        same_output,_=p.histories(stage,same,ri,r,y,blend=1.)
        np.testing.assert_allclose(same_output[0],same_output[-1],atol=1e-14,rtol=0.)
        for j,period in enumerate(p.PERIOD):
            sl=slice(j*13,j*13+13)
            mask=masks[stage][:,sl]
            zz=raw[:1,:,sl,:]
            fast,counts=p.features(zz,mask,ri,r)
            ref=support.query('stage==@stage and period==@period and method=="historical"').iloc[0]
            assert all(ref[key]==v for key,v in counts.items())
            # Explicit loops, no masked matrix products. Compare all 36 summaries.
            x=np.where(mask,zz[0],np.nan)
            for key in counts:
                if key=='peerE_lag_E':
                    pairs=[]
                    for t in range(12):
                        for i in range(len(ri)):
                            a=x[0,t,(ri==ri[i])&(np.arange(len(ri))!=i)]
                            if np.isfinite(a).any():
                                pairs.append((np.nanmean(a),x[0,t+1,i]))
                    a,b=np.array(pairs).T
                elif '_lag_' in key:
                    i,k=[p.FIELDS.index(v) for v in key.split('_lag_')]
                    a,b=x[i,:-1].ravel(),x[k,1:].ravel()
                else:
                    i,k=[p.FIELDS.index(v) for v in key.split('_')]
                    a,b=x[i].ravel(),x[k].ravel()
                ok=np.isfinite(a)&np.isfinite(b)
                assert ok.sum()==counts[key]
                # Index supplied only by the feature list, correlations computed separately.
                value=np.corrcoef(a[ok],b[ok])[0,1]
                worst=max(worst,abs(value-fast[0,list(counts).index(key)]))
            # Changing every unavailable observation must leave every correlation unchanged.
            masked,_=p.features(np.where(mask,zz,1e6),mask,ri,r)
            np.testing.assert_allclose(masked,fast,atol=1e-14,rtol=0.)
    assert worst<1e-10
    print('PASS. 216 directly recomputed correlations and counts. Max absolute error',worst)
    print('PASS. Hidden observations had no effect. Identical inputs and a uniform intervention')
    print('produced identical observables for two different assigned label pairs at all levels.')
    # Recalculate accuracy and MCSE from binomial counts by ordered pair.
    pairs=pd.read_csv(p.HOME/'ordered_pairs.csv')
    perf=pd.read_csv(p.HOME/'performance.csv')
    for row in perf.itertuples():
        sub=pairs[(pairs.stage==row.stage)&(pairs.method==row.method)&(pairs.stress==row.stress)]
        assert len(sub)==49 and sub.n.eq(64).all()
        pct=sub['correct_'+row.period]/64
        se=np.sqrt((pct*(1-pct)).sum()/63)/49
        assert abs(row.mcse-se)<1e-10 and abs(row.accuracy-pct.mean())<1e-9
    print('PASS. All 54 accuracy estimates and MCSEs reproduce from independent binomial arithmetic.')
if __name__=='__main__':
    main()
