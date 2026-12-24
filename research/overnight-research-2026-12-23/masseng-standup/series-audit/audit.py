from pathlib import Path
import json,hashlib
import pandas as pd
L=Path.home()/'overnight-research-local/historical/expanded_matrix/education/extract/lower_secondary_net_enrolment'
p=next(L.glob('*.csv'))
meta=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data/meta.json'
countries={k for k,v in json.loads(meta.read_text()).items() if v['region']!='Aggregates'}
x=pd.read_csv(p);x=x[x.Code.isin(countries)&x.Year.isin([2005,2010])]
assert not x.duplicated(['Code','Year']).any()
rows=[]
for sex in ['Girls','Boys']:
 a=x.pivot(index='Code',columns='Year',values=sex).dropna();a['change']=a[2010]-a[2005];a['sex']=sex
 a=a.rename(columns={2005:'value_2005',2010:'value_2010'});rows.append(a.reset_index())
r=pd.concat(rows); out=Path(__file__).resolve().parent
r.sort_values(['sex','change'],ascending=[True,False]).to_csv(out/'country_changes.csv',index=False)
summary={sex:{'countries':len(z),'increase_40pp_or_more':int((z.change>=40).sum()),'decrease_40pp_or_more':int((z.change<=-40).sum()),'median_change':float(z.change.median())} for sex,z in r.groupby('sex')}
summary['source_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2));print(r.sort_values('change',ascending=False).head(8).to_string(index=False))
