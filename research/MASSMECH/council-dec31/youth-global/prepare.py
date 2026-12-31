"""Join national rates to the locked MASSMECH school panels and keep source identifiers."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
root = Path(__file__).resolve().parent
raw = Path.home()/'overnight-research-local'
repo = root.parent.parent
files = [raw/'youth-response/ages.csv', repo/'trajectories/data/panel.csv.gz',
         repo/'matrix-dec31/completion.csv',repo/'matrix-dec31/income.csv',
         repo/'council-dec31/joint/panel.csv.gz', raw/'massmech-ilo/UNE_DEAP_SEX_AGE_RT_A.csv.gz']
if not files[4].exists():
    files[4] = root.parent/'joint/panel.csv.gz'


def surveys():
    # The observed sample requires the same source and age classification in all four dates.
    d = pd.read_csv(files[5], low_memory=False)
    d = d[d.sex.eq('SEX_T') & d.classif1.isin(['AGE_YTHADULT_Y15-24','AGE_YTHADULT_YGE25'])]
    d = d[d.obs_status.isna() & d.time.between(1991,2025)]
    d = d.rename(columns={'time':'year','ref_area':'code'})
    d['band'] = np.where(d.classif1.eq('AGE_YTHADULT_Y15-24'),'young','adult')
    d = d[d.code.str.len().eq(3) & d.code.ne('USA') & d.obs_value.between(0,100)]
    index = ['code','year','source','band']
    d = d.drop_duplicates(index+['obs_value']).drop_duplicates(index,keep=False)
    a = d.pivot(index=['code','year','source'], columns='band', values='obs_value').reset_index()
    a = a.dropna(subset=['young'])
    a.to_csv(root/'observed.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    return a


def build():
    w = pd.read_csv(root/'wdi.csv.gz')
    w = w[w.code.ne('USA') & w.code.str.len().eq(3)].set_index(['code','year'])
    income = pd.read_csv(files[3]).set_index('iso_code').income_group
    ages = pd.read_csv(files[0]).rename(columns={'Code':'code','Year':'year','Ages 15-24':'youth',
                                           'Ages 25-64':'adults','Ages 65+':'older'})
    ages = ages[ages.code.isin(income.index)].set_index(['code','year'])
    ages['adult_count'] = ages.adults + ages.older
    d = w.join(ages[['youth','adult_count']],how='inner')
    d['income_group'] = d.index.get_level_values('code').map(income)
    d['gdp_log'] = 100*np.log(d.gdp.where(d.gdp.gt(0)))
    d['youth_unemp_pop'] = d.youth_u*d.youth_lfp/100
    d['youth_out'] = 100-d.youth_lfp
    d['youth_no_job'] = 100-d.youth_emp
    d['adult_lf'] = (d.all_lfp*(d.adult_count+d.youth)-d.youth_lfp*d.youth)/100
    d['adult_u'] = (d.all_u*d.all_lfp*(d.adult_count+d.youth)-d.youth_u*d.youth_lfp*d.youth)/(100*d.adult_lf)
    d['adult_u'] = d.adult_u.where(d.adult_u.between(0,100))
    d['youth_excess'] = d.youth_u - d.adult_u
    d['youth_log'] = 100*np.log(d.youth.where(d.youth.gt(0)))
    d['youth_unemp_count'] = d.youth_unemp_pop*d.youth/100
    d['youth_employed_count'] = d.youth_emp*d.youth/100
    d['emp_identity'] = d.youth_lfp*(1-d.youth_u/100)
    assert (d.emp_identity-d.youth_emp).abs().max()<.02
    t = pd.read_csv(files[1])
    t = t[t.stage.eq('tertiary')].set_index(['code','year'])
    d = d.join(t[['region','fold','age','roll','ratio']].rename(columns={'age':'tertiary_age','roll':'tertiary_uis_roll','ratio':'tertiary_uis'}))
    d['tertiary_logroll'] = 100*np.log(d.tertiary_uis_roll.where(d.tertiary_uis_roll.gt(0)))
    ed = pd.read_csv(files[4])
    for stage in ['lower','upper','primary']:
        x = ed[(ed.edition=='nov') & (ed.stage==stage)].set_index(['code','year'])
        d[stage+'_gross'] = x.gross.where(x.gross.between(1,175))
        d[stage+'_age'] = x.age.where(x.age.gt(0))
        d[stage+'_net'] = x.net.where(x.clean)
        d[stage+'_logroll'] = 100*np.log(x.roll.where(x.roll.gt(0)))
    staff = pd.read_csv(root.parent/'age-staff'/'annual.csv.gz',low_memory=False)
    upper = staff[(staff.stage=='upper') & (staff.edition=='nov')].set_index(['code','year'])
    d['upper_logstaff'] = 100*np.log(upper.staff.where(upper.staff_clean & upper.staff.gt(0)))
    comp = pd.read_csv(files[2])
    d['upper_completion'] = comp[comp.stage.eq('upper')].set_index(['code','year']).modelled
    for level in ['lower','upper','tertiary','primary']:
        d[level+'_age_log'] = 100*np.log(d[level+'_age'].where(d[level+'_age'].gt(0)))
    d = d.reset_index().sort_values(['code','year'])
    d['region'] = d.groupby('code').region.transform('first')
    d['fold'] = d.groupby('code').fold.transform('first')
    d.to_csv(root/'panel.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print('Sample sizes',d.groupby('income_group').code.nunique().to_dict())
    print('School coverage', d[['upper_gross','upper_net','upper_completion','tertiary_gross','tertiary_uis','upper_logstaff']].count().to_dict())
    print('Coverage by year',d.groupby('year')[['youth_u','reported_u','upper_gross','tertiary_gross']].count().tail(5))
    print('Identity error', (d.emp_identity-d.youth_emp).abs().max())
    print('Observed youth by year',surveys().groupby('year').code.nunique().tail(5))
    files.append(root.parent/'age-staff'/'annual.csv.gz')
    (root/'inputs.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in files))


if __name__=='__main__':
    build()
