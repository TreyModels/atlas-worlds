"""Measure complete arms separately and compare only matching completed histories."""
from pathlib import Path
import json
import pandas as pd
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from measure import export

OUT = HERE / 'pair-1001'


def main():
    area = json.loads((ROOT / 'inputs/cell-area.json').read_text())['cell_area_km2']
    completed = []
    for arm in ('baseline', 'fiscal'):
        folder = OUT / arm
        if not (folder / 'run.csv').exists():
            continue
        row = pd.read_csv(folder / 'run.csv').iloc[0]
        if row.get('arm') != arm or row.seed != 1001 or row.periods != 500:
            raise ValueError(f'Unexpected run metadata in {folder}')
        export([folder], ROOT / 'inputs/attributes.csv', area, OUT / f'measurement-{arm}')
        completed.append(arm)
    report = ['# Matched fiscal experiment', '', f'Complete arms: {", ".join(completed) or "none"}.',
              '', 'Only complete 500-period histories enter measurements. The seed is shared, but '
              'random draws can diverge as the two paths diverge.']
    if len(completed) == 2:
        keys = ['region', 'id_convention', 'threshold_km2', 'duration', 'exit_ratio',
                'horizon_years', 'complete_500_periods']
        frames = []
        for arm in completed:
            frame = pd.read_csv(OUT / f'measurement-{arm}' / 'recurrence-summary.csv')
            frame['arm'] = arm
            frames.append(frame)
        paired = frames[0].merge(frames[1], on=keys, suffixes=('_baseline', '_fiscal'),
                                 validate='one_to_one')
        for col in ('formed', 'histories_with_loss', 'histories_with_return', 'loss_events',
                    'return_events', 'censored_loss_events'):
            paired[f'{col}_fiscal_minus_baseline'] = paired[f'{col}_fiscal'] - paired[f'{col}_baseline']
        paired.to_csv(OUT / 'paired-recurrence.csv', index=False)
        report += ['', 'Paired recurrence differences are in paired-recurrence.csv. Each arm has '
                   'one history, so differences describe this pair only. Footprint and concentration '
                   'outputs are in the separate measurement directories.']
    (OUT / 'VARIANT-REPORT.md').write_text('\n'.join(report) + '\n')


if __name__ == '__main__':
    main()
