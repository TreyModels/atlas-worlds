"""Run the protocol in PLAN.md with one math thread."""
from prepare import default_panel
from estimate import pd,np,levels,fit_block,policy,scenarios
from histories import D,build,structural
from pathlib import Path
import argparse
def score(q):
    a=q.copy()
    for f in ['prior','baseline','augmented','baseline10','augmented10']:
        a[f]=(a.actual-a[f]).abs()
    a['zero']=a.actual.abs()
    a['gain']=a.baseline-a.augmented
    a['gain10']=a.baseline10-a.augmented10
    means=a.groupby('code')[['baseline','augmented','gain','zero','prior','gain10','contrast']].mean()
    return dict(origins=len(a),systems=len(means),wins=(means.gain>0).sum(),ties=(means.gain==0).sum(),
                contractions=(q.g<0).sum(),supported=a.contrast.count(),support_systems=means.contrast.count(),
                **means.mean().to_dict()),means
def report(pred,save):
    scores=[];countries=[];diagnostics=[];main=[]
    for (s,y),z in pred.groupby(['scenario','outcome']):
        est,m=score(z)
        scores.append(dict(scenario=s,outcome=y,**est))
        if s!='main':continue
        countries.append(m.reset_index().assign(outcome=y))
        main.append(m.gain.rename(y))
        thirds=pd.qcut(z.income,3,labels=['lower','middle','higher'])
        selections={'before_2020':z.year<=2016,'every_third':(z.year-2002)%3==0,
            'clean':z.clean,'early':z.year<=2016,'late':z.year>2016,'measured_test':z.staff_complete,
            'contraction':z.g<0,'other':z.g>=0}
        selections.update({'without '+str(r):z.region!=r for r in sorted(z.region.unique())})
        selections.update({'income '+t:thirds==t for t in ['lower','middle','higher']})
        for label,sel in selections.items():
            row,_=score(z[sel])
            diagnostics.append(dict(outcome=y,subset=label,**row))
    save('sensitivity',pd.DataFrame(diagnostics));save('countries',pd.concat(countries))
    scores=pd.DataFrame(scores)
    save('scores',scores)
    r=scores[scores.scenario=='main'].copy().set_index('outcome')
    if len(main)==2:
        assert main[0].index.equals(main[1].index)
        g=pd.concat(main,axis=1).loc[:,r.index]
        rng=np.random.default_rng(301230)
        draws=np.concatenate([g.to_numpy()[rng.integers(len(g),size=(1000,len(g)))].mean(axis=1) for _ in range(40)])
        r['low'],r['high']=np.quantile(draws,[.0125,.9875],axis=0)
        r['supported_rule']=(r.systems>=30)&(r.support_systems>=30)&(r.low>0)&(r.contrast<0)
    save('primary',r.reset_index())
    print(r.reset_index().to_string(index=False),flush=True)
def run(panel,dest):
    dest.mkdir(parents=True,exist_ok=True)
    def save(name,tab):
        tab.to_csv(dest/(name+'.csv'),index=False,float_format='%.12g')
    x=build(panel)
    structural(x,save)
    rows=[];ledger=[];mask=[]
    for f in range(5):
        v=policy(x,f)
        for cfg in scenarios():
            rows.extend(fit_block(v,f,*cfg,ledger,mask))
        print('Completed fold',f,flush=True)
    records=pd.DataFrame(ledger)
    save('folds',records)
    preds=pd.concat(rows,ignore_index=True).sort_values(['scenario','outcome','code','year'])
    assert not preds.duplicated(['scenario','outcome','code','year']).any()
    save('forecasts',preds)
    report(preds,save)
    b=pd.concat(mask,ignore_index=True)
    b['error']=(b.actual-b.estimate).abs()
    b['covered']=b.actual.between(b.low,b.high)
    b['width']=b.high-b.low
    save('masked_rows',b)
    a=b.groupby(['stage','field']).agg(n=('code','size'),systems=('code','nunique'),mae=('error','mean'),
                  coverage=('covered','mean'),width=('width','mean')).reset_index()
    save('masked',a)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--panel',type=Path,default=default_panel())
    parser.add_argument('--out',type=Path,default=D/'results')
    args=parser.parse_args()
    run(args.panel,args.out)
