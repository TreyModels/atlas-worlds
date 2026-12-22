from pathlib import Path
import pandas as pd
folder=Path(__file__).resolve().parent
rows=pd.concat(pd.read_csv(folder/f'{region}-{start}.csv').assign(block=start)
               for region in ['china','europe'] for start in [1007,2007])
counts=rows.groupby(['block','profile','region','attempt','win','other'])[['attempts','wins','available']].sum()
assert (counts.wins<=counts.attempts).all() and (counts.attempts<=counts.available).all()
counts['attempt_pct']=100*counts.attempts/counts.available
counts['win_pct']=100*counts.wins/counts.attempts
counts.to_csv(folder/'rates.csv')
print(counts.query('block==2007 and other==0')[['attempt_pct','win_pct']].round(1))
