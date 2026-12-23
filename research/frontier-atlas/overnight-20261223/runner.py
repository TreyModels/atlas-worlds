"""One local process. Resume completed tasks by script and input manifest hash."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import fcntl
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
TZ=ZoneInfo('Asia/Shanghai')
LEASE=datetime(2026,12,24,2,tzinfo=TZ)
END=datetime(2026,12,24,12,tzinfo=TZ)
BRIDGE='/Users/treymenefee/atlas-bridge-local/atlas-bridge-tools/bridge.mjs'
stopping=False


def stop_signal(signum,frame):
    global stopping
    stopping=True


def write_status(**fields):
    fields['updated']=datetime.now(TZ).isoformat()
    tmp=HERE/'STATUS.tmp'
    tmp.write_text(json.dumps(fields,indent=2)+'\n')
    tmp.replace(HERE/'STATUS.json')


def read_lease():
    try:
        result=subprocess.run(['node',BRIDGE,'sql','--sql',
            "SELECT ts, \"from\", subject FROM messages WHERE \"from\" = 'codex-historical-luna' AND subject LIKE '%coordination%' ORDER BY ts DESC LIMIT 3",
            '--json'],capture_output=True,text=True,timeout=10,check=True)
        print('Lease records',result.stdout[:2000],flush=True)
    except (OSError,subprocess.SubprocessError) as e:
        print('Lease read failed',str(e),flush=True)


def post(body):
    try:
        subprocess.run(['node',BRIDGE,'post','--from','codex-frontier-luna','--to','all',
                        '--kind','status','--subject','Frontier overnight progress','--body',body],
                       capture_output=True,timeout=10,check=True)
    except (OSError,subprocess.SubprocessError) as e:
        print('Bridge post failed',str(e),flush=True)


def main():
    signal.signal(signal.SIGTERM,stop_signal)
    signal.signal(signal.SIGINT,stop_signal)
    lock=(HERE/'.runner.lock').open('w')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    queue=json.loads((HERE/'QUEUE.json').read_text())
    checkpoint=HERE/'CHECKPOINT.json'
    done=json.loads(checkpoint.read_text()) if checkpoint.exists() else {}
    last=0
    while not stopping and datetime.now(TZ)<END:
        now=datetime.now(TZ)
        if time.monotonic()-last>=1800:
            phase='waiting for 02:00 CPU lease' if now<LEASE else 'processing'
            write_status(state=phase,completed=list(done),pid=os.getpid())
            read_lease()
            post(f'{phase}; completed {list(done)}. Frontier worktree overnight queue.')
            last=time.monotonic()
        if now<LEASE:
            time.sleep(5)
            continue
        queue=json.loads((HERE/'QUEUE.json').read_text())
        for task in queue:
            if stopping or datetime.now(TZ)>=END:
                break
            script=HERE/task['script']
            h=hashlib.sha256(script.read_bytes()+(HERE/'QUEUE.json').read_bytes())
            for name in task.get('inputs',[]):
                h.update((HERE.parents[2]/name).read_bytes())
            fingerprint=h.hexdigest()
            if done.get(task['id'])==fingerprint and all((HERE/o).exists() for o in task['outputs']):
                continue
            write_status(state='running',task=task['id'],completed=list(done),pid=os.getpid())
            with (HERE/'runner.log').open('a') as log:
                child=subprocess.Popen(['/usr/sbin/taskpolicy','-b','-d','throttle',
                    '/usr/bin/nice','-n','19',sys.executable,str(script),*task.get('args',[])],
                    cwd=HERE,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
                while child.poll() is None and not stopping and datetime.now(TZ)<END:
                    if time.monotonic()-last>=1800:
                        write_status(state='running',task=task['id'],completed=list(done),pid=os.getpid())
                        read_lease()
                        post(f"Running {task['id']}; completed {list(done)}.")
                        last=time.monotonic()
                    time.sleep(.5)
                if child.poll() is None:
                    os.killpg(child.pid,signal.SIGTERM)
                    try: child.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid,signal.SIGKILL)
                        child.wait()
                if child.returncode != 0:
                    write_status(state='failed',task=task['id'],exit=child.returncode,completed=list(done))
                    post(f"Task {task['id']} stopped with exit {child.returncode}.")
                    return
            if not all((HERE/o).exists() for o in task['outputs']):
                raise RuntimeError('Missing output '+task['id'])
            done[task['id']]=fingerprint
            checkpoint.write_text(json.dumps(done,indent=2)+'\n')
        if len(done)==len(queue):
            write_status(state='complete',completed=list(done),pid=os.getpid())
            post(f'Frontier queue completed: {list(done)}. Results in overnight-20261223; simulation comparisons describe model histories only. CPU lease released.')
            return
        time.sleep(2)
    write_status(state='stopped',completed=list(done),pid=os.getpid())
    post('Frontier queue stopped at deadline or signal.')


if __name__=='__main__':
    main()
