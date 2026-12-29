"""Replay in a temporary directory without overwriting the archived evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wide', type=Path, help='Optional April 2026 aggregate release CSV')
    parser.add_argument('--paper', type=Path, default=ROOT.parent/'four-tests/01')
    parser.add_argument('--quick', action='store_true', help='Only check archived files and deterministic tests')
    args = parser.parse_args()
    for record in json.loads((ROOT/'freeze.json').read_text()):
        if digest(ROOT/record['file']) != record['sha256']:
            raise RuntimeError('Frozen protocol changed')
    if (ROOT/'SHA256SUMS').exists():
        for row in (ROOT/'SHA256SUMS').read_text().splitlines():
            expected, name = row.split('  ',1)
            if digest(ROOT/name) != expected:
                raise RuntimeError('Archive hash mismatch for '+name)
    for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
        os.environ[key] = '1'
    with TemporaryDirectory() as folder:
        work = Path(folder)
        for f in ROOT.iterdir():
            if f.is_file() and (f.suffix in ['.py','.md'] or f.name=='cells.csv' or
                                (args.quick and f.suffix=='.csv')):
                shutil.copyfile(f,work/f.name)

        def run(*cmd):
            subprocess.run([sys.executable,*cmd], cwd=work, check=True)

        check = ['fit.csv','margins.csv','cells.csv']
        if args.wide is not None:
            run('prepare.py',args.wide.resolve(),args.paper.resolve())
            check.append('selection.csv')
        run('simulate.py','--check' if args.quick else '--run')
        run('verify_main.py')
        if not args.quick:
            run('magnitude.py')
            run('replay_sizes.py')
            check.extend(['summary.csv','country.csv','blocks.csv','joint.csv','magnitude.csv',
                          'magnitude_cases.csv','posthoc.csv','replay_sizes.csv'])
        changed = [name for name in check if digest(work/name)!=digest(ROOT/name)]
        if changed:
            import pandas as pd
            print('Byte differences. Checking numerical tolerance in', changed)
            for name in changed:
                pd.testing.assert_frame_equal(pd.read_csv(work/name),pd.read_csv(ROOT/name),
                                              check_dtype=False,rtol=1e-10,atol=1e-12)
        print('Reproduced',len(check),'tables.',len(check)-len(changed),'byte-identical.')


if __name__ == '__main__':
    main()
