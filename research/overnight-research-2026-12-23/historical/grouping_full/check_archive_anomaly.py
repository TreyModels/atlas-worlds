import pickle,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent;D=pickle.load(open('/Users/treymenefee/atlas-work-2026-11-23/server_backup/groups_out/final400.pkl','rb'));m=json.load(open(p/'metadata_0.json'));idx=m['specs'].index(['flfp','electricity',0]);j=D['specs'].index(('flfp','electricity',0));Z=D['res'][0]['z'][:,j];pb,pse,_,_,_=D['res'][0]['pooled'];ref=np.sign(pb[j]);offset=0
for gi,group in enumerate(D['meta']):
 for label,tag,members in group['groups']:
  z=Z[offset];
  if np.isfinite(z) and abs(abs(float(z))-1.96)<0.005:print('group',gi,'label',label,'archived_z',float(z),'reference_sign',float(ref))
  offset+=1
print('archived_grouping_count',len(D['meta']),'cells',len(Z),'group_count_in_new',sum(x['group_count'] for x in m['groups']))
