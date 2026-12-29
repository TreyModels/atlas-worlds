"""Descriptive checks requested after the first results. No new inferential tests."""
from pathlib import Path
import pandas as pd
import numpy as np
from spells import HERE,write
from outcomes import extract
MAIN=['household','student','government']
def run():
    cases=pd.read_csv(HERE/'main_cases.csv')
    ids=pd.read_csv(HERE/'events.csv')[['id','absolute_ratio','later_n','baseline','p0','p1','p2','p3','p4','p5','p6']]
    z=cases.merge(ids,on='id',validate='many_to_one')
    z=z[z.outcome.isin(MAIN)].copy()
    z['pay_path']=np.select([z.still_low,z.known_recovered,z.known_above_cut],
        ['low_all','observed_recovery','above_cutoff'],'incomplete')
    z['net']=z.follow_vs_pre-100
    measures=extract()
    z['four_spending_years']=[all((r.code,r.stage,j) in measures[r.outcome,'level'] for j in range(r.t+3,r.t+7))
                            for r in z.itertuples()]
    write(z,'pay_paths')
    rows=[]
    for (stage,outcome),g in z.groupby(['stage','outcome']):
        for kind in ['all','low_all','observed_recovery','above_cutoff','incomplete','abs10','parity','low_all_four_spending']:
            y=g if kind=='all' else g[g[kind]] if kind in ['abs10','parity'] else g[g.still_low&g.four_spending_years] if kind=='low_all_four_spending' else g[g.pay_path==kind]
            row=dict(stage=stage,outcome=outcome,path=kind,eligible=len(y))
            for w in ['during','after','net','acceleration']:
                v=y[w].dropna()
                row.update({w+'_n':len(v),w+'_positive':int(sum(v>1e-7)),w+'_median':v.median() if len(v) else np.nan})
            a=y[y.after.notna()&y.net.notna()]
            row.update(common_n=len(a),common_after_up=sum(a.after>1e-7),common_net_up=sum(a.net>1e-7),
                       common_net_gt95=sum(a.net>-5+1e-7))
            rows.append(row)
    write(rows,'pay_path_summary')
    common=z.pivot(index=['code','stage','t','pay_path','id'],columns='outcome',values=['after','net','during'])
    common.columns=['_'.join(row) for row in common.columns]
    common=common.reset_index()
    write(common,'same_dates')

if __name__=='__main__':run()
