"""Resume a finite serial batch of the authors' R transitions; never retune."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import time
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def refresh(output, target):
    """Analyze completed histories only and publish an explicit completion count."""
    from measure import export
    folders = sorted(p.parent for p in output.glob('seed*/run.csv'))
    area = json.loads((ROOT/'inputs/cell-area.json').read_text())['cell_area_km2']
    for folder in folders:
        archive = folder/'owners.npz'
        bins = {f'{region}_{mode}': folder/f'{region}-{mode}.bin'
                for region in ('China','Europe') for mode in ('strict','largest')}
        if all(p.exists() for p in bins.values()):
            periods = int(pd.read_csv(folder/'run.csv').iloc[0].periods)
            attrs = pd.read_csv(ROOT/'inputs/attributes.csv', usecols=['China','Europe'])
            panels = {key: np.fromfile(p, dtype='<i4').reshape(periods+1,
                      int((attrs[key.split('_')[0]]==1).sum())) for key,p in bins.items()}
            temp = folder/'owners.tmp.npz'
            np.savez_compressed(temp, **panels)
            with np.load(temp) as saved:
                for key, panel in panels.items():
                    np.testing.assert_array_equal(saved[key], panel)
            temp.replace(archive)
            for p in bins.values():
                p.unlink() # Verified lossless generated archive; source files untouched.
    if folders:
        export(folders, ROOT/'inputs/attributes.csv', area, ROOT/'measurement')
    status = dict(completed=len(folders), target=target,
                  state='complete' if len(folders)==target else 'running',
                  completed_seeds=[int(pd.read_csv(p/'run.csv').iloc[0].seed) for p in folders],
                  updated_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
    (ROOT/'BATCH-STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    from render_report import render
    render(status)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, default=30)
    parser.add_argument('--first-seed', type=int, default=1001)
    parser.add_argument('--periods', type=int, default=500)
    parser.add_argument('--setting', default='Preferred')
    parser.add_argument('--output', type=Path, default=ROOT/'results'/'Preferred')
    args = parser.parse_args()
    if args.count < 1 or args.periods < 1:
        raise ValueError('Positive finite batch required')
    if not (ROOT/'instrumentation-validation.csv').exists():
        raise ValueError('Complete paired original/instrumented replay first')
    args.output.mkdir(parents=True, exist_ok=True)
    sources = [ROOT/'run.R', ROOT/'source/archive/R/Maincode.R',
               ROOT/'source/archive/R/Start.R', ROOT/'inputs/authors-inputs.rds',
               ROOT/'measure.py',ROOT/'render_report.py',ROOT/'run_batch.py']
    record = dict(setting=args.setting, count=args.count, first_seed=args.first_seed,
                  periods=args.periods, workers=1, nice=10, blas_threads=1,
                  source_sha256={str(p.relative_to(ROOT)): digest(p) for p in sources})
    config = args.output/'batch.json'
    if config.exists() and json.loads(config.read_text()) != record:
        raise ValueError('Existing batch has different sources or configuration; use a fresh directory')
    config.write_text(json.dumps(record, indent=2)+'\n')
    refresh(args.output,args.count)
    env = os.environ.copy()
    env.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               VECLIB_MAXIMUM_THREADS='1', MKL_NUM_THREADS='1')
    for seed in range(args.first_seed, args.first_seed+args.count):
        folder = args.output/f'seed{seed}'
        if (folder/'run.csv').exists():
            print(f'{seed}: completed output reused', flush=True)
            continue
        if folder.exists():
            raise ValueError(f'Incomplete output {folder}; preserve it for diagnosis and choose a fresh batch directory')
        log = args.output/f'seed{seed}.log'
        started = time.monotonic()
        print(f'{seed}: starting {args.periods} periods', flush=True)
        with log.open('w') as handle:
            subprocess.run(['nice', '-n', '10', 'Rscript', str(ROOT/'run.R'),
                            args.setting, str(seed), str(args.periods), str(folder), '1'],
                           stdout=handle, stderr=subprocess.STDOUT, env=env, check=True)
        print(f'{seed}: complete in {time.monotonic()-started:.1f}s', flush=True)
        refresh(args.output,args.count)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        status_path=ROOT/'BATCH-STATUS.json'
        status=json.loads(status_path.read_text()) if status_path.exists() else {}
        status.update(state='failed',reason=str(error),
                      updated_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
        status_path.write_text(json.dumps(status,indent=2)+'\n')
        if all(k in status for k in ('completed','target','updated_utc')):
            from render_report import render
            render(status)
        raise
