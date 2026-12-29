"""Outcomes stay outside pair selection. Annual system pairs can recur at other origins."""
from pathlib import Path
import numpy as np
import pandas as pd
import networkx as nx
from common import windows

D = Path(__file__).resolve().parent
S = ['up', 'flat', 'down']
K = ['stage', 'year', 'prior']
A = ['kind','stage','prior']
def write(tab, name):
    tab.to_csv(D/'results'/(name+'.csv'),index=False,float_format='%.11g')

def solve(g, tight, regional):
    # g is sorted by ISO code, has no outcome information, and belongs to a single prior state.
    e, y, p = (g[k].to_numpy() for k in ['ratio','income','previous'])
    i, j = np.triu_indices(len(g),1)
    a, b = (5.,1.20) if tight else (7.5,1.30)
    de = np.abs(e[i]-e[j])
    ri = np.maximum(y[i],y[j])/np.minimum(y[i],y[j])
    ok = (de <= a)&(ri <= b)
    if regional:
        r = g.region.to_numpy()
        ok &= (r[i]==r[j]) & g.region.notna().to_numpy()[i]
    d = ((de[ok]/a)**2 + (np.log(ri[ok])/np.log(b))**2
         + ((p[i[ok]] - p[j[ok]])/10)**2)
    # Common integer denominator preserves comparisons among floating-point edge costs.
    cost = [float(z).as_integer_ratio() for z in d]
    m = max((den for num,den in cost),default=1)
    graph = nx.Graph()
    graph.add_weighted_edges_from((int(u),int(v),-num*(m//den))
                                  for u,v,(num,den) in zip(i[ok],j[ok],cost))
    pairs = nx.max_weight_matching(graph, maxcardinality=True)
    assert nx.is_matching(graph,pairs)
    assert nx.is_maximal_matching(graph,pairs)
    return sorted((min(u,v),max(u,v),-graph[u][v]['weight']/m) for u,v in pairs), graph

def select(q,kind):
    fields = K+['code','region','income','ratio','previous']
    assert not q.duplicated(['stage','code','year']).any()
    ids=[]; neighbours=[]
    for key,g in q[fields].groupby(K,sort=True):
        pairs, graph = solve(g,kind=='tight',kind=='region')
        ix = g.index.to_numpy()
        ids.extend((ix[u],ix[v],distance) for u,v,distance in pairs)
        neighbours.extend((i,graph.degree(j) if j in graph else 0) for j,i in enumerate(ix))
    pair = pd.DataFrame(ids,columns=['i','j','distance'])
    assert pair.i.size and pair[['i','j']].stack().is_unique
    q['candidates']=q.index.map(dict(neighbours))
    q['partner']=''
    for a,b in [('i','j'),('j','i')]:
        q.loc[pair[a],'partner']=q.loc[pair[b],'code'].values
    q['matched']=q.partner.ne('')
    q['no_candidate']=q.candidates.eq(0)
    q['unpaired_with_candidates']=~q.matched & ~q.no_candidate
    cols=['code','outcome','income','ratio','previous','change','droll','pupils','population','region']
    def side(ij,name):
        return q.loc[pair[ij],cols].reset_index(drop=True).add_prefix(name+'_').rename(columns={name+'_code':name})
    pairs=pd.concat([q.loc[pair.i,['kind']+K].reset_index(drop=True),side('i','left'),side('j','right'),pair.distance],axis=1)
    assert (pairs.left<pairs.right).all()
    pairs['discordant']=pairs.left_outcome.ne(pairs.right_outcome)
    pairs['abs_ratio_gap']=(pairs.left_ratio-pairs.right_ratio).abs()
    pairs['abs_prior_gap']=(pairs.left_previous-pairs.right_previous).abs()
    pairs['income_multiple']=np.maximum(pairs.left_income/pairs.right_income,pairs.right_income/pairs.left_income)
    pairs['same_region']=pairs.left_region.eq(pairs.right_region)
    assert pairs.income_multiple.max()<=(1.2 if kind=='tight' else 1.3)
    assert pairs.abs_ratio_gap.max()<=(5 if kind=='tight' else 7.5)
    if kind=='region': assert pairs.same_region.all()
    return pairs

def annotate(q,kind):
    q=q.copy().sort_values(K+['code']).reset_index(drop=True)
    q['kind']=kind
    # Equally-sized groups up to rounding. Average ranks for tied incomes.
    gp=q.groupby(['stage','year']).income
    pct=(gp.rank(method='average')-.5)/gp.transform('size')
    q['income_group']=np.asarray(['low','middle','high'])[(3*pct).astype(int)]
    q['ratio_group']=np.select([q.ratio<50,q.ratio<90],['below50','50to90'],'90plus')
    q['more_pupils']=q.droll>0
    q['fewer_pupils']=q.droll<0
    q['up_without_more']=q.outcome.eq('up')&q.droll.le(0)
    q['down_without_fewer']=q.outcome.eq('down')&q.droll.ge(0)
    q['opposite']=((q.change>0)&(q.droll<0))|((q.change<0)&(q.droll>0))
    q['rebound']=q.prior.eq('down')&q.outcome.eq('up')
    q['regained_rebound']=q.rebound&q.end_ratio.ge(q.previous_start)
    assert np.allclose(q.pupils+q.population,q.change,atol=1.e-7)
    assert np.allclose(q.end_ratio-q.ratio,q.change,atol=1.e-7)
    return q

def transitions(q,dimensions,label):
    base=['kind','stage']+dimensions
    if 'prior' not in dimensions:base.append('prior')
    # Include zero-event cells (provided risk set exists).
    risk=q.groupby(base).agg(eligible=('code','size'),eligible_systems=('code','nunique')).reset_index()
    keys=base+['outcome']
    measures={c:(c,'sum') for c in ['more_pupils','fewer_pupils','up_without_more','down_without_fewer','opposite','regained_rebound']}
    measures['matched_rows']=('matched','sum')
    z=q.groupby(keys).agg(n=('code','size'),systems=('code','nunique'),**measures,
        mean_change=('change','mean'),mean_pupil_component=('pupils','mean'),mean_population_component=('population','mean'),
        median_count_change=('droll','median'),mean_count_change=('droll','mean')).reset_index()
    rows=risk.merge(pd.DataFrame({'outcome':S}),how='cross').merge(z,how='left',on=keys,validate='1:1')
    for c in ['n','systems']+list(measures): rows[c]=rows[c].fillna(0).astype(int)
    rows['share']=rows.n/rows.eligible
    assert np.allclose(rows.groupby(base).share.sum(),1)
    write(rows,'transitions'+label)

def balance(q,p):
    out=[];gaps=[]
    for pooled in [False,True]:
        x=q if not pooled else q.assign(prior='all')
        y=p if not pooled else p.assign(prior='all')
        a=x.groupby(A).agg(eligible=('code','size'),systems=('code','nunique'),matched_rows=('matched','sum'),
            no_candidate=('no_candidate','sum'),unpaired_with_candidates=('unpaired_with_candidates','sum'))
        a['matched_systems']=x[x.matched].groupby(A).code.nunique().reindex(a.index,fill_value=0)
        a['coverage']=a.matched_rows/a.eligible
        assert (a.eligible==a.matched_rows+a.no_candidate+a.unpaired_with_candidates).all()
        b=y.groupby(A).agg(pairs=('left','size'),discordant=('discordant','sum'),same_region=('same_region','sum'),
            mean_ratio_gap=('abs_ratio_gap','mean'),mean_prior_gap=('abs_prior_gap','mean'),
            mean_income_multiple=('income_multiple','mean'),max_ratio_gap=('abs_ratio_gap','max'),
            max_prior_gap=('abs_prior_gap','max'),max_income_multiple=('income_multiple','max'))
        a=a.join(b)
        assert (a.matched_rows==2*a.pairs.fillna(0)).all()
        out.append(a.reset_index())
        for index,g in y.groupby(A):
            for i,hi in enumerate(S):
                for lo in S[i:]:
                    direct=g.left_outcome.eq(hi)&g.right_outcome.eq(lo)
                    reverse=g.left_outcome.eq(lo)&g.right_outcome.eq(hi)&~direct
                    u=g[direct|reverse]
                    r=dict(zip(A,index),first=hi,second=lo,pairs=len(u),distinct_pairs=len(u.drop_duplicates(['left','right'])),
                           systems=len(set(u.left)|set(u.right)))
                    if len(u) and hi!=lo:
                        swap=reverse.loc[u.index]
                        for c in ['ratio','income','previous','change','pupils','population','droll']:
                            l,t=u['left_'+c],u['right_'+c]
                            left,right=l.where(~swap,t),t.where(~swap,l)
                            r[c+'_first']=left.mean()
                            r[c+'_second']=right.mean()
                            r[c+'_gap']=(left-right).mean()
                            if c=='droll':
                                r['first_no_count_growth']=int((left<=0).sum())
                                r['second_no_count_growth']=int((right<=0).sum())
                        assert np.isclose(r['pupils_gap']+r['population_gap'],r['change_gap'])
                    gaps.append(r)
    write(pd.concat(out,ignore_index=True),'pairs_balance')
    write(pd.DataFrame(gaps),'pairs_outcomes')

def run():
    qlist=[];plist=[]
    main=windows('main')
    for kind in ['main','tight','region','narrow','wide','adjoining','spaced','early','clean']:
        q=annotate(main if kind in ['main','tight','region'] else windows(kind),kind)
        p=select(q,kind)
        qlist.append(q);plist.append(p)
        print(kind,len(q),len(p),flush=True)
    q=pd.concat(qlist,ignore_index=True)
    p=pd.concat(plist,ignore_index=True)
    write(p,'pairs')
    write(q[['kind']+K+['code','income_group','ratio_group','outcome','partner','candidates','matched']],'pairs_support')
    balance(q,p)
    transitions(q[~q.kind.isin(['tight','region'])],[],'')
    transitions(q[q.matched],[],'_matched')
    z=q[q.kind=='main']
    for by,suffix in [(['income_group'],'_income'),(['ratio_group'],'_starting'),(['income_group','ratio_group'],'_cross')]:
        transitions(z,by,suffix)
    write(z[['stage','year','code','income','income_group','ratio_group','prior','outcome','ratio','previous','change','end_ratio','previous_start','droll','pupils','population','up_without_more','down_without_fewer','opposite','regained_rebound']],'transition_cases')

if __name__=='__main__':run()
