"""Country-held-out predictions and timing checks for paired surveys."""
import pandas as pd
import numpy as np
from scipy.stats import t
from estimate import df,root,fit

def predict(d,inputs):
    predictions=[]
    for code,g in d.groupby('code'):
        train=d[d.code.ne(code)]
        w=np.sqrt(1/train.groupby('code').code.transform('size').to_numpy())
        X=np.column_stack([np.ones(len(train)),train[inputs]])
        b=np.linalg.lstsq(X*w[:,None],train.gain*w,rcond=None)[0]
        predicted=np.column_stack([np.ones(len(g)),g[inputs]])@b
        predictions.extend(zip(g.index,predicted))
    return pd.Series(dict(predictions))

def evaluation(d,label):
    factors=['Total0','gap','youth_u0','gdp_log0','gdp_delta','year','mics']
    for group,controls in [('compact',factors),('simple',['gap','year','mics']),('baseline',factors[1:])]:
        a=d.copy()
        a['pred0']=predict(a,controls)
        a['pred1']=predict(a,controls+['x'])
        for k in [0,1]:
            a['error'+str(k)]=abs(a.gain-a['pred'+str(k)])
            a['squared'+str(k)]=a['error'+str(k)]**2
        a['change']=a.error1-a.error0
        z=a.groupby('code')[['error0','error1','squared0','squared1','change']].mean()
        n=len(z)
        se=z.change.std()/np.sqrt(n)
        delta=z.change.mean()
        bound=t.ppf(.975,n-1)*se
        rows.append(dict(stage=d.stage.iloc[0],sample=label,model=group,systems=n,pairs=len(a),
                         mae0=z.error0.mean(),mae1=z.error1.mean(),delta=delta,lo=delta-bound,hi=delta+bound,
                         rmse0=np.sqrt(z.squared0.mean()),rmse1=np.sqrt(z.squared1.mean()),wins=int((z.change<0).sum())))
        if label=='all' and group=='compact':
            details.append(a[['stage','code','year','year1','program','x','gain','pred0','pred1','change']])
rows=[]
details=[]
timing=[]
for stage,g in df.groupby('stage'):
    g=g.dropna(subset=['gdp_log0','gdp_log1','youth_u0','youth_u1']).copy()
    g['gain']=g.Total1-g.Total0
    g['x']=(g.youth_u1-g.youth_u0)/5
    g['gdp_delta']=g.gdp_log1-g.gdp_log0
    g['mics']=g.program.eq('MICS').astype(int)
    for label,a in [('all',g),('DHS',g[g.program.eq('DHS')]),('MICS',g[g.program.eq('MICS')]),('separate',g[g.separate]),('pre-2020',g[g.pre])]:
        evaluation(a,label)
    signals=['youth_uprior','youth_u','youth_ulater','youth_usame']
    common=g.dropna(subset=[s+k for s in signals for k in ('0','1')])
    for signal in signals:
        for model in ['full','compact']:
            timing.append(fit(common,signal=signal,model=model,scope='same rows',skip=True))
out=pd.DataFrame(rows)
out.to_csv(root/'forecast.csv',index=False,float_format='%.8g')
pd.concat(details).to_csv(root/'forecasts.csv',index=False,float_format='%.8g')
times=pd.DataFrame(timing)
times.to_csv(root/'timing.csv',index=False,float_format='%.8g')
print(out.query("stage=='upper'").round(2).to_string(index=False))
print(times.query("stage=='upper'").round(2).to_string(index=False))
