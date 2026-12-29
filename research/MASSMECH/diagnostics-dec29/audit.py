import numpy as np
import pandas as pd
from scipy.stats import t

def support(d):
    return d[d.groupby('code').code.transform('size')>=2]

def fit(d,controls):
    g,n=d.code.nunique(),len(d)
    out=dict(systems=g,n=n)
    if g<30 or n<80: return out,None
    flags=pd.get_dummies(d[['code','year']].astype(str),drop_first=True,dtype=float)
    z=np.column_stack([np.ones(n),d[controls],flags])
    xy=d[['x','y']].to_numpy()
    b,_,rank,_=np.linalg.lstsq(z,xy,rcond=None)
    if n<=rank+1: return out,None
    x,y=(xy-z@b).T
    xx,yy,xy=x@x,y@y,x@y
    if min(xx,yy)<1e-14: return out,None
    x,y=x/np.sqrt(xx),y/np.sqrt(yy)
    r=x@y
    ic=pd.Series(x*y-r*(x*x+y*y)/2,index=d.code).groupby(level=0).sum()
    ic*=np.sqrt(g/(g-1)*(n-1)/(n-rank-1))
    se=np.linalg.norm(ic)
    h=t.ppf(.975,g-1)*se
    out.update(r=r,se=se,lo=r-h,hi=r+h,p=2*t.sf(abs(r/se),g-1),slope=xy/xx,xx=xx,yy=yy,xy=xy)
    return out,ic

def holm(p):
    v=p.fillna(1).sort_values()
    return (v*np.arange(len(v),0,-1)).cummax().clip(upper=1)

ref=pd.read_csv('reference.csv').query('timing=="early_plus_growth"').set_index('series')
full=[]; splits=[]; exposure=[]
data=pd.read_csv('windows.csv.gz')
assert not data.duplicated(['key','code','year']).any()
for key,f in data.groupby('key'):
    f=support(f.sort_values('year'))
    pipe=key=='pipeline'
    cut=30 if 'GER' in key else 70
    for a,b in ['se','es']:
        d=f.assign(x=f[a+'1']-f[a+'0'],y=f[b+'2']-f[b+'1'],prior=f[b+'1']-f[b+'0'])
        controls=['s0','e0','prior']+(['papre','papost','lapre','lapost'] if pipe else [])
        name=key+'_'+a+b
        base,_=fit(d,controls)
        if not pipe or a=='s':
            old=ref.loc['primary_lower' if pipe else name]
            assert old.windows==len(d) and old.systems==base['systems'], name
            assert abs(old.estimate-base['slope' if pipe else 'r'])<1e-6,name
        full.append(dict(series=name,**base))
        if not pipe:
            for kind,v in [('current_start',d.school),('first_start',d.groupby('code').school.transform('first'))]:
                res,_=fit(support(d[v<cut]),controls)
                exposure.append(dict(series=name,rule=kind,full_r=base['r'],change=res.get('r',np.nan)-base['r'],**res))
        for mod in ['school','income','wages','staff']:
            c=cut if mod=='school' else d[mod].median()
            left,right=support(d[d[mod]<c]),support(d[d[mod]>=c])
            rec=dict(series=name,moderator=mod,cut=c,missing=d[mod].isna().sum(),
                     overlap=len(set(left.code)&set(right.code)),full_r=base['r'])
            l,i=fit(left,controls); h,j=fit(right,controls)
            for prefix,o in [('low_',l),('high_',h)]:
                rec.update({prefix+k:v for k,v in o.items()})
            if i is not None and j is not None:
                delta=h['r']-l['r']
                se=np.linalg.norm(j.sub(i,fill_value=0))
                df=min(len(i),len(j))-1
                p=2*t.sf(abs(delta/se),df)
                opp=l['r']*h['r']<0
                den=np.sqrt((l['xx']+h['xx'])*(l['yy']+h['yy']))
                u,v=l['xy']/den,h['xy']/den
                same,_=fit(pd.concat([left,right]),controls)
                rec.update(delta=delta,delta_se=se,p_diff=p,opposite=opp,
                           p_cancel=max(p,l['p'],h['p']) if opp else 1.,
                           low_part=u,high_part=v,net=u+v,offset=1-abs(u+v)/(abs(u)+abs(v)),
                           same_unsplit=same['r'])
            splits.append(rec)
s=pd.DataFrame(splits)
assert len(s)==136
for k in ['diff','cancel']: s['holm_'+k]=holm(s['p_'+k])
s.to_csv('splits.csv',index=False)
pd.DataFrame(exposure).to_csv('exposure.csv',index=False)
p=pd.DataFrame(full)
p[p.series.str.startswith('pipeline')].to_csv('pipeline.csv',index=False)
p=p[~p.series.str.startswith('pipeline')].copy()
assert len(p)==32
df=p.systems-1
p['tost']=t.sf((.10-p.r.abs())/p.se,df)
p['holm_tost']=holm(p.tost)
for m in [1,32]: p['mde'+str(m)]=(t.ppf(1-.025/m,df)+.842)*p.se
p.to_csv('precision.csv',index=False)
