from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parent;s=(P/'run.py').read_text().split("out=P/'draws'")[0];ns={'__file__':str(P/'run.py')};exec(compile(s,'grouping_prefix','exec'),ns);g=ns['g'];mem=g.mask(np.arange(g.C));refs=[]
for s,old,raw in zip(ns['specs'],ns['legacy'],ns['raws']):
 a=g.fit_edge(old,mem);b,status=ns['exact'](raw,mem,s[2]);refs.append({'spec':s,'legacy':a,'joint':b,'status':status})
meta=[{'index':i,'name':ns['G'][i]['name'],'family':ns['G'][i]['family'],'groups':len(ns['G'][i]['groups'])} for i in ns['selected']];(P/'reference.json').write_text(json.dumps({'references':refs,'selected_groupings':meta},indent=2)+'\n');print('references',len(refs),'completed',sum(r['legacy'] is not None and r['joint'] is not None for r in refs))
