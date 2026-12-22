"""Summarize all saved rules without selecting a preferred regional ordering."""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent


def main():
    data = pd.concat(pd.read_csv(HERE / f'{r}.csv') for r in ('china', 'europe'))
    assert len(data) == 192
    assert not data.duplicated(['region','profile','rule','equalized','seed']).any()
    assert (data.wins <= data.attempts).all()
    assert (data.attempts <= data.available).all()
    summary = data.groupby(['region','profile','rule','equalized']).agg(
        n=('seed','size'), mean_unified_years=('unified_years','mean'),
        ever_unified=('first_unified',lambda x: (x>0).sum()),
        end_unified=('final_states',lambda x: (x==1).sum()),
        mean_attempts=('attempts','mean'), mean_wins=('wins','mean'),
        mean_available=('available','mean'), mean_final_states=('final_states','mean'))
    summary.to_csv(HERE/'summary.csv')
    metrics = ['unified_years','attempts','wins','available','final_states']
    pairs = []
    for key, g in data.groupby(['region','profile','rule','seed']):
        natural = g[~g.equalized].iloc[0]
        equalized = g[g.equalized].iloc[0]
        pairs.append(dict(zip(['region','profile','rule','seed'],key)) |
                     {f'delta_{m}':equalized[m]-natural[m] for m in metrics} |
                     {'delta_ever_unified':int(equalized.first_unified>0)-int(natural.first_unified>0)})
    paired = pd.DataFrame(pairs)
    paired.to_csv(HERE/'paired.csv',index=False)
    gaps = []
    for key, g in data.groupby(['profile','rule','seed']):
        z = g.set_index(['region','equalized'])
        natural = z.loc[('china',False),'unified_years']-z.loc[('europe',False),'unified_years']
        equalized = z.loc[('china',True),'unified_years']-z.loc[('europe',True),'unified_years']
        gaps.append(dict(zip(['profile','rule','seed'],key)) |
                    dict(natural_gap=natural,equalized_gap=equalized,gap_change=equalized-natural))
    gaps = pd.DataFrame(gaps)
    gaps.to_csv(HERE/'regional-gaps.csv',index=False)
    gaps.groupby(['profile','rule'])[['natural_gap','equalized_gap','gap_change']].mean().to_csv(HERE/'regional-gap-summary.csv')
    print(summary.round(3).to_string())
    print(gaps.groupby(['profile','rule'])[['natural_gap','equalized_gap','gap_change']].mean().round(3).to_string())


if __name__ == '__main__':
    main()
