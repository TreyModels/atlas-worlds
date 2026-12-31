from run268 import *
from screen import adjust
folder=Path('screen')
# Compare earlier outcomes and the subsequent growth gap on identical histories.
for level in ['primary','lower','upper']:
    gross=level+'_gross'
    y=level+'_completion'
    xp=col(gross,before)
    xe=col(gross)
    age=level+'_age'
    for choice in ['growth','pause','decline']:
        if choice=='growth':arm0=flag(xe>3,xe<=0)
        elif choice=='pause':arm0=flag((xp>3)&(abs(xe)<=3),(xp>3)&(xe>3))
        else:arm0=flag((xp>3)&(xe< -3),(xp>3)&(xe>3))
        for subset in ['all','shrinking before','growing before','prior completion below 80','prior completion above 80','steady age']:
            z=base_frame(arm0)
            z['base']=lvl(y)
            z['lag']=col(y,before)
            z['early']=shift(col(y,before),-3)
            z['mid']=col(y)
            z['after']=col(y,after)
            z['age_change']=col(age,before)
            z=z.dropna()
            if subset=='shrinking before':z=z[z.age_change<0]
            if subset=='growing before':z=z[z.age_change>0]
            if subset=='prior completion below 80':z=z[z.base<80]
            if subset=='prior completion above 80':z=z[z.base>=80]
            if subset=='steady age':z=z[abs(z.age_change)<=3]
            for m in ['year','region','matched']:
                z['pre']=z.lag
                z['post']=z.after
                test(11,level+' '+choice+' '+subset,z,'pp',method=m,kind='prior vs after')
                z['pre']=z.early
                z['post']=z.lag
                test(11,level+' '+choice+' '+subset,z,'pp',method=m,kind='earlier change')
    for shift0 in [0,1,2,3,4]:
        # Completion reports lag the cohort's actual time in the final grade.
        z=base_frame(flag((xp>3)&(abs(xe)<=3),(xp>3)&(xe>3)))
        z['base']=shift(lvl(y),shift0)
        z['pre']=shift(col(y,before),shift0)
        z['lag']=z.pre
        z['mid']=shift(col(y),shift0)
        z['post']=shift(col(y,after),shift0)
        z=z.dropna()
        test(11,level+' completion dating +'+str(shift0),z,'pp',kind='shifted windows',note='Shifted dates include post-exposure observations. Descriptive timing only.')
f=pd.DataFrame(results)
f['key']=f.contrast+' '+f.method
pre=f[f.kind=='earlier change'].set_index('key')
z=f[f.kind!='earlier change'].copy()
z['lead']=z.key.map(pre.did)
z['lead_p']=z.key.map(pre.p)
z['lead_lo']=z.key.map(pre.lo)
z['lead_hi']=z.key.map(pre.hi)
adjust(z)
z.to_csv(folder/'focus.csv',index=False)
print('focus',len(z),sum(z.holm_all<.05),sum(z.by_all<.05))
print(z.query("contrast.str.startswith('upper pause') and method=='year'")[['contrast','treated','controls','did','lo','hi','lead','lead_p','holm_all']].round(3).to_string(index=False))
print(z.query("contrast.str.contains('completion dating') and contrast.str.startswith('upper')")[['contrast','did','lo','hi','holm_all']].round(3).to_string(index=False))
print(z.query("holm_all<.05")[['contrast','method','did','lead','lead_p','holm_all']].round(4).to_string(index=False)[:900])
