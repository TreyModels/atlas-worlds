"""Compare independent transcription and Holm arithmetic, including rounding extremes."""
from pathlib import Path
from math import isclose,isnan
import csv
root=Path(__file__).resolve().parent
left=['target','used','employed','earnings','assessment','assessment_interaction',
      'hire','hire_interaction','further_study','further_study_interaction']
right=['search','report','employment','earnings_ihs','belief','belief_x','hire','hire_x','study','study_x']
with (root/'results.csv').open(newline='') as f:
    rows={(r['case'],r['key']):r for r in csv.DictReader(f)}
lines=(root/'check.txt').read_text().splitlines()[1:]
independent={s.split()[0]:list(map(float,s.split()[1:])) for s in lines}
assert len(rows)==30 and len(independent)==10
for k,test in zip(left,right):
    b,lo,hi,raw,mn,mid,mx=independent[test]
    main=rows['reported',k]
    compare=[(b,main['b']),(raw,main['p_input']),(mn,rows['stronger',k]['holm10']),
             (mid,main['holm10']),(mx,rows['weaker',k]['holm10'])]
    if isnan(lo):assert main['country']=='ZAF' and not main['lo95'] and not main['hi95']
    else:compare.extend([(lo,main['lo95']),(hi,main['hi95'])])
    assert all(isclose(x,float(y),abs_tol=5.2e-9) for x,y in compare),(k,compare)
print('Ten reported contrasts and 30 adjusted probabilities match.')
