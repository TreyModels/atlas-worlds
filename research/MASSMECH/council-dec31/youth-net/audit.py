"""Explicit fixed-effects checks on the net-response sample."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import linalg,stats
root=Path(__file__).resolve().parent
src=root.parent/'youth-global'
edu=pd.read_csv(root.parent/'joint'/'panel.csv.gz')
lab=pd.read_csv(src/'panel.csv.gz').set_index(['code','year'])
assert lab.index.is_unique and 'USA' not in lab.index.get_level_values(0)
cols=['youth_u','adult_u','reported_u','gdp_log','region','income_group','youth_emp','youth_lfp','youth_unemp_pop']
def assemble(edition):
    school=edu.query('edition==@edition and stage=="upper"').set_index(['code','year'])
    school=school[['net','gross','roll','age','outside','entry','duration','valid','clean']]
    assert school.index.is_unique
    q=school.join(lab[cols],how='inner')
    q['net']=q.net.where(q.valid)
    q['gross']=q.gross.where(q.gross.between(1,175))
    q['age_pop']=100*np.log(q.age.where(q.age>0))
    q['level_count']=100*np.log(q.roll.where(q.roll>0))
    q['any_count']=100*np.log((q.age*q.net/100).where(q.net>0))
    q['participant_count']=q.age*q.net/100
    q['net_outside']=100*(1-q.outside/q.age)
    d=q.reset_index()
    for off in [-3,-2,-1,1,2,3,4,5,6,7,8,9]:
        t=q.drop(columns=['region','income_group']).reset_index()
        t.year-=off
        d=d.merge(t.set_index(['code','year']).add_suffix(str(off)),left_on=['code','year'],right_index=True,how='left',validate='1:1')
    d['net_change']=d.net3-d.net
    d['gross_change']=d.gross3-d.gross
    d['age_diff']=d.age_pop3-d.age_pop
    d['growth']=d.gdp_log3-d.gdp_log
    d['prior']=d.youth_u-d['youth_u-3']
    d['current']=d.youth_u3-d.youth_u
    d['later']=d.youth_u6-d.youth_u3
    d['gap']=d.youth_u7-d.youth_u4
    d['net_gain']=d.net_change/5
    d['after']=d.later/5
    d['gross_gain']=d.gross_change/5
    d['level_gain']=(d.level_count3-d.level_count)/5
    d['age_gain']=(d.any_count3-d.any_count)/5
    d['held_age_gain']=(d.participant_count3-d.participant_count)/d.age*20
    d['net_derived']=(d.net_outside3-d.net_outside)/5
    d['same']=d.entry.eq(d.entry3)&d.duration.eq(d.duration3)
    d['all_years']=d.same & d.entry.eq(d.entry1)&d.entry.eq(d.entry2)&d.duration.eq(d.duration1)&d.duration.eq(d.duration2)
    d['clean_pair']=d.clean.eq(True)&d.clean3.eq(True)
    d['continuous']=d.all_years&d.clean_pair&d.valid1.eq(True)&d.valid2.eq(True)
    d['end_gross']=d.gross3-d.gross
    d['after_adult']=d.adult_u6-d.adult_u3
    d['excess']=d.later-d.after_adult
    d['after_lfp']=d.youth_lfp6-d.youth_lfp3
    d['after_emp']=d.youth_emp6-d.youth_emp3
    d['after_unemp_pop']=d.youth_unemp_pop6-d.youth_unemp_pop3
    d['net_rise']=d.net_gain.clip(lower=0)
    d['net_up']=d.net_gain.gt(0).astype(float)
    d['net_interaction']=d.net_gain*d.net_up
    d['year_region']=d.region+'_'+d.year.astype(str)
    d['underlying_age']=d.age_pop3-d.age_pop
    d['delta_pop']=d.age3-d.age
    d['age_exposure']=d.age3*d.net3/100-d.age*d.net/100
    d['net_count_gain']=d.age_exposure/d.age*20
    return d
def filter_data(data,variables):
    x=data.dropna(subset=variables).copy()
    return x[x.groupby('code').year.transform('size')>=2]
control=['net','youth_u3','gdp_log','growth','age_diff']
start_control=['net','youth_u','gdp_log','growth','age_diff']
def base(d):
    return filter_data(d,['net_change','after','region',*control])
results=[]
def fit(tag,data,response='later',predictor='net_gain',controls=control,mode='year'):
    x=filter_data(data,[response,predictor,*controls,mode])
    k=x.code.nunique()
    n=len(x)
    if k<12 or n<45:return None
    w=1/x.groupby('code').year.transform('size').to_numpy()
    assert np.isclose(w.sum(),k)
    a=np.column_stack([x[[predictor,*controls]].to_numpy(),
                         pd.get_dummies(x.code,dtype=float).to_numpy(),pd.get_dummies(x[mode],drop_first=True,dtype=float).to_numpy()])
    X=a*np.sqrt(w[:,None])
    y=x[response].to_numpy()*np.sqrt(w)
    co,_,rank,_=linalg.lstsq(X,y,lapack_driver='gelsy')
    if rank!=X.shape[1]:
        # Keep all regressors and all but redundant year categories.
        _,R,pivot=linalg.qr(X,mode='economic',pivoting=True)
        cols=sorted(pivot[:rank])
        if 0 not in cols or rank>=len(y):return None
        X=X[:,cols]
        co=linalg.lstsq(X,y,lapack_driver='gelsy')[0]
    err=y-X@co
    e=np.eye(rank)[:,0]
    score=X@linalg.solve(X.T@X,e,assume_a='pos')
    cluster=pd.Series(score*err).groupby(x.code.to_numpy()).sum()
    se=np.sqrt(np.sum(cluster**2)*k/(k-1)*(n-1)/(n-rank))
    crit=stats.t.ppf(.975,k-1)
    row=dict(test=tag,n=n,countries=k,estimate=co[0],se=se,low=co[0]-crit*se,high=co[0]+crit*se,p=2*stats.t.sf(abs(co[0]/se),k-1))
    results.append(row)
    print(tag,k,n,np.round([co[0],se,row['low'],row['high']],3),flush=True)
    return row
def save(name):
    pd.DataFrame(results).to_csv(root/name,index=False,float_format='%.9g')
panel=assemble('nov')
primary=base(panel)
if __name__=='__main__':
    r=fit('original_net_on_later_u',primary,'net_change','after')
    target=pd.read_csv(src/'net_response.csv').query("vintage=='nov' and h==3 and field=='net' and signal=='youth_u' and timing=='later' and scope=='all'").iloc[0]
    assert r['n']==target.windows and r['countries']==target.countries
    for col in ['estimate','se','low','high','p']:
        assert np.isclose(r[col],target[col],rtol=1e-7)
    for tag,co in [('anchor',control),('initial',start_control),('previous',['net','youth_u-3','gdp_log','growth','age_diff']),('both',[*start_control,'current'])]:
        fit('net_to_u_'+tag,primary,controls=co)
        fit('net_from_u_'+tag,primary,'net_change','after',co)
    print('windows by sign',primary.groupby([primary.net_gain.gt(0),primary.age_gain.gt(0),primary.gross_gain.gt(0)]).size().to_dict())
    save('replication.csv')
