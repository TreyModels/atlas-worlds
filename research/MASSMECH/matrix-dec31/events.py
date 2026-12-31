from changes import *
data=pd.read_csv('panel.csv.gz').rename(columns={'country':'code'})
index=data.set_index(['code','year'])
variables=pd.read_csv('units.csv').variable
def fetch(z,k,offset):
    return index[k].reindex(pd.MultiIndex.from_arrays([z.code,z.t+offset])).to_numpy()
def events():
    p=pd.read_csv('policy.csv').rename(columns={'year':'t'})
    q=pd.read_csv('primary_aid.csv')
    for k in ['joint','comp_only','free_only','any','comp','free','aid_up','aid_up20']:
        aid=k.startswith('aid')
        z=q.copy() if aid else p.copy()
        if aid:
            z['treated']=z.aid1>z.aid0
            if k=='aid_up20':
                z=z[(z.aid1>=1.2*z.aid0)|(z.aid1<=.8*z.aid0)].copy()
        else:
            group={'any':['comp_only','free_only','joint'],'free':['free_only','joint'],'comp':['comp_only','joint']}.get(k,[k])
            z=z[z.policy.isin(group+['stable'])].copy()
            z['treated']=z.policy.isin(group)
        z['region']=fetch(z,'region',0)
        z['income']=np.log(fetch(z,'income_base',-1))
        for y in variables:
            lags=[-4,-1,2,5] if aid else [-4,-1,2]
            v=[fetch(z,y,i) for i in lags]
            z['base']=v[1]
            for label,pre,post in [('levels',v[1],v[2]),('growth',v[1]-v[0],v[2]-v[1])] if not aid else [('levels',v[1],v[2]),('growth',v[1]-v[0],v[3]-v[2])]:
                z['pre']=pre
                z['post']=post
                did(z,k,'national',y,label)
                if y in ['primary_teachers','primary_pupils','primary_teachers_per_child','upper_gross','lower_gross','upper_completion','lower_completion','fertility','primary_grade1_loss','primary_non_survival','primary_repeat','primary_gross','primary_budget','wage_emp','farm']:
                    did(z,k,'national',y,label,'region')
                    did(z,k,'national',y,label,'matched')
    finish('events')
    out.clear()
    cases.clear()
def aid_audit():
    z=pd.read_csv('primary_aid.csv')
    z['treated']=z.aid1>z.aid0
    z['region']=fetch(z,'region',0)
    for k in ['staff','pupils','population','density','gross','class_size']:
        for period,target in [('before','pre'),('after','post')]:
            def growth(key):
                return 100*np.log(z[key+'_'+period+'1']/z[key+'_'+period+'0'])
            z[target]=growth(k) if k in ['staff','pupils','population'] else growth({'density':'staff','gross':'pupils','class_size':'pupils'}[k])-growth('staff' if k=='class_size' else 'population')
        for mode in ['year','region']:
            did(z,'primary_aid_up','primary',k,'growth',mode)
    finish('aid_audit')
    out.clear()
    cases.clear()
if __name__=='__main__':
    aid_audit()
    events()
