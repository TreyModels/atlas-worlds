"""Run a named MASSMECH job. Concurrent invocations wait for the active job."""
import argparse
import fcntl
import os
from pathlib import Path
import subprocess
import sys
import tempfile

jobs = {"matrix": "run_productivity_matrix.py", "forecast": "forecast_productivity.py",
        "mechanisms": "test_mechanisms.py", "audit": "replay_leads.py"}
parser = argparse.ArgumentParser()
parser.add_argument("job", choices=jobs)
job = parser.parse_args().job
env = os.environ.copy()
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    env[key] = "1"
with (Path(tempfile.gettempdir()) / f"massmech-{os.getuid()}.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    subprocess.run([sys.executable, Path(__file__).with_name(jobs[job])], env=env, check=True)
