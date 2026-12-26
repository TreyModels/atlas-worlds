from pathlib import Path
import json
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
d=pd.read_csv(root/'service_windows.csv')
archive=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'
for name,source in [('income','gdppc_log'),('urban','urban')]:
    vals={(c,int(t)):v for c,t,v in json.loads((archive/(source+'.json')).read_text()) if isinstance(v,(int,float))}
    def level(offset):
        x=np.array([vals.get((c,t+offset),np.nan) for c,t in zip(d.code,d.year)])
        return np.log(np.where(x>0,x,np.nan))*100 if name=='income' else x
    d[name+'_base']=level(0)
    for label,start in [('pre',-5),('during',0),('post',5)]:
        d[name+'_'+label]=level(start+5)-level(start)
d.to_csv(root/'followup_inputs.csv',index=False)
