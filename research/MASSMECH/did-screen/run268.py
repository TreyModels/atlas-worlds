"""Checklist contrasts. A row is a descriptive comparison, not an identified treatment effect."""
from matrix import *
import itertools
from scipy.stats import t as student
from pathlib import Path
R=Path('/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH')
D=R/'did-dec31'
C=R/'council-dec30'
O=R.parent/'overnight-research-2026-12-23'
out=Path('review')
out.mkdir(exist_ok=True)
results=[]
audit=[]
details=[]
def test(i,label,frame,unit='pp',sample='all',method='year',kind='growth',note=''):
    z=frame.dropna(subset=['code','year','arm','pre','post']).copy()
    z=z[np.isfinite(z.pre)&np.isfinite(z.post)]
    z=z[z.arm.isin([0,1])]
    if sample!='all':
        group=z.code.map(income)
        z=z[group.isin(['Low income countries','Lower middle income countries','Upper middle income countries']) if sample=='LMIC' else group.eq(sample)]
    if method=='region':
        z=z.dropna(subset=['region'])
    keys=['year']+(['region'] if method=='region' else [])
    if method=='survey':keys=['year','program']
    if method=='period':keys=['year','end']
    if method=='matched':
        z=z.dropna(subset=['base','income','lag'])
        groups=[]
        for yr,f in z.groupby('year'):
            aa=f[f.arm==1]
            bb=f[f.arm==0]
            if aa.empty or bb.empty:continue
            v=['base','income','lag']
            scale=z[v].std().clip(lower=.01)
            x=aa[v].values[:,None,:]-bb[v].values[None,:,:]
            dist=((x/scale.values)**2).sum(axis=2)
            dist[np.abs(x[:,:,1])>1]=np.inf
            idx=np.argsort(dist,axis=1,kind='stable')[:,:3]
            ix,jx=np.nonzero(np.isfinite(np.take_along_axis(dist,idx,axis=1)))
            b0=bb.iloc[idx[ix,jx]].copy()
            a0=aa.iloc[np.unique(ix)].copy()
            b0['key']=aa.code.to_numpy()[ix]+'_'+str(yr)
            a0['key']=a0.code+'_'+str(yr)
            groups.extend([a0,b0])
        z=pd.concat(groups) if groups else z.iloc[:0].assign(key='')
        keys=['key']
    z=z[z.groupby(keys).arm.transform('nunique')==2].copy()
    a0=z[z.arm==1].copy()
    b0=z[z.arm==0].copy()
    nt,nc=a0.code.nunique(),b0.code.nunique()
    rec=dict(ID=f'M{i:03}',contrast=label,unit=unit,sample=sample,method=method,kind=kind,note=note,treated=nt,controls=nc,events=len(a0),comparisons=len(b0))
    if min(nt,nc)<5:
        audit.append(rec)
        return
    a0['weight']=1/nt/a0.groupby('code').code.transform('size')
    b0['weight']=b0.set_index(keys).index.map(a0.groupby(keys).weight.sum())/b0.groupby(keys).code.transform('size')
    assert np.isclose(b0.weight.sum(),1)
    for name in ['pre','post','mid','lag']:
        if name in a0 and z[name].notna().all():
            rec[name+'_treated']=np.dot(a0.weight,a0[name])
            rec[name+'_control']=np.dot(b0.weight,b0[name])
            rec[name+'_gap']=rec[name+'_treated']-rec[name+'_control']
    rec['did']=rec['post_gap']-rec['pre_gap']
    ref=b0.assign(change=b0.post-b0.pre).groupby(keys).change.mean()
    for side,x in enumerate([a0,b0]):
        x['score']=x.weight*(x.post-x.pre-x.set_index(keys).index.map(ref)-rec['did']*(1-side))*(1-2*side)
    scores=pd.concat([a0,b0]).groupby('code').score.sum()
    assert abs(scores.sum())<1e-7
    rec['clusters']=len(scores)
    if min(nt,nc)>=8:
        se=np.sqrt((scores**2).sum()*len(scores)/(len(scores)-1))
        if se>1e-10:
            q=student.ppf(.975,min(nt,nc)-1)
            rec.update(lo=rec['did']-q*se,hi=rec['did']+q*se,p=2*student.sf(abs(rec['did']/se),min(nt,nc)-1))
    results.append(rec)
    if method=='year' and sample=='all':
        details.append(pd.concat([a0,b0])[['code','year','arm','pre','post','weight','score']].assign(ID=rec['ID'],contrast=label,kind=kind))
def arm(x,threshold=0,sign=1):
    v=x*sign
    return np.select([v>threshold,v<=0],[1,0],np.nan)
def flag(t,c):
    return np.select([t,c],[1,0],np.nan)
def col(k,which=delta):
    return which[:,list(names).index(k)]
def lvl(k):
    return col(k,a)
def raw(k):
    return p[k].to_numpy()
def shift(x,h):
    return pd.Series(x).groupby(p.country).shift(-h).to_numpy()
def base_frame(exposure):
    return pd.DataFrame(dict(code=p.country,year=p.year,region=p.region,income=np.log(p.income_base),arm=exposure))
def run(i,x,ys,threshold=0,sign=1,rule=None,note='',extra=False):
    exposure=arm(col(x),threshold,sign) if rule is None else rule
    label=x+(' fall' if sign<0 else ' rise')+(' >'+str(threshold) if threshold else '')
    if rule is not None:label=x
    for y in ys:
        if x==y:continue
        z=base_frame(exposure)
        z['base']=lvl(y)
        z['lag']=col(y,before)
        z['mid']=col(y)
        z['pre']=col(y,before)
        z['post']=col(y,after)
        z=z.dropna(subset=['mid','pre','post'])
        fit=label+' → '+y
        for group in ['all','LMIC']:
            test(i,fit,z,u[y],group,note=note)
        if extra:
            for mode in ['region','matched']:test(i,fit,z,u[y],method=mode,note=note)
            for group in ['Low income countries','Lower middle income countries','Upper middle income countries']:
                test(i,fit,z,u[y],group,note=note)
        z['pre']=z.base
        z['post']=z.base+z.mid
        test(i,fit,z,u[y],kind='during',note=note)
        z['pre']=z.base+z.mid
        z['post']=z.pre+col(y,after)[z.index]
        test(i,fit,z,u[y],kind='later',note=note)
stages=['primary','lower','upper','tertiary']
def fields(k,levels=stages):return [s+'_'+k for s in levels if s+'_'+k in u]
def first(x,threshold=3):
    d=col(x)
    prior=col(x,before)
    later=col(x,after)
    event=(d>threshold)&(later>0)
    seen=pd.Series(event).groupby(p.country).cummax().groupby(p.country).shift(1,fill_value=False).to_numpy()
    return flag(event&~seen&(prior<=threshold),(d<=0)&~seen&(prior<=threshold)&np.isfinite(later))
def panel():
    for j,s0 in enumerate(stages):
        k=s0+'_gross'
        prior=col(k,before)
        middle=col(k)
        later=col(k,after)
        pause=(prior>3)&(abs(middle)<=3)
        rise=(prior>3)&(middle>3)
        drop=(prior>3)&(middle< -3)
        a0=s0+'_age'
        te=s0+'_teachers'
        density=s0+'_teachers_per_child'
        roll=s0+'_pupils'
        outcomes=[roll,te,density,k]
        if j<3:outcomes.append(s0+'_completion')
        if j<3:
            nxt=stages[j+1]
            run(2+j,k+' first sustained rise',[nxt+'_pupils',nxt+'_gross']+fields('completion',[nxt]),rule=first(k),note='First observed sustained rise, not historical onset')
        if j==0:
            run(1,'primary first grade size first sustained rise',['primary_gross','primary_nonrepeat','primary_completion'],rule=first('primary_grade1_size',5),note='Grade 1 stock proxy, includes repeaters')
            run(5,'primary first rise with prior secondary growth',['lower_gross','upper_gross','tertiary_gross'],rule=flag((first(k)==1)&(col('lower_gross',before)>0),(first(k)==1)&(col('lower_gross',before)<=0)))
        run(11,k+' pause vs rise',outcomes,rule=flag(pause,rise),extra=True)
        run(12,k+' decline vs rise',outcomes,rule=flag(drop,rise))
        run(13,k+' pause by prior teacher density',outcomes,rule=flag(pause&(col(density,before)>0),pause&(col(density,before)<=0)))
        if j==0:run(14,'near-universal primary vs below 90',[ 'lower_gross','lower_completion','lower_pupils'],rule=flag((lvl(k)>=90)&(middle>0),(lvl(k)<90)&(middle>0)))
        run(15,k+' recovery vs further loss',outcomes,rule=flag((prior<0)&(middle>0),(prior<0)&(middle<0)))
        run(16,k+' pause by prior age trend',outcomes,rule=flag(pause&(col(a0,before)>0),pause&(col(a0,before)<0)))
        run(17,k+' rebound vs still flat',outcomes,rule=flag((abs(prior)<=3)&(middle>3),(abs(prior)<=3)&(abs(middle)<=3)))
        run(18,k+' pupils rising with rate falling vs flat',[te,roll,density],rule=flag((col(roll)>0)&(middle< -3),(col(roll)>0)&(abs(middle)<=3)))
        prem=s0+'_premium' if j in [0,3] else 'secondary_premium'
        run(19,k+' rise with premium decline',outcomes,rule=flag((middle>3)&(col(prem)<0),(middle>3)&(abs(col(prem))<=2)))
        if j>0:run(20,stages[j-1]+'_completion',[roll,k],3)
        budget=s0+'_budget' if j in [0,3] else 'secondary_budget'
        run(21,k+' rising with budget cut',outcomes,rule=flag((middle>3)&(col(budget)<0),(middle>3)&(col(budget)>=0)))
        run(23,a0,[te,density,s0+'_pupils_per_teacher'],sign=-1)
        run(24,a0+' direction as fertility falls',[budget,te,density],rule=flag((col('fertility')<0)&(col(a0)>0),(col('fertility')<0)&(col(a0)<0)))
        if j<3:run(27 if j==0 else 28,a0,[roll,te,k,s0+'_completion'],sign=-1)
        run(31,'duration shift '+s0,[roll,k],rule=flag(col('duration')!=0,col('duration')==0) if False else arm(col('duration')),note='Compulsory years proxy, not grade boundary')
        if j<3:
            run(51,k,[s0+'_completion',s0+'_survey'],3,note='Completion and survey completion, not age at entry')
            run(52,k,[s0+'_survey'],3,note='Survey completion only')
        run(60,te,[roll,k,s0+'_pupils_per_teacher']+fields('completion',[s0]),100*np.log(1.05),extra=True)
        run(61,density,[roll,k,s0+'_pupils_per_teacher']+fields('completion',[s0]))
        run(62,k+' pupils rising by staffing',[s0+'_pupils_per_teacher']+fields('completion',[s0]),rule=flag((col(roll)>0)&(col(te)<=0),(col(roll)>0)&(col(te)>0)))
        run(63,te,[v for v in fields('teachers') if v!=te])
        if s0+'_qualified' in u:run(64,s0+'_qualified',fields('completion',[s0])+[k,roll])
        run(71,budget,[te,roll,k]+fields('completion',[s0]),100*np.log(1.05),extra=True)
        run(72,budget+'_pc',[te,density,k]+fields('completion',[s0]))
        run(77,budget,[te,k,roll]+fields('completion',[s0]),sign=-1)
        run(78,budget+' recovery',[te,roll,k],rule=flag((col(budget,before)<0)&(col(budget)>0),(col(budget,before)<0)&(col(budget)<0)))
        run(104,s0+'_private',['household_gdp',roll,k],note='Household GDP share covers all levels')
        run(105,'consumption_pc',[k,s0+'_private']+fields('completion',[s0]),sign=-1)
        run(106,prem,['household_gdp',s0+'_private',k],sign=-1)
        run(124,k,['farm','urban','wage_emp','productivity'],3)
        run(188,k+' by prior electricity',[roll,k,'tax_share','admin'],rule=flag((middle>3)&(lvl('electricity')<80),(middle>3)&(lvl('electricity')>=80)))
    for s0,nxt,i in zip(stages,stages[1:],[45,46,47]):
        run(i,s0+'_completion',[nxt+'_pupils',nxt+'_gross',nxt+'_entry_pool'] if nxt!='lower' else ['lower_pupils','lower_gross'],3,extra=True,note='Stock and rate proxies, no new entrants')
        run(48,nxt+'_gross',[s0+'_completion',s0+'_survey'],3,extra=True,note='Gross enrolment proxy for access')
        run(49,nxt+'_pupils',[nxt+'_gross',nxt+'_teachers'],note='Total pupil stock proxy only')
        for j,ys in [(130,['paid','prime_paid']),(131,['real_pay','hourly']),(132,['expected_pay']),(133,['paid','real_pay','expected_pay']),(136,['paid','employment','prime_emp','prime_paid']),(137,['paid','prime_paid','prime_emp','prime_informal']),(138,['prime_skilled_lo','prime_skilled_hi'])]:
            for exp in [nxt+'_gross',s0+'_adult_share']:
                run(j,exp,[s0+'_'+m for m in ys],note='Adult share measures higher attainment, not entrants')
        if i in [46,47]:
            run(134 if i==47 else 135,nxt+'_gross',[s0+'_'+k for k in ['skilled','low_skill','prime_self_other','prime_informal']],extra=True)
    run(50,'primary_repeat',['primary_nonrepeat','primary_pupils_per_teacher','primary_completion'],sign=-1)
    run(53,'primary_teachers_per_child',['primary_grade1_loss','primary_non_survival','primary_repeat'],extra=True)
    run(54,'upper pupils rising with shrinking population',['upper_teachers','upper_completion','upper_gross'],rule=flag((col('upper_age')<0)&(col('upper_pupils')>0),(col('upper_age')<0)&(col('upper_pupils')<=0)))
    for i,x,ys,sign in [(37,'lower_gross',['fertility'],1),(38,'tertiary_gross',['fertility'],1),(39,'fertility',fields('completion')+fields('pupils'),-1),(73,'education_share',['public_budget']+fields('teachers'),1),(74,'domestic_budget',['public_budget']+fields('pupils'),1),(75,'tax_share',['public_budget','duration']+fields('teachers'),1),(76,'gdp_pc',['public_budget','tax_share'],1),(115,'farm',fields('gross')+fields('completion'),-1),(116,'farm',fields('gross')+fields('teachers')+fields('private'),-1),(118,'urban',fields('gross')+fields('completion')+fields('teachers'),1),(119,'wage_emp',fields('gross')+fields('completion'),1),(120,'admin',fields('gross')+fields('completion'),1),(121,'productivity',fields('gross')+fields('budget'),1),(122,'gdp_pc',fields('gross')+fields('completion')+fields('teachers'),1),(125,'upper_completion',['wage_emp','farm','tax_share'],1),(126,'tertiary_gross',['upper_skilled','tertiary_premium','productivity'],1),(185,'electricity',fields('gross')+fields('teachers'),1),(186,'dpt',fields('gross')+fields('completion'),1),(187,'primary_gross',['admin','dpt','electricity'],1)]:
        run(i,x,ys,sign=sign,extra=i in [39,115,118,119,125],note='Annual national fertility only' if i in [37,38] else '')
    for k in ['primary_premium','secondary_premium','tertiary_premium']:
        run(139,k,fields('gross')+['household_gdp'],sign=-1)
    run(123,'consumption relative to GDP',['household_gdp']+fields('private'),rule=arm(col('consumption_pc')-col('gdp_pc')))
    run(76,'income growth by tax share',['public_budget']+fields('teachers'),rule=flag((col('gdp_pc')>0)&(col('tax_share')>0),(col('gdp_pc')>0)&(col('tax_share')<=0)))
    for i,x in [(89,'aid'),(91,'aid'),(92,'aid_net')]:
        run(i,x,['public_budget','education_share','primary_teachers','primary_pupils','primary_teachers_per_child'],extra=True)
    run(93,'foreign funding with stable domestic budget',['education_share','public_budget'],rule=flag((col('foreign_share')>0)&(abs(col('domestic_budget'))<=5),(col('foreign_share')<0)&(abs(col('domestic_budget'))<=5)))
    for i,t0,c0 in [(86,(lvl('foreign_share')>0)&(col('foreign_share',b)>0),(lvl('foreign_share')==0)&(col('foreign_share',b)==0)),(87,(lvl('foreign_share')==0)&(col('foreign_share',b)>0),(lvl('foreign_share')==0)&(col('foreign_share',b)==0)),(88,(lvl('foreign_share')>0)&(col('foreign_share',b)==0),(lvl('foreign_share')>0)&(col('foreign_share',b)>0))]:
        for y in ['public_budget','domestic_budget','education_share','primary_teachers','primary_pupils']:
            f=base_frame(flag(t0,c0))
            f['pre']=lvl(y)
            f['post']=col(y,b)
            test(i,'recorded foreign funding → '+y,f,u[y],kind='during')
if __name__=='__main__':
    panel()
    pd.DataFrame(results).to_csv(out/'panel.csv',index=False)
    pd.DataFrame(audit).to_csv(out/'support.csv',index=False)
    pd.concat(details).to_csv(out/'cases.csv.gz',index=False)
    print(len(results),len(audit),flush=True)
