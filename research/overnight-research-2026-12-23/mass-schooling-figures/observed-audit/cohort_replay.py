"""Keep the original cohort rosters and test evidence from stricter register and school inputs."""
from pathlib import Path
import sys,subprocess
import pandas as pd
base=Path(sys.argv[1]).resolve()
fig=base/'study/mass-schooling-figures'
published=Path(__file__).resolve().parent.parent
def run(where,args):
    subprocess.run([sys.executable,*map(str,args)],cwd=where,check=True)

c=fig/'shrinking-cohorts'
f=c/'analysis.py'
s=f.read_text().replace("pd.read_csv(PARENT/'youth_count_changes.csv')","pd.read_csv("+repr(str(published/'youth_count_changes.csv'))+")")
f.write_text(s)
run(c,['analysis.py','--build',base/'raw/astra-inputs/OPRI-202602.zip'])
run(c,['scorecard.py'])
subprocess.run(['Rscript','timing_models.R'],cwd=c,check=True)
e=fig/'entry-duration'
roster=pd.read_csv(published/'entry-duration/uis_input.csv')[['code','year','system','expanded']]
d=pd.read_csv(c/'annual.csv')[['code','year','roll','upper_completion','upper_years']]
roster.merge(d,on=['code','year'],how='left',validate='one_to_one').to_csv(e/'uis_input.csv',index=False)
g=pd.read_csv(fig.parent/'cross-level-dec26/annual_panel.csv.gz')[['code','year','admin_grad']]
raw=pd.read_csv(published/'entry-duration/grad_input.csv')
raw.drop(columns='admin_grad').merge(g,on=['code','year'],how='left').to_csv(e/'grad_input.csv',index=False)
for filename,metrics in [('eu_input',['entry','roll','grad']),('repeat_input',['count'])]:
    d=pd.read_csv(published/'entry-duration'/(filename+'.csv'))
    for metric in metrics:
        flag='flag' if metric=='count' else metric+'_flag'
        d.loc[~d[flag].fillna('').isin(['','A']),metric]=float('nan')
    d.to_csv(e/(filename+'.csv'),index=False)
run(e,['analyze.py'])
v=fig/'entry-validation'
d=pd.read_csv(published/'entry-validation/annual_registers.csv',keep_default_na=False)
d[d.flag.eq('')].to_csv(v/'annual_registers.csv',index=False)
run(v,['score.py'])
run(v,['participation.py'])
for args in [[],['--skip-year']]:
    run(fig/'nine-systems',['panel.py',base/'raw/astra-inputs/OPRI-202602.zip',*args])
