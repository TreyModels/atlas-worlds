"""Read the numerical archives listed by the MASSMECH audit."""
import io
import json
import subprocess
from pathlib import Path
import pandas as pd

here = Path(__file__).resolve().parent
root = here.parents[2]
sources = pd.read_csv(here / 'lead_sources.csv')
def source(lead, fragment=''):
    paths = sources.loc[sources.lead.eq(lead), 'source']
    path = next(p for p in paths if fragment in p)
    if '/blob/' in path:
        sha, name = path.split('/blob/')[1].split('/', 1)
        raw = subprocess.check_output(['git', 'show', f'{sha}:{name}'], cwd=root, text=True)
    else:
        raw = (root/path).read_text()
    return json.loads(raw) if path.endswith('.json') else pd.read_csv(io.StringIO(raw))
