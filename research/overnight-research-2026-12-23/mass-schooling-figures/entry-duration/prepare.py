"""Build compact country-level inputs from the sources listed in fetch.py and README."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

out=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('cache',type=Path)
p.add_argument('wide',type=Path)
args=p.parse_args()
members=pd.read_csv(out.parent/'shrinking-cohorts/scorecard.csv')[['code','system','expanded']]
countries=set(members.code)
geo={'EL':'GRC','IS':'ISL','UK':'GBR','MK':'MKD','RS':'SRB','UA':'UKR','CA':'CAN',
     'KR':'KOR','CL':'CHL','CN':'CHN','ID':'IDN','MA':'MAR','ZA':'ZAF'}
def save(d,name):
    d.to_csv(out/name,index=False,float_format='%.10g')

def read_euro(path,metric):
    j=json.loads(path.read_text())
    geo_axis=j['id'].index('geo')
    year_axis=j['id'].index('time')
    axes={k:{i:v for v,i in j['dimension'][k]['category']['index'].items()} for k in ('geo','time')}
    rows=[]
    for key,val in j['value'].items():
        cell=np.unravel_index(int(key),j['size'])
        code=geo.get(axes['geo'][cell[geo_axis]])
        year=int(axes['time'][cell[year_axis]])
        if code in countries and 2000<=year<=2019:
            rows.append(dict(code=code,year=year,**{metric:val,metric+'_flag':j.get('status',{}).get(key,'')}))
    return pd.DataFrame(rows).set_index(['code','year'])
frames=[]
for vintage,metrics in [('old',['entry','roll']),('new',['entry','roll','grad'])]:
    series=[read_euro(args.cache/(vintage+'_'+k+'.json'),k) for k in metrics]
    frames.append(pd.concat(series,axis=1).reset_index().assign(classification=vintage))
save(pd.concat(frames).sort_values(['code','classification','year']),'eu_input.csv')

r=pd.read_csv(args.cache/'repetition.csv')
select=(r.AGE.eq('_T') & r.EDUCATION_LEV.eq('ISCED11_34') & r.EDUCATION_TYPE.eq('FE_INIT') & r.GRADE.eq('_T') &
        r.SEX.eq('_T') & r.INTENSITY.eq('_T') & r.INST_TYPE_EDU.eq('INST_EDU') & r.UNIT_MEASURE.eq('PS') & r.UNIT_MULT.eq(0))
r=r.loc[select,['REF_AREA','TIME_PERIOD','MEASURE','OBS_VALUE','OBS_STATUS']].copy()
assert not r.duplicated(['REF_AREA','TIME_PERIOD','MEASURE']).any()
r.columns=['code','year','measure','count','flag']
save(r.sort_values(['code','year','measure']),'repeat_input.csv')

cols=['iso_code','year','survey','category','trans_lowsec_m','trans_lowsec_no','comp_upsec_v2_m','comp_upsec_v2_no']
s=pd.read_csv(args.wide,encoding='latin1',usecols=cols)
s=s[s.iso_code.isin(countries)&s.category.eq('Total')&s.year.between(2000,2019)&s.trans_lowsec_m.notna()].copy()
s=s.rename(columns={'iso_code':'code','trans_lowsec_m':'transition','trans_lowsec_no':'transition_n',
                    'comp_upsec_v2_m':'completion','comp_upsec_v2_no':'completion_n'})
s['year']=s.year.astype(int)
for k in ['transition','completion']: s[k]*=100
save(s.drop(columns='category').sort_values(['code','year','survey']),'survey_input.csv')

base=pd.read_csv(out.parent/'shrinking-cohorts/annual.csv').query('2000<=year<=2019')
save(base[['code','year','roll','upper_completion','upper_years']].merge(members,on='code',validate='many_to_one'),'uis_input.csv')
cross=pd.read_csv(out.parent.parent/'cross-level-dec26/annual_panel.csv.gz')
cross=cross[cross.code.isin(countries)&cross.year.between(2000,2019)&cross.admin_grad.notna()]
save(cross[['code','year','admin_grad']].merge(pd.read_csv(out.parent.parent/'cross-level-dec26/administrative_sources.csv')[['code','source']],on='code'),'grad_input.csv')
files=[args.wide,*[args.cache/n for n in ['old_entry.json','old_roll.json','new_entry.json','new_roll.json','new_grad.json','repetition.csv','past_epop.rda']]]
(out/'source_hashes.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},indent=2)+'\n')
