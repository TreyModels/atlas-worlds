"""Three-country exploratory description, no cross-country inference."""
import json
from pathlib import Path
import numpy as np
root=Path('/Users/treymenefee/atlas-work-2026-11-23/gatejobs/research/masseng-v6/model/countries');f={(i,int(y)):float(v) for i,y,v in json.load(open('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data/fertility.json')) if v is not None};out=[]
for c in ('HKG','PHL','KHM'):
 x=json.load(open(root/c/'wdi_series.json'));ner={int(y):float(v) for y,v in x.get('SE.SEC.NENR',{}).items() if v is not None};ger={int(y):float(v) for y,v in x.get('SE.SEC.ENRR',{}).items() if v is not None};years=sorted(y for y in ner if y in ger and (c,y) in f);ten=[y for y in years if (c,y+10) in f];r={'country':c,'common_years_NER_GER_fertility':len(years),'ten_year_forward_common':len(ten)}
 if len(years)>=3:
  Y=np.array([f[c,y] for y in years]);r['contemporaneous_correlation_NER']=float(np.corrcoef([ner[y] for y in years],Y)[0,1]);r['contemporaneous_correlation_GER']=float(np.corrcoef([ger[y] for y in years],Y)[0,1])
 if len(ten)>=3:
  Y=np.array([f[c,y+10]-f[c,y] for y in ten]);r['forward_change_correlation_NER']=float(np.corrcoef([ner[y] for y in ten],Y)[0,1]);r['forward_change_correlation_GER']=float(np.corrcoef([ger[y] for y in ten],Y)[0,1])
 out.append(r)
obj={'status':'descriptive_inconclusive','caveat':'Only three non-random jurisdictions, transcribed 2026-11-21 WDI enrollment cache, irregular and sparse years, overlapping windows; no p values, no causal claim, cannot generalize; fertility from separate archived snapshot. Same-support correlations do not adjust trends or confounding.','results':out};Path(__file__).with_name('ner_description.json').write_text(json.dumps(obj,indent=2)+'\n');print(json.dumps(obj,indent=2))
