import sys,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from abc_v13 import *
df,f,d=load('v13toy'); tgt=json.load(open(HERE/'results'/'real_targets_senior.json'))['targets']; rules=df.rule.to_numpy()
S=list(STATS); C=[s for s in S if s not in ('neigh_ratio','rank_gradient','phd_ratio')]
def run(stats,t=tgt,acc=.01):
    Z=logstats(df[stats].to_numpy()); sc=np.median(np.abs(Z-np.median(Z,0)),0)*1.4826
    w,idx,dist=abc_choice(Z,rules,logstats(np.array([t[s] for s in stats])),sc,acc)
    rng=np.random.default_rng(1);ref=[]
    for i in rng.choice(len(df),300,replace=False):
        dd=np.sqrt((((Z-Z[i])/sc)**2).sum(1));dd[i]=np.inf;k=int(acc*len(dd));ref.append(np.mean(np.partition(dd,k)[:k]))
    return {k:round(float(v),2) for k,v in w.items()}, round(float((np.array(ref)<np.mean(dist[idx])).mean()),2), idx
print('n',len(df),'failed',f)
print('ALL8',*run(S)[:2]); w,q,idx=run(C); print('COMP5',w,q)
for s in C: print(' drop',s.ljust(14),*run([x for x in C if x!=s])[:2])
print(' no timing stats', *run([x for x in C if not x.startswith('senior')])[:2])
print(' surge with 2022=32', *run(C,{**tgt,'senior_surge':273/119})[:2])
for a in (.005,.03): print(' acc',a,run(C,acc=a)[0])
for n in ('abc_results','abc_results_comparable'):
    r=json.load(open(d/(n+'.json'))); c=pd.DataFrame(r['self_test']); print(n,'selftest',round(r['self_test_accuracy'],2),{x:f"{c.loc[x,x]}/{c.loc[x].sum()}" for x in ('bus_trust','capacity','mao','bus_delivery','bus_shield','paranoid')})
for r in RULES_B:
    g=df[df.rule==r]; print(r.ljust(13),'growth>=3',round(float((g.senior_growth>=3).mean()),2),'surge>=1.6',round(float((g.senior_surge>=1.6).mean()),2),'medians',round(float(g.senior_growth.median()),2),round(float(g.senior_surge.median()),2))
a=df.iloc[idx]
for r in a.rule.unique():
    g=a[a.rule==r]
    if len(g)>=8:
        cols=[c for c in g.columns if c.startswith('p_') and g[c].notna().any() and c[2:] in ('b_senior','b_data','b_f','b_age','g_trend','a_heir','a_crit','a_d','a_succ','a_shield','succ_mix','h_former','lookback','know','k_max','k_surge','prior_div','div_share','lr','astound','q_reveal')]
        print(r,len(g),'accepted',g[cols].median().round(2).to_dict(),'prior',df[df.rule==r][cols].median().round(2).to_dict())
