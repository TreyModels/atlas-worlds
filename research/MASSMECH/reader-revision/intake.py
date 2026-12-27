"""Reuse the exact archived regression and Rubin-pooling code in an isolated directory."""
import argparse
from pathlib import Path
import runpy
import shutil
import tempfile
import numpy as np
import pandas as pd

def main(repo, out):
    source = repo/'research/overnight-research-2026-12-23/mass-schooling-figures'
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        work = root/'direction-111'
        work.mkdir()
        for name in ['draws', 'source.csv.gz']:
            (work/name).symlink_to(source/'direction-111'/name)
        (root/'observed-audit').symlink_to(source/'observed-audit', target_is_directory=True)
        script = work/'analyze.py'
        shutil.copy(source/'direction-111/analyze.py', script)
        a = runpy.run_path(str(script))
        fit, select = a['perform'], a['keep_rows']
        original, age, roll = a['original'], a['ageonly'], a['roll']
        reported = a['reported_only'](original)
        samples = {}
        for label, series in [('all', [original,age,roll]), ('reported', [original,age,reported,roll])]:
            rows = a['base']
            for gap in [0,1,2]:
                rows = select(rows,series,gap)
            samples[label] = rows
        a['estimates'].clear()
        a['ledgers'].clear()
        for label, rows in samples.items():
            models = [('with_rolls',original), ('without_rolls',age)]
            if label=='reported':
                models += [('reported_only',reported)]
            for model, series in models:
                for gap in [0,1,2]:
                    fit(label+'__'+model,series,roll,rows,gap)
        estimates = pd.DataFrame(a['estimates'])
        ledger = pd.concat(a['ledgers'],ignore_index=True)
        ref = pd.read_csv(source/'direction-111/estimates.csv')
        check = estimates.query("test=='all__with_rolls' and direction=='primary_first'").sort_values('gap')
        old = ref[ref.test.str.startswith('roll_three_start_dates') & ref.direction.eq('primary_first')].sort_values('gap')
        np.testing.assert_allclose(check[['effect','low','high']],old[['effect','low','high']],rtol=1e-7)
        check = estimates[estimates.test.str.startswith('reported__')].groupby(['direction','gap']).effect
        assert (check.max().sub(check.min()).dropna()<1e-8).all()
        estimates.to_csv(out/'intake-estimates.csv',index=False)
        ledger.to_csv(out/'intake-windows.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        print(estimates.query("direction=='primary_first'")[['test','gap','systems','windows','effect','low','high']].round(3).to_string(index=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('repo',type=Path)
    main(p.parse_args().repo.resolve(),Path(__file__).resolve().parent)
