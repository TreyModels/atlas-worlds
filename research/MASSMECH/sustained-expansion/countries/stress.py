"""Exploratory after results. Preserve held-out countries, years and raw target changes."""
import sys
sys.dont_write_bytecode=True
from forecast import HERE, COUNTRY, MODELS, save, read_panel, peers, predict, pd, np
from score import by_country

def peer_medians(q,fold):
    # Each row receives past-only donor observations other than its own country.
    tab = q[['year','code','region','fold','E','dE']]
    usable = tab[tab.fold.ne(fold)&tab.dE.notna()]
    lookup = {k:(g.code.to_numpy(),g[['E','dE']].to_numpy()) for k,g in usable.groupby(['year','region'])}
    world = {k:(g.code.to_numpy(),g[['E','dE']].to_numpy()) for k,g in usable.groupby('year')}
    ans = q.copy()
    for r in tab.loc[q.levels].itertuples():
        codes,v = lookup.get((r.year,r.region),(np.array([],dtype=str),np.empty((0,2))))
        if (codes!=r.code).sum()<3:
            codes,v = world[r.year]
        ans.loc[r.Index,['peerE','peerChange']] = np.median(v[codes!=r.code],axis=0)
    return ans

def main():
    x = read_panel()
    audit = x[x.levels].copy()
    raw = pd.read_csv(HERE/'input.csv.gz')
    endpoints = raw[['code','stage','year','age','roll','age_flag','roll_flag']].copy()
    endpoints.year -= 3
    audit = audit.merge(endpoints,on=['code','year','stage'],how='left',suffixes=('','_next'),validate='one_to_one')
    np.testing.assert_allclose(audit.target_E,100*audit.roll_next/audit.age_next-audit.E,atol=1e-9)
    audit['roll_contribution'] = 100*(audit.roll_next-audit['roll'])/audit.age
    audit['denominator_contribution'] = 100*audit.roll_next*(1/audit.age_next-1/audit.age)
    audit['large_change'] = audit.target_E.abs().gt(20)
    save(audit[['code','stage','year','age','age_next','roll','roll_next','E','target_E','roll_contribution',
                'denominator_contribution','large_change','age_flag','age_flag_next','roll_flag','roll_flag_next']],'stress_endpoints')
    scored = pd.read_csv(HERE/'folds.csv')
    scored = scored[scored['case'].eq('levels')&scored.split.eq(COUNTRY)&scored.status.eq('scored')]
    orig = pd.read_csv(HERE/'predictions.csv')
    orig = orig[orig['case'].eq('levels')&orig.split.eq(COUNTRY)]
    results = []
    for stage,panel in x.groupby('stage'):
        for fold in range(5):
            means = peers(panel,fold)
            medians = peer_medians(means,fold)
            restricted = means.copy()
            # Constant columns standardise to zero, so these terms drop out.
            restricted[['P','peerE','peerChange']] = 0.
            for name,table,cap in [('cap20',means,True),('median_peers',medians,False),
                                   ('cap20_median_peers',medians,True),('no_P_or_D',restricted,False)]:
                tab = table[table.levels]
                for t in scored.loc[scored.stage.eq(stage)&scored.fold.eq(fold),'origin']:
                    train = tab[(tab.fold!=fold)&(tab.year+3<=t)].copy()
                    test = tab[(tab.fold==fold)&tab.year.eq(t)]
                    if cap:
                        train['target_E'] = train.target_E.clip(-20,20)
                    meta = dict(stage=stage,case='levels',split=COUNTRY,fold=fold,origin=t,stress=name)
                    results.append(predict(pd.concat([train,test],ignore_index=True),len(train),meta))
    combined = pd.concat(results,ignore_index=True)
    stats = []
    keys = ['stage','code','origin']
    for (stage,name),d in combined.groupby(['stage','stress']):
        check = orig[orig.stage.eq(stage)].set_index(keys).sort_index()
        q = d.set_index(keys).sort_index()
        assert q.index.equals(check.index)
        np.testing.assert_allclose(q.actual,check.actual,atol=1e-9)
        if name in ('no_P_or_D','median_peers'):
            np.testing.assert_allclose(q.B,check.B,atol=1e-9)
        m = by_country(d,MODELS)[0].mean()
        # P and D are absent in this check, so do not report those standalone models.
        if name=='no_P_or_D':
            m.loc[['P','D']]=np.nan
        stats.append(dict(stage=stage,stress=name,rows=len(d),systems=d.code.nunique(),**m.to_dict(),
                          gain_vs_B=m.B-m.M,gain_vs_A=m.A-m.M))
    save(combined[['stage','stress','code','origin','fold','actual','zero','trend','B','A','M']],'stress_predictions')
    save(pd.DataFrame(stats),'stress_scores')
    print(pd.DataFrame(stats)[['stage','stress','B','A','M','gain_vs_B','gain_vs_A']].round(3).to_string(index=False))
    print(audit.groupby('stage').large_change.agg(['sum','size']))
    print(audit[audit.stage.eq('upper_secondary')&audit.large_change][['code','year','E','target_E','roll_contribution','denominator_contribution']].round(2).to_string(index=False))

if __name__=='__main__':
    main()
