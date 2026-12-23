"""Run exactly the matched seed 1001 pair until completion or noon."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fcntl
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
OUT = HERE / 'pair-1001'
TZ = ZoneInfo('Asia/Shanghai')
DEADLINE = datetime(2026, 12, 23, 12, tzinfo=TZ)
ROOT = HERE.parent.parent


def status(state, children, reason):
    value = dict(state=state, experiment='paper-world-fiscal-variant', seed=1001,
                 arms=['baseline', 'fiscal'], target=2,
                 completed=sum((OUT / arm / 'run.csv').exists() for arm in ('baseline','fiscal')),
                 active_arms=[arm for arm, proc in children if proc.poll() is None],
                 deadline=DEADLINE.isoformat(), reason=reason,
                 updated_utc=datetime.now(ZoneInfo('UTC')).isoformat())
    for path in (OUT/'STATUS.json', ROOT/'BATCH-STATUS.json'):
        path.write_text(json.dumps(value, indent=2)+'\n')


def stop(proc):
    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
        except ProcessLookupError:
            pass


def main():
    if datetime.now(TZ) >= DEADLINE:
        raise SystemExit('No time remains before noon.')
    OUT.mkdir(exist_ok=True)
    lock = (OUT / '.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    if any((OUT / arm).exists() for arm in ('baseline', 'fiscal')):
        raise SystemExit('Existing outputs preserved; inspect before rerunning.')
    sources=[ROOT/'source/archive/R/Maincode.R',ROOT/'inputs/authors-inputs.rds',
             HERE/'run-variant.R',HERE/'hooks.R',HERE/'MODEL-DELTA.md',
             HERE/'variantpair.py',HERE/'variantanalyze.py',ROOT/'measure.py']
    (OUT/'CONFIG.json').write_text(json.dumps(dict(seed=1001,periods=500,
        arms=['baseline','fiscal'],workers=2,nice=19,taskpolicy='background/throttle',
        deadline=DEADLINE.isoformat(),source_sha256={str(p.relative_to(ROOT)):
        hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}),indent=2)+'\n')
    env = os.environ.copy()
    env.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               VECLIB_MAXIMUM_THREADS='1', MKL_NUM_THREADS='1')
    children = []
    stopping = False
    def request_stop(signum, frame):
        nonlocal stopping
        stopping = True
    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    awake = subprocess.Popen(['/usr/bin/caffeinate', '-i', '-w', str(os.getpid())])
    try:
        for arm in ('baseline', 'fiscal'):
            if datetime.now(TZ) >= DEADLINE or stopping:
                break
            cmd = ['/usr/sbin/taskpolicy', '-b', '-d', 'throttle',
                   '/usr/bin/nice', '-n', '19', '/opt/homebrew/bin/Rscript',
                   str(HERE / 'run-variant.R'), 'Preferred', '1001', '500',
                   str(OUT / arm), '1', arm]
            with (OUT / f'{arm}.log').open('w') as log:
                proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log,
                                        stderr=subprocess.STDOUT, env=env, start_new_session=True)
            children.append((arm, proc))
        status('running', children, 'Their unchanged world versus gradual fiscal integration')
        last_status=time.monotonic()
        while not stopping and datetime.now(TZ) < DEADLINE:
            if all(proc.poll() is not None for _, proc in children):
                break
            if any(proc.poll() not in (None, 0) for _, proc in children):
                break
            if time.monotonic()-last_status >= 60:
                status('running', children, 'Matched pair in progress')
                last_status=time.monotonic()
            time.sleep(0.5)
    finally:
        for arm, proc in children:
            stop(proc)
            print(arm, 'exit', proc.returncode, flush=True)
        awake.terminate()
        awake.wait()
        lock.close()
    subprocess.run([sys.executable, str(HERE / 'variantanalyze.py')], check=True)
    complete=all((OUT/arm/'run.csv').exists() for arm in ('baseline','fiscal'))
    status('complete' if complete else 'stopped',children,
           'Measured completed arms separately' if complete else 'Interrupted, failed, or noon deadline; partial arms excluded')


if __name__ == '__main__':
    main()
