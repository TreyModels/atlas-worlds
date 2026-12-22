import pandas as p, numpy as n, csv, pathlib, re
def quad(f,a,b,points):
 x=n.linspace(a,b,160001); return [n.trapz(n.array([f(i) for i in x]),x)]
def brentq(f,a,b):
 assert f(a)*f(b)<0
 for i in range(64):
  c=(a+b)/2
  if f(a)*f(c)>0: a=c
  else: b=c
 return (a+b)/2
P=pathlib.Path('model/hydraulic')
def rd(path):return p.read_csv(P/path)
a=p.read_csv('paper/archive-index.csv')
for x in a.itertuples():
 with open(x.path_from_project_root) as f:
  it=csv.reader(f); assert '; '.join(next(it))==x.columns and sum(1 for _ in it)==x.data_rows
print('archive',len(a),a.data_rows.sum())
s=pathlib.Path('paper/source-appendix.md').read_text()
matches=re.findall(r'^## (.+?)\n.*?^~~~~\w+\n(.*?)\n~~~~$',s,re.M|re.S)
print('listings',len(matches),[name for name,body in matches if pathlib.Path(name).read_text().rstrip()!=body])
for reg in ['china','europe']:
 g=rd(f'geography-results/{reg}-endpoints.csv').query('geography=="terrain" and severity=="severe" and pressure=="concentrated"')
 print(reg,'original',sum(g.first_unified.between(1,250)),sum(g.first_unified>0),sum(g.final_states==1))
 g=rd(f'geography-stress-results/{reg}.csv')
 for (case,profile),x in g.groupby(['case','profile']):
  assert sorted(x.seed)==list(range(1007,1031))
  y=rd('geography-stress-results/summary.csv').query('region==@reg and case==@case and profile==@profile').iloc[0]
  assert y.ending_unified==sum(x.final_states==1) and (case=='unified_start' or y.unified_by_250==sum(x.first_unified.between(1,250)))
 for profile,x in g.groupby('profile'):
  w=x.pivot(index='seed',columns='case',values='final_states')==1
  print('equal vs ref', profile,sum(w.equal_route_scale & ~w.reference),sum(w.reference & ~w.equal_route_scale),x.query('case=="equal_route_scale"').route_scale.iloc[0])
 x=rd(f'cascade-results/{reg}-endpoints.csv').query('starting_states==7 and coalition==1')
 print(x.groupby(['reinvest','natural_shocks']).agg({'first_unified':['min','median'],'qin_like':'sum','breakaways':'mean','whole_absorptions':'mean','seed':'size'}).to_string())
 x=rd(f'legitimacy-results/{reg}-endpoints.csv')
 assert x.groupby(['profile','seed']).first_unified.nunique().eq(1).all()
 print(x.query('arm in ["zero","strong_contingent","strong_fixed"]').groupby(['profile','arm']).years_unified.mean().round(2))
 x=rd(f'spoils-results/{reg}-endpoints.csv')
 for pr,k in x.groupby('profile'):
  w=k.pivot(index='seed',columns='arm',values='first_unified')
  b=w.neither; t=w.treasury_only; sel=(t>0)&(b>0)
  print('cash',pr,len(b),sum(sel),sum(sel&(t<b)),sum(sel&(t>b)),sum((t>0)!=(b>0)),k.groupby('arm').unified_years.mean().to_dict())
 x=rd('control-results/accessions.csv').query('region==@reg and profile=="north" and mode=="overlapping"')
 y=x[x.year<=1950]; it=y.integration_year.between(y.year+1,y.year+50); rev=y.end_year.between(y.year,y.year+50)
 print('control',len(x),sum(x.claimant_tax_share_before_gain>0),len(y),it.sum(),rev.sum(),(rev&it).sum(),(y.integration_year-y.year)[it].median())
 x=rd('alliance-results/endpoints.csv').query('profile=="north" and region==@reg').pivot(index='seed',columns='arm',values='first_failure_year').isna()
 print('alliance',len(x),x.alliance.sum(),x.tilly_alliance.sum())
 x=rd('crisis-stress-results/endpoints.csv').query('region==@reg and case in ["no_alliances","no_alliances_no_pandemics"]')
 print('crisis',x.groupby('case').breakaways.apply(lambda s: (len(s),sum(s>0))))
x=rd('results/paired-years.csv').query('year==11 and arm in ["no_spillovers","observed_geography"]')
print(x.groupby(['arm','regime']).agg({'seed':'size','largest_network':'mean','active_links':'mean'}))
for seat,M,edge in [(.55,.5,1),((1-(1500/40000)**(1/3))/2,100*(1500/40000)**(2/3),.5)]:
 strength=lambda x:M-100*(x-seat)**2
 residual=lambda x:20-35*x-strength(x)
 root=brentq(residual,0,min(seat+.01,edge))
 print('integrals',seat,root,[(cut,floor,quad(lambda x:20-35*x-(max(0,strength(x)) if floor else strength(x)),0,cut,points=[max(0,min(cut,seat-(M/100)**.5))])[0]) for cut in [root,seat] for floor in [False,True]])
