"""Run the prior simulator unchanged except for the panel and the main sample restriction."""
from pathlib import Path
from sys import executable
import subprocess
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
src=out.parent
rebound=src/'rebound'
code=(rebound/'simulate.py').read_text()
code=code[:code.index("p = pd.read_csv('trajectories/")]+"""p = pd.read_csv(root.parent/'joint/panel.csv.gz').query("stage==@stage and edition=='nov'").sort_values(['code','year'])
"""+code[code.index("p['ratio'] ="):]
code=code[:code.index('    ref = pd.read_csv(')]+"""    ref = pd.read_csv(root/'windows.csv.gz').query("stage==@stage and edition=='nov' and selected")
"""+code[code.index('    expected = set('):]
code=code.replace("[('main',3),('clean',3),('first',3),('five',5)]","[('main',3)]")
run=out/'simulate_nov.py'
run.write_text(code)
for cut in [0,2006]:
    subprocess.run([executable,str(run),'--stage','upper','--cut',str(cut)],check=True)
rows=[]
for cut in [0,2006]:
    file=f'upper-{cut}'
    obs=pd.read_csv(out/f'{file}-observed.csv').iloc[0]
    ref=pd.read_csv(out/'estimates.csv').query("stage=='upper' and method=='rebound' and edition=='nov' and cut==@cut").iloc[0]
    assert np.allclose([obs.positive,obs.control_positive,obs.later],[ref.positive,ref.control_positive,ref.later])
    for ed,folder in [('fixed_Feb',rebound),('revised_Nov',out)]:
        draws=pd.read_csv(folder/f'{file}-draws.csv.gz').query("sample=='main' and systems>=10 and controls>=10")
        for name,g in draws.groupby('model'):
            for k in ['positive','positive_gap','later','growth','restart']:
                x=g[k]
                p=(x>=obs[k]).mean()
                rows.append(dict(cut=cut,model=name,source=ed,measure=k,observed=obs[k],mean=x.mean(),lo=x.quantile(.025),hi=x.quantile(.975),n=len(x),tail=p,mcse=np.sqrt(p*(1-p)/len(x))))
summary=pd.DataFrame(rows)
summary.to_csv(out/'simulation.csv',index=False)
print(summary.query("measure=='positive' and model in ['serial','level_noise','empirical']").round(3).to_string(index=False))
