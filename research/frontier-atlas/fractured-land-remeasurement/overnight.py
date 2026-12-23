"""Bounded Mac overnight runner for the fixed Preferred design."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fcntl
import hashlib
import json
import os
import re
import signal
import subprocess
import time
import threading

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results' / 'overnight-20261222'
TZ = ZoneInfo('Asia/Shanghai')
START = datetime(2026, 12, 22, 23, 30, tzinfo=TZ)
END = datetime(2026, 12, 23, 12, 0, tzinfo=TZ)
SEEDS = range(1001, 1031)


def allowed(now):
    return START <= now < END


def capacity(free, active, pending):
    # Reserve roughly 15% for other applications and 13% for each starting child.
    if free is None or free < 28 or active >= 4:
        return False
    return free - 13 * pending >= 28


def memory_free():
    try:
        result = subprocess.run(['/usr/bin/memory_pressure', '-Q'],
                                capture_output=True, text=True, timeout=5, check=True)
        match = re.search(r'free percentage:\s*(\d+)%', result.stdout)
        return int(match[1]) if match else None
    except (OSError, subprocess.SubprocessError):
        return None


def stop_child(proc):
    if proc.poll() is None:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def write_status(state, reason, completed):
    status = dict(state=state, reason=reason, completed=len(completed), target=30,
                  completed_seeds=sorted(completed),
                  updated_utc=datetime.now(ZoneInfo('UTC')).strftime('%Y-%m-%dT%H:%M:%SZ'))
    temp = ROOT / 'BATCH-STATUS.tmp'
    temp.write_text(json.dumps(status, indent=2) + '\n')
    temp.replace(ROOT / 'BATCH-STATUS.json')
    from render_report import render
    render(status)


def valid(folder, seed):
    import csv
    try:
        with (folder / 'run.csv').open() as stream:
            row = next(csv.DictReader(stream))
        return (row['setting'] == 'Preferred' and int(row['seed']) == seed
                and int(row['periods']) == 500 and row['observer'].upper() == 'TRUE'
                and all((folder / name).exists() for name in
                        ('regional.csv', 'original-result.rds', 'session.txt'))
                and ((folder / 'owners.npz').exists() or all(
                    (folder / f'{r}-{m}.bin').exists()
                    for r in ('China', 'Europe') for m in ('strict', 'largest'))))
    except (OSError, KeyError, ValueError, StopIteration):
        return False


def main():
    if not allowed(datetime.now(TZ)):
        raise SystemExit('Outside scheduled overnight window; nothing started.')
    OUT.mkdir(parents=True, exist_ok=True)
    lock = (OUT / '.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    sources = ['run.R', 'source/archive/R/Maincode.R', 'source/archive/R/Start.R',
               'inputs/authors-inputs.rds', 'measure.py', 'overnight.py',
               'render_report.py', 'run_batch.py']
    config = dict(setting='Preferred', seeds=list(SEEDS), periods=500, max_workers=4,
                  start=START.isoformat(), deadline=END.isoformat(), nice=19,
                  taskpolicy='-b', threads=1,
                  sha256={s: hashlib.sha256((ROOT / s).read_bytes()).hexdigest() for s in sources})
    config_path = OUT / 'overnight-config.json'
    if config_path.exists() and json.loads(config_path.read_text()) != config:
        raise SystemExit('Configuration differs from existing overnight outputs.')
    config_path.write_text(json.dumps(config, indent=2) + '\n')
    from run_batch import refresh
    completed = set()
    for seed in SEEDS:
        folder = OUT / f'seed{seed}'
        if valid(folder, seed):
            completed.add(seed)
        elif folder.exists():
            dest = OUT / f'partial-{seed}-{time.time_ns()}'
            folder.rename(dest)
    env = os.environ.copy()
    env.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               VECLIB_MAXIMUM_THREADS='1', MKL_NUM_THREADS='1')
    active = {}
    stopping = False
    def request_stop(signum, frame):
        nonlocal stopping
        stopping = True
    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    def deadline_watchdog():
        while not stopping:
            if datetime.now(TZ) >= END:
                for proc, _ in list(active.values()):
                    try:
                        os.killpg(proc.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                return
            time.sleep(0.5)
    watchdog = threading.Thread(target=deadline_watchdog, daemon=True)
    watchdog.start()
    awake = subprocess.Popen(['/usr/bin/caffeinate', '-i', '-w', str(os.getpid())])
    pending = list(s for s in SEEDS if s not in completed)
    last_launch = 0.0
    reason = 'All histories completed'
    try:
        refresh(OUT, 30)
        write_status('running', 'Scheduled overnight run', completed)
        heartbeat = time.monotonic()
        while (pending or active) and not stopping and allowed(datetime.now(TZ)):
            for seed, (proc, started) in list(active.items()):
                code = proc.poll()
                if code is None:
                    continue
                del active[seed]
                if code == 0 and valid(OUT / f'seed{seed}', seed):
                    completed.add(seed)

                else:
                    stopping = True
                    reason = f'Seed {seed} failed with exit {code}; partial output retained'
            if stopping:
                break
            if time.monotonic() - heartbeat >= 60:
                pulse = dict(state='running', completed=len(completed),
                             completed_seeds=sorted(completed), active_seeds=sorted(active),
                             free_percent=memory_free(), updated= datetime.now(TZ).isoformat())
                (OUT / 'heartbeat.json').write_text(json.dumps(pulse, indent=2) + '\n')
                heartbeat = time.monotonic()
            free = memory_free()
            if free is not None and free < 15 and active:
                seed = max(active, key=lambda s: active[s][1])
                stop_child(active.pop(seed)[0])
                pending.insert(0, seed)
                folder = OUT / f'seed{seed}'
                if folder.exists():
                    folder.rename(OUT / f'partial-{seed}-{time.time_ns()}')
                last_launch = time.monotonic()
            now = time.monotonic()
            # Let each R process allocate before considering another.
            if allowed(datetime.now(TZ)) and pending and now - last_launch >= 15 and capacity(free, len(active), 0):
                seed = pending.pop(0)
                cmd = ['/usr/sbin/taskpolicy', '-b', '-d', 'throttle', '/usr/bin/nice', '-n', '19',
                       '/opt/homebrew/bin/Rscript', str(ROOT / 'run.R'), 'Preferred', str(seed), '500',
                       str(OUT / f'seed{seed}'), '1']
                with (OUT / f'seed{seed}-{time.time_ns()}.log').open('w') as log:
                    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                                            env=env, start_new_session=True)
                active[seed] = (proc, now)
                last_launch = now
            time.sleep(2)
        if stopping and reason == 'All histories completed':
            reason = 'Interrupted'
        elif pending or active:
            if not stopping:
                reason = 'Noon deadline reached'
    except Exception as error:
        reason = f'Runner error: {error}'
        raise
    finally:
        stopping = True
        for proc, _ in active.values():
            stop_child(proc)
        for seed in active:
            folder = OUT / f'seed{seed}'
            if valid(folder, seed):
                completed.add(seed)
            elif folder.exists():
                folder.rename(OUT / f'partial-{seed}-{time.time_ns()}')
        awake.terminate()
        awake.wait()
        refresh(OUT, 30)
        write_status('complete' if len(completed) == 30 else 'stopped', reason, completed)
        lock.close()


if __name__ == '__main__':
    main()
