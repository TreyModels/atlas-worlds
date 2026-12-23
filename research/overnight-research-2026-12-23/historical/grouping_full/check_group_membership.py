import os,pickle,json,sys
from pathlib import Path
os.environ['GM_DATA']='/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data';P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));import gm_core as g
D=pickle.load(open('/Users/treymenefee/atlas-work-2026-11-23/server_backup/groups_out/final400.pkl','rb'));G=g.make_groupings();bad=[]
for i,(old,new) in enumerate(zip(D['meta'],G)):
 for j,(a,b) in enumerate(zip(old['groups'],new['groups'])):
  left=set(a[2]);right={g.ISOS[int(k)] for k in b[2]}
  if left!=right:bad.append({'grouping_index':i,'group_index':j,'name':new['name'],'different_members':len(left^right)})
print('group membership differences',bad)
(P/'membership_check.json').write_text(json.dumps({'differences':bad},indent=2)+'\n')
