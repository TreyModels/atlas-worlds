"""Locate the observations responsible for the difference between adjoining and separated windows."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t

OUT=Path(__file__).resolve().parent
P=pd.read_csv(OUT/'sector_panel.csv.gz').query("level=='lower'").set_index(['code','year'])
rows=[];inputs=[]


def fit(g, signal, sample, controls, exposure, outcomes):
    g=g.dropna(subset=controls+[exposure]+list(outcomes.values())).copy()
    g=g[g.groupby('code').code.transform('size')>=2]
    flags=pd.get_dummies(g[['code','year']].astype(str),drop_first=True,dtype=float)
    Z=np.column_stack([np.ones(len(g)),g[controls],flags])
    vars=[exposure,*dict.fromkeys(outcomes.values())]
    raw=g[vars].to_numpy()
    b,_,rank,_=np.linalg.lstsq(Z,raw,rcond=None)
    u=pd.DataFrame(raw-Z@b,columns=vars)
    x=u[exposure].to_numpy()
    codes=g.code.to_numpy();n=len(g);k=g.code.nunique()
    correction=np.sqrt(k/(k-1)*(n-1)/(n-rank-1))
    def se(v): return correction*np.linalg.norm(pd.Series(v).groupby(codes).sum())
    rf={}
    for label,key in outcomes.items():
        y=u[key].to_numpy()
        beta=x@y/(x@x)
        std=se(x*(y-beta*x)/(x@x))
        a=x/np.linalg.norm(x);b=y/np.linalg.norm(y)
        corr=a@b
        score=a*b-corr*(a*a+b*b)/2
        rf[label]=(corr,score)
        mult=t.ppf(.975,k-1)
        rows.append(dict(signal=signal,sample=sample,exposure=exposure,test=label,countries=k,windows=n,
                         slope=beta,lo=beta-mult*std,hi=beta+mult*std,r=corr))
    if 'adjacent' in rf and 'separated' in rf:
        c0,u0=rf['adjacent'];c1,u1=rf['separated']
        half=t.ppf(.975,k-1)*se(u0-u1)
        rows.append(dict(signal=signal,sample=sample,exposure=exposure,test='difference_in_correlations',
            countries=k,windows=n,r=c0-c1,r_low=c0-c1-half,r_high=c0-c1+half))


for signal,h,cols in [('intake',5,['public','private','feeder','age']),
                      ('pressure',3,['public','private','teachers','age'])]:
    common=[]
    for offset in sorted(set([-h,-1,0,1,2,h,h+1])):
        a=P[cols+['roll','priv_share','pub_share']].reset_index()
        a['year']-=offset
        common.append(a.set_index(['code','year']).add_suffix('_'+str(offset)))
    g=pd.concat(common,axis=1).reset_index()
    def L(k,i):
        s=g[k+'_'+str(i)]
        return np.log(s.where(s>0))
    def driver(i):
        return L('feeder',i) if signal=='intake' else L('public',i)-L('teachers',i)
    resp='public' if signal=='intake' else 'private'
    for i in [-h,-1,0,1,2,h,h+1]:
        g['Y'+str(i)]=L(resp,i)
    g['x']=driver(0)-driver(-h)
    g['early_x']=driver(-1)-driver(-h)
    g['x_last_year']=driver(0)-driver(-1)
    controls=[]
    for col in cols:
        if col!='age':
            k=col+'_initial';g[k]=L(col,-h);controls.append(k)
    g['agegain']=L('age',0)-L('age',-h);controls.append('agegain')
    g['adj']=g['Y'+str(h)]-g.Y0
    g['gap']=g['Y'+str(h+1)]-g.Y1
    g['first']=g.Y1-g.Y0
    g['inside']=g['Y'+str(h)]-g.Y1
    g['last']=g['Y'+str(h+1)]-g['Y'+str(h)]
    g['difference']=g.adj-g.gap
    assert np.allclose((g.difference-g['first']+g['last']).dropna(),0)
    main={'adjacent':'adj','separated':'gap','first_response_year':'first','interior':'inside',
          'replacement_last_year':'last','paired_slope_difference':'difference'}
    # Mirror original common-sample support, including cells used in both windows.
    for i in [-h,0,1,h,h+1]:
        for col in cols:
            if signal=='intake' or i in [-h,0,h] or col=='private':
                g=g[g[col+'_'+str(i)].gt(0)]
            else:
                g=g[g[col+'_'+str(i)].notna()]
    fit(g,signal,'common',controls,'x',main)
    g['before']=g.Y0-g['Y-1']
    g['second']=g.Y2-g.Y1
    g['two_year_net']=g.Y1-g['Y-1']
    g['endpoint_spike']=g.Y0-(g['Y-1']+g.Y1)/2
    extra={**main,'year_ending_at_anchor':'before','second_response_year':'second',
           'two_year_net_straddling_anchor':'two_year_net','midpoint_deviation':'endpoint_spike'}
    extra_cols=list(extra.values())+['early_x','x_last_year','x',*controls]
    z=g.dropna(subset=extra_cols).copy()
    for exposure in ['x','early_x','x_last_year']:
        fit(z,signal,'annual_neighbors',controls,exposure,extra)
    z['agegain_early']=L('age',-1)-L('age',-h)
    separated_controls=[c for c in controls if c!='agegain']+['agegain_early']
    paired=z.dropna(subset=['agegain_early'])
    for exposure,adjust in [('x',controls),('early_x',separated_controls)]:
        fit(paired,signal,'fully_separated_predictors',adjust,exposure,extra)
    # Decompose the first-year sector outcome into total roll and sector share.
    share=resp[:4]+'_share' if resp=='private' else 'pub_share'
    z['first_total']=L('roll',1)-L('roll',0)
    z['first_share']=L(share,1)-L(share,0)
    fit(z,signal,'sector_decomposition',controls,'x',{'first_response_year':'first','all_lower_secondary':'first_total','sector_share':'first_share'})
    valid=g.dropna(subset=['x',*controls,*main.values()]).copy()
    valid['signal']=signal
    inputs.append(valid[['signal','code','year','x','early_x','x_last_year',*controls,*extra.values()]].copy())
pd.DataFrame(rows).to_csv(OUT/'endpoint_results.csv',index=False,float_format='%.10g')
pd.concat(inputs).to_csv(OUT/'endpoint_windows.csv.gz',index=False,float_format='%.11g',compression={'method':'gzip','mtime':0})
