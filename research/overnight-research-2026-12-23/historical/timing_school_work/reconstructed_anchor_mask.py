"""Masked historical schooling benchmark against reconstructed series, not observations."""
import csv,json,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;f=P.parent/'anchors/mean-years-of-schooling-2026-12-24.csv';series={}
for r in csv.DictReader(open(f)):
 try:
  if r['code'] and r['mf_youth_and_adults__15_64_years__average_years_of_education']:series[(r['code'],int(r['year']))]=float(r['mf_youth_and_adults__15_64_years__average_years_of_education'])
 except ValueError:pass
selected=['CHN','USA','GBR','JPN','KHM','IDN','VNM'];countries=sorted({c for c,y in series if len(c)==3});out=[]
def pred(c,origin,h,method):
 a=[series.get((c,origin+i)) for i in (0,10,20)]
 if any(v is None for v in a):return None
 if method=='constant':return a[0]
 b=np.polyfit([0,10,20],a,1);return max(0.,float(np.polyval(b,-h)))
for h in (10,30,50):
 for method in ('constant','linear_nonnegative'):
  for c in selected:
   observed=series.get((c,1950-h));prediction=pred(c,1950,h,method);errors=[]
   for other in countries:
    if other==c:continue
    target=series.get((other,2000-h));q=pred(other,2000,h,method)
    if target is not None and q is not None:errors.append(abs(q-target))
   errors.sort();n=len(errors);rank=math.ceil(.9*(n+1));rad=errors[rank-1] if n and rank<=n else None
   item={'country':c,'horizon_years':h,'training_years':[1950,1960,1970],'heldout_year':1950-h,'method':method,'calibration_origin':2000,'calibration_target':2000-h,'calibration_countries':n,'calibration_radius90':rad,'heldout_reconstruction':observed,'prediction':prediction}
   if prediction is not None and observed is not None:item.update(error=prediction-observed,absolute_error=abs(prediction-observed),interval90=[max(0,prediction-rad),prediction+rad] if rad is not None else None,covered90=abs(prediction-observed)<=rad if rad is not None else None,status='complete')
   else:item['status']='missing_training_or_target'
   out.append(item)
obj={'status':'exploratory_reconstruction_masking_not_observed_anchor_validation','source':str(f),'source_online':'https://ourworldindata.org/grapher/mean-years-of-schooling-long-run','target_definition':'Reconstructed average years schooling ages 15–64; not direct historical observations; no wage-employment anchor.','method':'Freeze 1950/60/70 training; mask earlier target. Compare constant and linear nonnegative extrapolation; 90% radius from leave-country-out absolute residuals at fixed origin 2000, same horizon, one residual per country, quantile rank ceil(0.9*(n+1)).','limitations':'Retrospective reconstruction may use future information; targets and calibration share sources, not independent observations. Countries and eras not exchangeable; early target may be outside coverage; calibrated radius is a transfer stress test, not guaranteed coverage. Wage/formal employment historical validation blocked until independent comparable anchors verified.','results':out}
(P/'reconstructed_anchor_mask.json').write_text(json.dumps(obj,indent=2)+'\n');print('completed',sum(r['status']=='complete' for r in out),'missing',sum(r['status']!='complete' for r in out))
for h in (10,30,50):
 for method in ('constant','linear_nonnegative'):
  a=[x for x in out if x['horizon_years']==h and x['method']==method and x['status']=='complete'];print(h,method,'n',len(a),'median_abs_error',round(float(np.median([x['absolute_error'] for x in a])),3) if a else None,'coverage',sum(x['covered90'] for x in a), '/',len(a))
