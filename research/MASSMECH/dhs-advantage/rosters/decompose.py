"""Public aggregate replay. Inputs are the released windows and group covariance matrices."""
import argparse
import hashlib
from itertools import product, permutations
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from scipy.linalg import block_diag

HOME=Path(__file__).resolve().parent
NAMES=['earlier_gap','conditional_gap','next_gap','earlier','conditional','earlier_gap_term',
       'conditional_mean_term','conditional_gap_term','earlier_mean_term']
ORDER=['p_top','q_top','p_bottom','q_bottom']


def statistics(x):
    pt,qt,pb,qb=x.reshape(2,4).T
    a,b,c,d=pt-pb,(qt+qb)/2,qt-qb,(pt+pb)/2
    dy=np.diff(pt*qt-pb*qb)[0]
    delta=lambda v:v[1]-v[0]
    i,j,k,l=delta(a)*b.mean(),delta(b)*a.mean(),delta(c)*d.mean(),delta(d)*c.mean()
    return 100*np.array([delta(a),delta(c),dy,i+l,j+k,i,j,k,l])


def verify_orders(x,est):
    pt,qt,pb,qb=x.reshape(2,4).T
    def comps(i):
        return 100*np.array([(pt[1]-pt[0])*qt[i]-(pb[1]-pb[0])*qb[i],
                             (qt[1]-qt[0])*pt[i]-(qb[1]-qb[0])*pb[i]])
    f,g=comps(0),comps(1)
    orders=dict(earlier_first=f[0],earlier_last=g[0],conditional_first=f[1],conditional_last=g[1])
    a=np.array([pt-pb,(qt+qb)/2,qt-qb,(pt+pb)/2])
    values={}
    for mask in product([0,1],repeat=4):
        u,v,w,z=a[np.arange(4),mask]
        values[mask]=100*(u*v+w*z)
    marginal=np.zeros(4)
    for order in permutations(range(4)):
        key=[0]*4
        for player in order:
            v=values[tuple(key)]
            key[player]=1
            marginal[player]+=(values[tuple(key)]-v)/24
    tests=[f[0]+g[1]-est[2],g[0]+f[1]-est[2],est[3]+est[4]-est[2],sum(est[5:])-est[2],
           *((f+g)/2-est[3:5]),*(marginal-est[5:])]
    assert max(map(abs,tests))<1e-10
    return orders,max(map(abs,tests))


def get_wave(row):
    z=row[ORDER].astype(float).to_numpy()
    cov=np.array([[row['cov_'+str(min(i,j))+str(max(i,j))] for j in range(4)] for i in range(4)],float)
    assert np.linalg.eigvalsh(cov).min()>-1e-14
    assert ((z>0)&(z<1)).all()
    return z,cov


def match_old(ref,oldrow,row,est):
    checks=[]
    for w in row:
        z,c=get_wave(w)
        pt,qt,pb,qb=z
        low,high=w['pair'].split('_')
        for name,a,b,gradient in [(low,pt,pb,[1,0,-1,0]),(high+'_given_'+low,qt,qb,[0,1,0,-1]),
                                  (high,pt*qt,pb*qb,[qt,pt,-qb,-pb])]:
            prev=ref.loc[(w.iso3,w.survey,w.age,name)]
            checks.extend([100*a-prev.top,100*b-prev.bottom,100*np.sqrt(gradient@c@gradient)-prev.se])
    if oldrow is not None:
        checks.extend([oldrow.gap_total-est[2],oldrow.gap_lower_component-est[3],
                       oldrow.gap_conditional_component-est[4]])
    err=max(map(abs,checks))
    assert err<2e-6
    return err


def stats(window,matrices,ref,prior):
    w=[matrices.loc[(window['iso3'],date,window['age'],window['pair'])]
       for date in (window['start'],window['end'])]
    df=int(min(row['df'] for row in w))
    vectors,covs=zip(*(get_wave(row) for row in w))
    x=np.concatenate(vectors)
    cov=block_diag(*covs)
    v=statistics(x)
    grad=np.array([statistics(x+1e-20j*u).imag/1e-20 for u in np.eye(8)]).T
    fd=np.array([(statistics(x+1e-5*u)-statistics(x-1e-5*u))/2e-5 for u in np.eye(8)]).T
    maxdiff=np.max(abs(fd-grad))
    assert maxdiff<1e-7
    joint=grad@cov@grad.T
    se=np.sqrt(np.diag(joint))
    assert (se>0).all()
    assert abs(joint[3:5,3:5].sum()-joint[2,2])<1e-8
    assert abs(joint[5:,5:].sum()-joint[2,2])<1e-8
    orders,err=verify_orders(x,v)
    checks=dict(window,accounting_error_pp=err,gradient_error=maxdiff,
                joint_variance_error_pp2=abs(joint[5:,5:].sum()-joint[2,2]))
    if ref is not None:
        key=tuple(window[k] for k in ('iso3','pair','age','start','end'))
        old=prior.loc[key] if window['spec']=='main' else None
        checks['earlier_release_max_error_pp']=match_old(ref,old,w,v)
    rows=[]
    for term,val,s in zip(NAMES,v,se):
        m=t.ppf(.975,df)*s
        rows.append(dict(window,term=term,estimate=val,se=s,lo=val-m,hi=val+m,
                         p=2*t.sf(abs(val/s),df),df=df))
    return rows,dict(window,**orders),checks


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,default=HOME,help='Folder containing windows.csv and covariance.csv')
    p.add_argument('--out',type=Path,default=HOME)
    p.add_argument('--prior',type=Path,help='Optional earlier public dhs-wealth-transitions directory')
    args=p.parse_args()
    assert hashlib.sha256((HOME/'protocol.md').read_bytes()).hexdigest()==(HOME/'protocol.sha256').read_text().split()[0]
    windows=pd.read_csv(args.base/'windows.csv',dtype=str)
    keys=['iso3','survey','age','pair']
    matrices=pd.read_csv(args.base/'covariance.csv',dtype={'survey':str},float_precision='round_trip').set_index(keys,drop=False)
    assert matrices.index.is_unique and len(matrices)==28 and len(windows)==16
    ref=prior=None
    if args.prior:
        ref=pd.read_csv(args.prior/'surveys.csv',dtype={'survey':str}).set_index(keys[:3]+['metric'])
        prior=pd.read_csv(args.prior/'components.csv',dtype={'start':str,'end':str}).set_index(['iso3','pair','age','start','end'])
    estimates=[]; orders=[];checks=[]
    for window in windows.to_dict('records'):
        r,o,c=stats(window,matrices,ref,prior)
        estimates.extend(r)
        orders.append(o)
        checks.append(c)
    table=pd.DataFrame(estimates)
    n=len(table)
    i=np.argsort(table.p.to_numpy())
    adjusted=np.empty(n)
    adjusted[i]=np.minimum(1.,np.maximum.accumulate(table.p.to_numpy()[i]*np.arange(n,0,-1)))
    table['holm']=adjusted
    margin=t.ppf(1-.025/n,table.df.to_numpy())*table.se.to_numpy()
    table['sim_lo']=table.estimate-margin
    table['sim_hi']=table.estimate+margin
    args.out.mkdir(parents=True,exist_ok=True)
    def output(name,data):
        data.to_csv(args.out/(name+'.csv'),index=False,float_format='%.12g')
    is_change=table.term.isin(NAMES[:3])
    output('changes',table.loc[is_change])
    output('components',table.loc[~is_change])
    output('orders',pd.DataFrame(orders))
    output('checks',pd.DataFrame(checks))
    print(len(windows),'contrasts,',n,'terms. Joint accounting and gradient checks passed.')


if __name__=='__main__':main()
