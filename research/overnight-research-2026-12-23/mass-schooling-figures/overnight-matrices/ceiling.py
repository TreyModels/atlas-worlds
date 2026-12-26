"""Figure 4 sensitivity: crossing a completion threshold and remaining above it five years later."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
rows=[]
for stage in (1,2,3):
    data=np.load(root.parent/f'observed-audit/draws/CR.{stage}-chart.npz')
    values=data['values']
    flags=data['reported']
    for sample in ['bounded 10-year gaps','reported']:
        eligible=flags.copy()
        if sample!='reported':
            for k,mask in enumerate(flags):
                ix=np.flatnonzero(mask)
                for a,b in zip(ix[:-1],ix[1:]):
                    if b-a<=10: eligible[k,a:b+1]=True
        # One retrospective comparison per country: most recent eligible five-year pair.
        start=[]; end=[]; codes=[]
        for k,code in enumerate(data['codes']):
            ix=np.flatnonzero(eligible[k,:-5]&eligible[k,5:])
            if len(ix):
                y=ix[-1]
                start.append(values[k,y]);end.append(values[k,y+5]);codes.append(code)
        a,b=np.array(start),np.array(end)
        assert np.isfinite(a).all() and np.isfinite(b).all()
        for cutoff in [90,95]:
            above=a>=cutoff
            persisted=above & (b>=cutoff)
            below=~above
            gained=below & (b>=cutoff)
            for direction,den,num in [('above_to_below',above,above & ~persisted),
                                      ('below_to_above',below,gained)]:
                n=den.sum(0);hits=num.sum(0)
                assert min(n)>0
                rates=100*hits/n
                rows.append(dict(stage=stage,sample=sample,threshold=cutoff,direction=direction,
                                 systems=len(codes),mean_eligible=n.mean(),mean_events=hits.mean(),
                                 mean_pct=rates.mean(),draw_p025=np.quantile(rates,.025),
                                 draw_p975=np.quantile(rates,.975)))
d=pd.DataFrame(rows)
d.to_csv(root/'ceiling.csv',index=False)
print(d.query('threshold==95 and direction=="above_to_below"').to_string(index=False))
