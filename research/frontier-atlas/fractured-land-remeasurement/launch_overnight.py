"""Detach the scheduled overnight runner from the invoking terminal."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
TZ = ZoneInfo('Asia/Shanghai')
START = datetime(2026, 12, 22, 23, 30, tzinfo=TZ)
END = datetime(2026, 12, 23, 12, 0, tzinfo=TZ)


def main():
    now = datetime.now(TZ)
    if not START <= now < END:
        raise SystemExit('Outside scheduled overnight window; nothing launched.')
    runtime = ROOT / 'runtime'
    runtime.mkdir(exist_ok=True)
    command = ['/usr/sbin/taskpolicy', '-b', '-d', 'throttle',
               '/usr/bin/nice', '-n', '19', sys.executable, str(ROOT / 'overnight.py')]
    log_path = runtime / 'overnight-launch.log'
    with log_path.open('a') as log:
        proc = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=subprocess.STDOUT,
                                start_new_session=True)
    job = dict(pid=proc.pid, command=command, log=str(log_path),
               launched=now.isoformat(), mode='detached session')
    (runtime / 'OVERNIGHT-JOB.json').write_text(json.dumps(job, indent=2) + '\n')
    (ROOT / 'JOB.json').write_text(json.dumps(job, indent=2) + '\n')
    print(json.dumps(job, indent=2))


if __name__ == '__main__':
    main()
