"""Durable regional consolidation, loss and return on sampled histories."""
from pathlib import Path
import itertools
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'economy' / 'communities'


def measure(times, values, threshold, duration=0, exit_ratio=1.0):
    """Confirm sustained entry; thereafter exit strictly below exit threshold.

    Durations are elapsed time between sampled endpoints, not sample counts.
    Return and formation dates are confirmation dates, never backdated onsets.
    """
    times = np.asarray(times)
    values = np.asarray(values)
    if len(times) == 0 or len(times) != len(values):
        raise ValueError('Nonempty, equally sized times and values required')
    if np.any(np.diff(times) <= 0) or np.any(~np.isfinite(values)):
        raise ValueError('Times must increase and values must be finite')
    if duration < 0 or not 0 < exit_ratio <= 1 or threshold <= 0:
        raise ValueError('Invalid measurement parameters')
    consolidated = False
    candidate = None
    formations = []
    losses = []
    for t, value in zip(times, values):
        t = int(t)
        if consolidated:
            if value < threshold * exit_ratio:
                losses.append(dict(loss=t, return_onset=None, return_confirmed=None))
                consolidated = False
                candidate = None
        elif value >= threshold:
            if candidate is None:
                candidate = t
            if t - candidate >= duration:
                formations.append(dict(onset=candidate, confirmed=t))
                if losses:
                    losses[-1].update(return_onset=candidate, return_confirmed=t)
                consolidated = True
                candidate = None
        else:
            candidate = None
    end = int(times[-1])
    for event in losses:
        event['possible_followup'] = end - event['loss']
        event['observed_return'] = event['return_confirmed'] is not None
        event['exposure'] = (event['return_confirmed'] if event['observed_return'] else end) - event['loss']
        event['onset_wait'] = (event['return_onset'] - event['loss']) if event['observed_return'] else None
    return dict(formed=bool(formations), first_onset=formations[0]['onset'] if formations else None,
                first_confirmed=formations[0]['confirmed'] if formations else None,
                n_formations=len(formations), n_losses=len(losses),
                n_returns=sum(e['observed_return'] for e in losses),
                consolidated_at_end=consolidated, losses=losses)


def km_at(events, horizon):
    """Descriptive product-limit return probability; NaN beyond observed support."""
    if not events or max(e['exposure'] for e in events) < horizon:
        return np.nan
    survival = 1.0
    for t in sorted(set(e['exposure'] for e in events if e['observed_return'] and e['exposure'] <= horizon)):
        risk = sum(e['exposure'] >= t for e in events)
        failures = sum(e['observed_return'] and e['exposure'] == t for e in events)
        survival *= 1 - failures / risk
    return 1 - survival


def main():
    out = ROOT / 'measurement'
    out.mkdir(exist_ok=True)
    runs, events = [], []
    for region, arm in itertools.product(('Europe', 'East Asia'), ('baseline', 'local')):
        data = pd.read_csv(SOURCE / f'regional-{region}-{arm}.csv')
        for threshold, duration, exit_ratio in itertools.product((500000, 1000000, 2000000), (0, 10, 25, 50), (1.0, .8)):
            for seed, g in data.groupby('seed'):
                g = g.sort_values('elapsed')
                assert np.array_equal(g.elapsed, np.arange(0, 2001, 5))
                result = measure(g.elapsed, g.largest_km2, threshold, duration, exit_ratio)
                key = dict(region=region, arm=arm, threshold_km2=threshold,
                           duration=duration, exit_ratio=exit_ratio, seed=seed)
                losses = result.pop('losses')
                runs.append({**key, **result})
                events.extend({**key, 'event': i + 1, **e} for i, e in enumerate(losses))
    r, e = pd.DataFrame(runs), pd.DataFrame(events)
    r.to_csv(out / 'runs.csv', index=False)
    e.to_csv(out / 'losses.csv', index=False)
    keys = ['region', 'arm', 'threshold_km2', 'duration', 'exit_ratio']
    summaries = []
    for key, group in r.groupby(keys):
        z = e
        for name, value in zip(keys, key):
            z = z[z[name] == value]
        records = z.to_dict('records')
        summary = dict(zip(keys, key))
        summary.update(runs=len(group), formed=int(group.formed.sum()),
                       runs_with_loss=int((group.n_losses > 0).sum()),
                       runs_with_return=int((group.n_returns > 0).sum()),
                       losses=len(z), returns=int(z.observed_return.sum()),
                       unreturned=int((~z.observed_return).sum()),
                       time_at_risk=int(z.exposure.sum()),
                       median_completed_wait=z.loc[z.observed_return, 'exposure'].median())
        for horizon in (100, 250, 500):
            eligible = z[z.possible_followup >= horizon]
            returned = int((eligible.observed_return & (eligible.exposure <= horizon)).sum())
            summary[f'eligible_{horizon}'] = len(eligible)
            summary[f'returned_{horizon}'] = returned
            summary[f'fraction_{horizon}'] = returned / len(eligible) if len(eligible) else np.nan
            summary[f'km_{horizon}'] = km_at(records, horizon)
        summaries.append(summary)
    summary = pd.DataFrame(summaries)
    summary.to_csv(out / 'summary.csv', index=False)
    old = pd.read_csv(ROOT.parent / 'recurrence.csv')
    for row in old.itertuples():
        matched = r[(r.region == row.region) & (r.arm == row.arm) & (r.seed == row.seed) &
                    (r.threshold_km2 == row.threshold_km2) & (r.duration == 0) & (r.exit_ratio == 1)].iloc[0]
        assert matched.formed == row.ever
        assert matched.n_losses == row.observed_losses
        assert matched.n_returns == row.completed_returns
    print('Published counts reproduced for all 288 region/arm/seed/threshold histories.')
    print(summary.query('arm == "local" and threshold_km2 == 1000000')[keys + ['formed', 'runs_with_loss', 'runs_with_return', 'losses', 'returns', 'time_at_risk']].to_string(index=False))


if __name__ == '__main__':
    main()
