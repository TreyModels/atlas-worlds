"""Count spells and observed returns of regional scale on saved checkpoints."""
from pathlib import Path
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
rows=[]
for region,founder in [('Europe','Roman Republic'),('East Asia','Qin')]:
    for arm in ['baseline','local']:
        folder=root/'economy'/'communities'
        regional=pd.read_csv(folder/f'regional-{region}-{arm}.csv')
        ledger=pd.read_csv(folder/f'polities-{region}-{arm}.csv')
        for seed,g in regional.groupby('seed'):
            g=g.sort_values('elapsed')
            named=ledger[(ledger.seed==seed)&(ledger.polity==founder)]
            last=int(named.elapsed.max())
            # A dated disappearance here is disappearance from the reporting window.
            exit_year=last+25 if last<2000 else None
            for threshold in (500000,1000000,2000000):
                above=g.largest_km2.ge(threshold)
                entries=g.elapsed[above & ~above.shift(fill_value=False)].tolist()
                losses=g.elapsed[~above & above.shift(fill_value=False)].tolist()
                returns=[(loss,next((t for t in entries if t>loss),None)) for loss in losses]
                observed=[b-a for a,b in returns if b is not None]
                post=next((t for t in entries if exit_year is not None and t>=exit_year),None)
                rows.append(dict(region=region,arm=arm,seed=seed,threshold_km2=threshold,
                    ever=bool(entries),observed_losses=len(losses),completed_returns=len(observed),
                    first_return_wait=observed[0] if observed else None,
                    final_spell_censored=bool(above.iloc[-1]),unreturned_loss=len(losses)>len(observed),
                    founder_last_seen=last,founder_first_absent=exit_year,first_entry_after_founder_exit=post))
out=pd.DataFrame(rows)
out.to_csv(root/'recurrence.csv',index=False)
for k,g in out[out.threshold_km2==1000000].groupby(['region','arm']):
    print(k,'ever,any loss,any return,returns,total losses,median first wait,founder exits,post-exit entries',
          g.ever.sum(),(g.observed_losses>0).sum(),(g.completed_returns>0).sum(),
          g.completed_returns.sum(),g.observed_losses.sum(),g.first_return_wait.median(),
          g.founder_first_absent.notna().sum(),g.first_entry_after_founder_exit.notna().sum())
