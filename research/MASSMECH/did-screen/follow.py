from run268 import *
from screen import adjust
from scipy.special import expit
from scipy.linalg import solve
folder=Path('screen')
source=pd.read_csv('screen/trends.csv')
# The three windows are prior, exposure, and follow-up. A fourth is used for the placebo.
jobs=[]
def add(category,x,treat,ys,comment=''):
    for y in ys:
        if y in u and x!=y:jobs.append((category,x,treat,y,comment))
for j,st in enumerate(stages):
    k=st+'_gross'
    past_rise=col(k,before)>3
    for width in [1,2,3,4,5]:
        t0=flag(past_rise&(abs(col(k))<=width),past_rise&(col(k)>width))
        add('pause',st+' pause ±'+str(width),t0,[st+'_completion',st+'_pupils',st+'_teachers',st+'_age',st+'_gross',st+'_teachers_per_child',st+'_private'])
    t0=flag(past_rise&(abs(col(k))<=3),past_rise&(col(k)>3))
    add('pause',st+' pause ±3',t0,fields('completion')+['fertility','urban','wage_emp',st+'_survey',st+'_budget' if j in [0,3] else 'secondary_budget'])
    if j<3:
        nxt=stages[j+1]
        for x in [st+'_completion',st+'_gross',st+'_teachers',st+'_teachers_per_child']:
            add('forward',x,arm(col(x),3 if x.endswith(('gross','completion')) else 0),[nxt+'_pupils',nxt+'_gross',nxt+'_completion',nxt+'_teachers',nxt+'_private',nxt+'_age'])
        for x in [nxt+'_gross',nxt+'_teachers',nxt+'_completion',nxt+'_teachers_per_child']:
            if x not in u:continue
            add('backward',x,arm(col(x),3 if x.endswith(('gross','completion')) else 0),[st+'_completion',st+'_survey',st+'_gross',st+'_pupils',st+'_private',st+'_teachers'])
    for x,sign in [('fertility',-1),('urban',1),('wage_emp',1),('farm',-1),('gdp_pc',1),('productivity',1),('electricity',1),('dpt',1),('tax_share',1),('household_gdp',1),('consumption_pc',1),('aid',1),('aid_net',1),('education_share',1),('public_budget',1),('foreign_share',1)]:
        add('development',x,arm(col(x),sign=sign),[st+'_pupils',st+'_gross',st+'_completion',st+'_teachers',st+'_teachers_per_child',st+'_private'])
    for x in [st+'_teachers',st+'_teachers_per_child',st+'_gross',st+'_completion',st+'_age',st+'_private']:
        if x not in u:continue
        add('stage',x,arm(col(x),3 if x.endswith(('completion','gross')) else 0),[st+'_pupils',st+'_gross',st+'_completion',st+'_teachers',st+'_teachers_per_child',st+'_private',st+'_survey','fertility','urban','wage_emp','gdp_pc','farm'])
    budget=st+'_budget' if j in [0,3] else 'secondary_budget'
    for x in [budget,budget+'_pc']:
        add('finance',x,arm(col(x),100*np.log(1.05)),[st+'_pupils',st+'_gross',st+'_completion',st+'_teachers',st+'_teachers_per_child',st+'_private',st+'_survey'])
    for x in [st+'_premium' if j in [0,3] else 'secondary_premium',st+'_paid',st+'_prime_paid',st+'_real_pay']:
        if x in u:add('pay',x,arm(col(x),sign=-1),[st+'_pupils',st+'_gross',st+'_completion',st+'_teachers',st+'_private','household_gdp'])
    if j<3:
        for x in [st+'_gross',st+'_completion',stages[j+1]+'_gross',st+'_adult_share']:
            add('jobs',x,arm(col(x)),[st+'_'+m for m in ['real_pay','hourly','expected_pay','paid','prime_paid','prime_informal','prime_emp','skilled','low_skill','prime_self_other']])
for x in ['primary_teachers','primary_teachers_per_child','primary_budget','primary_gross','primary_completion','primary_repeat','primary_non_survival','primary_grade1_loss']:
    add('retention',x,arm(col(x)),['primary_repeat','primary_non_survival','primary_grade1_loss','primary_nonrepeat','primary_grade1_size','primary_pupils','primary_completion','lower_completion','lower_pupils'])
seen=set()
jobs=[job for job in jobs if not ((job[0],job[1],job[3]) in seen or seen.add((job[0],job[1],job[3])))]
def fit(x,arm,y,lead,lag,post,fold,penalty=4):
    n=len(arm)
    predictions=np.zeros((n,3))
    for k in range(5):
        tr=fold!=k
        te=~tr
        if not te.any():continue
        x0=x[tr]
        mean=np.nanmean(x0,0)
        mean=np.nan_to_num(mean)
        span=np.nanstd(x0,0)
        span=np.where(span>.000001,span,1)
        zz=np.nan_to_num((x-mean)/span).clip(-4,4)
        zz=np.column_stack([np.ones(n),zz])
        a=zz[tr]
        target=arm[tr]
        reg=np.eye(a.shape[1])*penalty
        reg[0,0]=.001
        beta=np.zeros(a.shape[1])
        for _ in range(12):
            prob=expit(a@beta)
            h=a.T@((prob*(1-prob))[:,None]*a)+reg
            step=solve(h,a.T@(target-prob)-reg@beta,assume_a='pos')
            beta+=step
            if np.max(abs(step))<1e-6:break
        predictions[te,0]=expit(zz[te]@beta)
        control=tr&(arm==0)
        c=zz[control]
        coefs=solve(c.T@c+reg,c.T@np.column_stack([post[control]-lag[control],lag[control]-lead[control]]),assume_a='pos')
        predictions[te,1:]=zz[te]@coefs
    return predictions
def outcome(y):
    prior=col(y,before)
    early=shift(prior,-3)
    later=col(y,after)
    return early,prior,later
def calc(category,x,treat,y,mode,penalty=4):
    early,lag,post=outcome(y)
    valid=np.isfinite(treat)&np.isfinite(early)&np.isfinite(lag)&np.isfinite(post)&np.isfinite(lvl(y))&np.isfinite(col(y))
    if mode=='LMIC':valid&=raw('lmic')
    if mode=='single':
        valid&=~pd.Series(valid).groupby(p.country).cummax().groupby(p.country).shift(1,fill_value=False).to_numpy()
    if mode=='early':valid&=raw('year')<=2009
    if mode=='late':valid&=raw('year')>2009
    # Require both arms in the same calendar year.
    zz=pd.DataFrame(dict(t=treat[valid],year=raw('year')[valid]))
    valid[valid]=zz.groupby('year').t.transform('nunique').eq(2).to_numpy()
    codes=raw('country')[valid]
    g=treat[valid]
    nt=len(set(codes[g==1]))
    nc=len(set(codes[g==0]))
    if min(nt,nc)<12:return None
    mat=np.column_stack([lvl(y)-lag-early,early,raw('year'),lvl('gdp_pc'),lvl('fertility'),lvl('urban'),lvl('population')])
    if mode!='simple':
        mat=np.column_stack([mat,lvl('wage_emp'),lvl('electricity'),lvl('dpt'),col('gdp_pc',before),col('fertility',before),col('urban',before),pd.get_dummies(p.region).to_numpy()])
    if mode=='matchprior':mat=np.column_stack([mat,lag,lvl(y)])
    folds=pd.util.hash_pandas_object(pd.Series(codes),index=False).to_numpy()%5
    pred=fit(mat[valid],g,0,early[valid],lag[valid],post[valid],folds,penalty)
    prop=pred[:,0]
    e=np.clip(prop,.05,.95)
    count=pd.Series(codes).groupby(codes).transform('size').to_numpy()
    w=1/count
    pw=w*g
    cw=w*(1-g)*e/(1-e)
    if not cw.sum() or not pw.sum():return None
    ess=cw.sum()**2/np.dot(cw,cw)
    rec=dict(category=category,exposure=x,outcome=y,mode=mode,unit=u[y],treated=nt,controls=nc,periods=len(g),ess=ess,clipped=np.mean(prop!=e),overlap=np.mean((prop>.05)&(prop<.95)))
    for j,kind in enumerate(['effect','lead']):
        diff=(post[valid]-lag[valid]) if j==0 else (lag[valid]-early[valid])
        res=diff-pred[:,j+1]
        est=np.dot(pw-cw,res)/pw.sum()
        score=((pw-cw)*res-pw*est)/pw.sum()
        vec=pd.Series(score).groupby(codes).sum().to_numpy()
        se=np.sqrt(np.dot(vec,vec)*len(vec)/(len(vec)-1))
        tval=student.ppf(.975,min(nt,nc)-1)
        rec[kind]=est
        rec[kind+'_lo']=est-tval*se
        rec[kind+'_hi']=est+tval*se
        rec[kind+'_p']=2*student.sf(abs(est/se),min(nt,nc)-1) if se>1e-10 else np.nan
    return rec
if __name__=='__main__':
    outrows=[]
    for n0,(cat,x,t0,y,_) in enumerate(jobs):
        modes=['full','simple','matchprior','single','early','late','LMIC'] if cat=='pause' and '±3' in x or cat=='stage' and x.endswith('_teachers') and y.endswith('_pupils') else ['full']
        for mode in modes:
            r=calc(cat,x,t0,y,mode)
            if r is not None:outrows.append(r)
        if n0%100==0:print(n0,len(jobs),len(outrows),flush=True)
    f=pd.DataFrame(outrows)
    f['p']=f.effect_p
    adjust(f)
    f.to_csv(folder/'new_tests.csv',index=False)
    print(len(jobs),len(f),sum(f.holm_all<.05),sum(f.by_all<.05),flush=True)
