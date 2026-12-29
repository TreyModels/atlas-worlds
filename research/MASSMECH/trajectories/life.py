"""First change in direction after 2006, with two competing destinations."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
STAGES = ('primary', 'lower', 'upper', 'tertiary')
STATES = ('down', 'flat', 'up')
END = tuple(range(2009, 2025, 3))


def direction(d):
    if not np.isfinite(d):
        return 'missing'
    if d >= 3:
        return 'up'
    return 'down' if d <= -3 else 'flat'


def histories(data):
    """Keep all systems including excluded origins, exit paths and censored paths."""
    keys = ['stage', 'code']
    wide = data.pivot(index=keys, columns='year', values='ratio')
    wide = wide.where((wide > 0) & np.isfinite(wide))
    inc = data.loc[data.year == 2006].set_index(keys).income
    out = []
    for (stage, code), z in wide.sort_index().iterrows():
        inc0 = inc.get((stage, code), np.nan)
        missing = [str(y) for y in (2002, 2005, 2006) if pd.isna(z[y])]
        if not (np.isfinite(inc0) and inc0 > 0):
            missing.append('income')
        prior = direction(z[2005] - z[2002])
        complete = bool(z[list(END)].notna().all())
        row = dict(stage=stage, code=code, prior=prior, eligible=not missing,
                   origin_missing='|'.join(missing), complete=complete and not missing,
                   income_2006=inc0, ratio_2002=z[2002], ratio_2005=z[2005],
                   ratio_2006=z[2006], exit='excluded' if missing else 'remain',
                   exit_end=np.nan, censor_end=np.nan)
        for yr in END:
            move = direction(z[yr] - z[yr-3])
            row[f'ratio_{yr}'] = z[yr]
            if row['exit'] != 'remain':
                row[f'path_{yr}'] = ''
                continue
            if move == 'missing':
                row.update(exit='censored', censor_end=yr)
                row[f'path_{yr}'] = 'censored'
            else:
                row[f'path_{yr}'] = move
                if move != prior:
                    row.update(exit=move, exit_end=yr)
        out.append(row)
    return pd.DataFrame(out)


def table(group, stage, prior, sample):
    """Discrete cumulative incidence; censor before interval if endpoint unavailable."""
    n = len(group)
    at_risk = n
    retained = 1.0 if n else np.nan
    incidence = dict.fromkeys(STATES, 0.0 if n else np.nan)
    unknown = 0
    records = []
    for yr in END:
        moves = group[f'path_{yr}'].value_counts().to_dict()
        lost = moves.get('censored', 0)
        unknown += lost
        observed = at_risk - lost
        stay = moves.get(prior, 0)
        fields = dict(stage=stage, prior=prior, sample=sample, end=yr, systems=n,
                      entering=at_risk, censored=lost, risk=observed,
                      staying=stay, cumulative_censored=unknown)
        assert sum(moves.get(k, 0) for k in STATES) == observed
        for dest in STATES:
            count = moves.get(dest, 0) if dest != prior else 0
            fields['exits_' + dest] = count
            if observed:
                incidence[dest] += retained * count / observed
        if observed:
            retained *= stay / observed
        elif retained > 0:
            # All remaining histories were lost; never carry their last state forward.
            retained = np.nan
            incidence = dict.fromkeys(STATES, np.nan)
        fields.update(remain=retained, unsupported=not np.isfinite(retained))
        complete = sample == 'complete'
        if not fields['unsupported']:
            assert abs(sum(incidence.values()) + retained - 1.0) < 1e-10
        for dest in STATES:
            first = int(((group.exit == dest) & (group.exit_end <= yr)).sum())
            value = retained if dest == prior else incidence[dest]
            recorded = stay if dest == prior else first
            lo = recorded / n if n else np.nan
            hi = (recorded + unknown) / n if n else np.nan
            fields['prob_' + dest] = value
            fields['known_' + dest] = recorded
            fields['lower_' + dest] = lo
            fields['upper_' + dest] = hi
            if np.isfinite(value):
                assert lo - 1e-10 <= value <= hi + 1e-10
            if complete and n:
                assert abs(hi - lo) < 1e-10 and abs(lo - value) < 1e-10
        assert sum(fields['known_' + k] for k in STATES) + unknown == n
        records.append(fields)
        at_risk = stay
    return records


def main():
    data = pd.read_csv(ROOT/'data/panel.csv.gz', usecols=['stage', 'code', 'year', 'ratio', 'income'])
    assert set(data.stage) == set(STAGES)
    cases = histories(data)
    rows = []
    for s in STAGES:
        for prior in STATES:
            g = cases[cases.eligible & (cases.stage == s) & (cases.prior == prior)]
            for tag, subset in (('all', g), ('complete', g[g.complete])):
                rows.extend(table(subset, s, prior, tag))
    out = pd.DataFrame(rows)
    assert out[out.end.eq(2009) & out['sample'].eq('all')].systems.sum() == cases.eligible.sum()
    path = ROOT / 'results'
    path.mkdir(exist_ok=True)
    cases.to_csv(path/'life_cases.csv', index=False, float_format='%.11g')
    out.to_csv(path/'life.csv', index=False, float_format='%.11g')


if __name__ == '__main__':
    main()
