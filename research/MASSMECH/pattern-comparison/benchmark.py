"""Follow-up after scoring. Check the value added over persistence and show individual systems."""
from models import *

def benchmark():
    p=pd.read_csv(R/'patterns.csv').query("outcome=='E'").copy()
    p['flat_hit']=p.test_actual.abs()<=p.test_tolerance
    group=p.groupby(['stage','model'])
    g=group.agg(patterns=('test_hit','size'),hits=('test_hit','sum'),unchanged=('flat_hit','sum'))
    save(g.reset_index(),'flat_patterns')
    x=pd.read_csv(R/'predictions.csv').query("outcome=='E'")
    out=[];systems=[];rng=np.random.default_rng(230619)
    for stage,z in x.groupby('stage'):
        d=z[MAIN].sub(z.actual,axis=0).abs()
        d['flat']=z.actual.abs()
        loss=d.groupby(z.code).mean()
        tab=loss.rename(columns=lambda s:s+'_mae').reset_index()
        tab['stage']=stage
        t=z.groupby('code').agg(windows=('actual','size'),change=('actual','mean'),motor_mean=('motor','mean'))
        tab=tab.merge(t,on='code',validate='1:1')
        systems.append(tab)
        idx=rng.integers(0,len(tab),(20000,len(tab)))
        for k in MAIN:
            gain=(loss.flat-loss[k]).to_numpy()
            l,h=np.quantile(gain[idx].mean(1),[.025/15,1-.025/15])
            out.append(dict(stage=stage,model=k,systems=len(gain),mean_gain=gain.mean(),low=l,high=h,
                    wins=(gain>0).sum(),losses=(gain<0).sum(),rising=(t.change>0).sum(),
                    falling=(t.change<0).sum(),mean_abs_change=t.change.abs().mean()))
    save(pd.DataFrame(out),'flat_comparison')
    save(pd.concat(systems),'system_errors')
if __name__=='__main__':benchmark()
