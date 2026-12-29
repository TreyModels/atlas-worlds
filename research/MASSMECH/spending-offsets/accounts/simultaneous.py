"""Post-review comparison requiring public cuts at all stages on the same dates."""
from pathlib import Path
import hashlib
import pandas as pd
D=Path(__file__).resolve().parent
assert hashlib.sha256((D/'simultaneous.md').read_bytes()).hexdigest()==(D/'simultaneous.sha256').read_text().split()[0]
idx=['code','start','end','stage']
out=[]
ledger=[]
for kind in ['oecd','national']:
    a=pd.read_csv(D/(kind+'_panel.csv'))
    q=pd.read_csv(D/(kind+'_quality_broad.csv'))
    a=a.merge(q[idx+['allfunds_three','strict_three','complete_three']],on=idx,validate='1:1')
    for sample in ['allfunds_three','strict_three','complete_three']:
        x=a[a[sample]].copy()
        x['simultaneous']=x.dg.lt(0).groupby([x.code,x.start,x.end]).transform('sum')==3
        assert x.groupby(['code','start']).size().eq(3).all()
        assert x.totalgrowth.notna().all()
        if sample=='allfunds_three':
            ledger.append(x.assign(source=kind))
        for scope,g in [('all',x),('three_declines',x[x.simultaneous])]:
            for stage in ['primary','secondary','tertiary']:
                d=g[g.stage==stage]
                out.append(dict(source=kind,sample=sample,scope=scope,stage=stage,windows=len(d),countries=d.code.nunique(),
                    systems=' '.join(sorted(d.code.unique())),government_up=(d.dg>0).sum(),cuts=(d.dg<0).sum(),
                    household_up=(d.dh>0).sum(),none=d.status.eq('none').sum(),partial=d.status.eq('partial').sum(),
                    full=d.status.eq('full').sum(),subtotal_up=d.dsub.gt(0).sum(),total_up=d.totalgrowth.gt(0).sum()))
pd.concat(ledger).to_csv(D/'balanced_dates.csv',index=False,float_format='%.12g')
pd.DataFrame(out).to_csv(D/'simultaneous.csv',index=False)
