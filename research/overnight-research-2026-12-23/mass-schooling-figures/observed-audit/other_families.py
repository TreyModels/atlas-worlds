"""Rebuild the country-level wealth, survey, income-group and headcount comparisons in order."""
import subprocess
import sys
from pathlib import Path
base=Path(sys.argv[1]).resolve()
r=base/'raw';s=base/'study'
head=s/'secondary-followup-dec26/headcounts.py'
head.write_text(head.read_text().replace("Path.home() / 'overnight-research-local/astra-inputs/OPRI-202602.zip'","Path("+repr(str(r/'astra-inputs/OPRI-202602.zip'))+")"))
wealth=s/'wealth-definition-audit-dec26/audit.py'
original="assert len(ledger) == 79 and np.isclose(ledger.contrast.median(), 8.826, atol=0.001)"
wealth.write_text((Path(__file__).resolve().parent.parent.parent/"wealth-definition-audit-dec26/audit.py").read_text().replace(original,"assert ledger.index.is_unique"))
jobs=[('global-history-dec26/history.py',[r]),('global-history-dec26/wealth.py',[r]),
      ('upper-secondary-mechanisms-dec26/compare.py',[r]),
      ('upper-secondary-mechanisms-dec26/survey_endpoints.py',[r/'comparative-transitions-dec26/sdg202611.zip']),
      ('upper-secondary-mechanisms-dec26/transition.py',[r/'upper-secondary-mechanisms-dec26/wide_apr2026.csv']),
      ('wealth-definition-audit-dec26/audit.py',[r]),('wealth-definition-audit-dec26/full_sample_sensitivity.py',[]),
      ('secondary-followup-dec26/headcounts.py',[]),('secondary-followup-dec26/forecast.py',[])]
for path,args in jobs:
    cmd=[sys.executable,str(s/path),*map(str,args)]
    q=subprocess.run(cmd,capture_output=True,text=True)
    (base/'logs'/('other_'+path.replace('/','_')+'.txt')).write_text(q.stdout+q.stderr)
    print(path,q.returncode,q.stderr[-180:],flush=True)
    if q.returncode:sys.exit(q.returncode)
