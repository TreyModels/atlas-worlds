from run268 import *
d=pd.read_csv(Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv',encoding='latin1',low_memory=False)
keys=['eduout_prim','eduout_lowsec','eduout_upsec','trans_prim','trans_lowsec','attend_higher_1822']
f=d.query("category=='Total' and survey in ['DHS','MICS']").rename(columns={'iso_code':'code','survey':'program'}).copy()
for k in keys:
    f[k]=100*f[k+'_m'].where(f[k+'_m'].between(0,1)&(f[k+'_no']>=50))
f=f[['code','program','year']+keys].drop_duplicates(['code','program','year'],keep=False)
f.to_csv(out/'attendance_input.csv',index=False)
def attendance():
    for j,st in enumerate(stages):
        exp=st+'_gross'
        y=keys[j] if j<3 else keys[-1]
        for program in ['DHS','MICS','combined']:
            h=f if program=='combined' else f[f.program==program]
            h=h.dropna(subset=[y]).sort_values(['code','year','program']).drop_duplicates(['code','year'])
            h=h.merge(p[['country','year',exp]].rename(columns={'country':'code'}),on=['code','year'])
            g=h.groupby('code')
            z=h[['code','year','program']].copy()
            z['arm']=arm((h[exp]-g[exp].shift(1)).to_numpy(),3)
            z['pre']=g[y].shift(1)
            z['post']=h[y]
            z['year']=5*(z.year//5)
            z=z[(h.year-g.year.shift(1)).between(2,10)]
            test(52,program+' '+exp+' → '+y,z,'pp',kind='survey levels',note='Out-of-school share, not individual dropout' if j<3 else 'Higher attendance at ages 18–22')
    for j in range(2):
        y=keys[3+j]
        exp=stages[j]+'_completion'
        h=f.dropna(subset=[y]).sort_values(['code','year','program']).drop_duplicates(['code','year'])
        h=h.merge(p[['country','year',exp]].rename(columns={'country':'code'}),on=['code','year'])
        g=h.groupby('code')
        z=h[['code','year','program']].copy()
        z['arm']=arm((h[exp]-g[exp].shift(1)).to_numpy(),3)
        z['pre']=g[y].shift(1)
        z['post']=h[y]
        z['year']=5*(z.year//5)
        z=z[(h.year-g.year.shift(1)).between(2,10)]
        test(45+j,exp+' → '+y,z,'pp',kind='survey levels',note='WIDE transition metric, mixed programmes')
def costs():
    for st in ['primary','secondary','tertiary']:
        budget=lvl(st+'_budget')
        age=lvl(st+'_age') if st!='secondary' else 100*np.log(np.exp(lvl('lower_age')/100)+np.exp(lvl('upper_age')/100))
        spending=budget-age
        x=shift(spending,3)-spending
        z=base_frame(arm(x))
        for level in ([st] if st!='secondary' else ['lower','upper']):
            for k in ['teachers','teachers_per_child','pupils','gross','completion']:
                y=level+'_'+k
                if y not in u:continue
                z['pre']=col(y,before)
                z['mid']=col(y)
                z['post']=col(y,after)
                z['base']=lvl(y)
                z['lag']=z.pre
                for group in ['all','LMIC']:
                    test(72,st+' spending per school-age child → '+y,z,u[y],sample=group)
                test(72,st+' spending per school-age child → '+y,z,u[y],method='matched')
                z['pre']=z.base
                z['post']=z.base+z.mid
                test(72,st+' spending per school-age child → '+y,z,u[y],kind='during')
attendance()
costs()
pd.DataFrame(results).to_csv(out/'coverage.csv',index=False)
pd.DataFrame(audit).to_csv(out/'coverage_support.csv',index=False)
pd.concat(details).to_csv(out/'coverage_cases.csv.gz',index=False)
print(len(results),len(audit))
