from run268 import *
root=Path('/Users/treymenefee/Documents/Codex/2026-12-26/look-you-can-see-an-atlas/MASSMECH Four/Demand/Council/aid_sources')
d=pd.read_csv(root/'crs.csv',dtype={'SECTOR':str,'MEASURE':str},low_memory=False)
d=d.query("MEASURE=='100' and MODALITY=='_T' and FLOW_TYPE=='D' and DONOR in ['ALLD','5WB002','USA','GBR'] and SECTOR in ['11220','11260','11320','11420']")
keys=['code','year','SECTOR']
x=d.pivot(index=keys,columns='DONOR',values='usd_million_2024').rename(columns={'ALLD':'total','5WB002':'IDA'})
agency=pd.read_csv(root/'agency.csv',dtype={'SECTOR':str}).pivot(index=keys,columns='agency',values='usd_million_2024')
x=x.join(agency).reset_index()
x.to_csv(out/'donor_input.csv.gz',index=False)
stages=['primary','lower','upper','tertiary']
def compare():
    for sector,s0 in zip(['11220','11260','11320','11420'],stages):
        h=x[x.SECTOR==sector].merge(p.rename(columns={'country':'code'}),on=['code','year'],how='left')
        h=h.set_index(['code','year']).sort_index()
        def lag(k,t):
            return h[k].reindex(pd.MultiIndex.from_arrays([h.index.get_level_values(0),h.index.get_level_values(1)+t])).to_numpy()
        y=h.index.get_level_values(1).to_numpy()
        for name,i in [('total',90),('USAID',94),('DFID',95),('FCDO',95),('IDA',96)]:
            t0,t3=lag('total',0),lag('total',3)
            a0,a3=lag(name,0),lag(name,3)
            ok=(a0>=0)&(a3>=0)&(a0<=t0)&(a3<=t3)&(t0>0)&(t3>0)
            if name=='DFID':ok&=y+3<2020
            if name=='FCDO':ok&=y>=2020
            if name in ['USAID','DFID','FCDO'] and ('USA' if name=='USAID' else 'GBR') in h:
                country='USA' if name=='USAID' else 'GBR'
                ok&=(a0<=lag(country,0))&(a3<=lag(country,3))
            z=h.reset_index()[['code','year','region']]
            d0=a3-a0
            z['arm']=flag(ok&(d0>0),ok&(d0<0))
            z['aid_change']=d0
            z['other_change']=t3-t0-d0
            z['total_change']=t3-t0
            z['base_aid']=a0
            z['final_aid']=a3
            z['sector']=s0
            z['donor']=name
            z['residual_before']=t0-a0
            z['residual_after']=t3-a3
            if name!='total':
                tables.append(z[z.arm.notna()].copy())
                z['pre']=z.residual_before
                z['post']=z.residual_after
                test(i,name+' '+s0+' → other recorded aid',z,'USD m',kind='during',note='Total less named donor, includes other agencies of same country')
                z['pre']=100*z.residual_before/t0
                z['post']=100*z.residual_after/t0
                test(i,name+' '+s0+' → other aid relative to starting total',z,'pp',kind='during')
                z['pre']=lag('total',0)-lag('total',-3)-(lag(name,0)-lag(name,-3))
                z['post']=lag('total',6)-lag('total',3)-(lag(name,6)-lag(name,3))
                if name=='DFID':z.loc[y+6>=2020,'post']=np.nan
                if name=='FCDO':z.loc[y-3<2020,'pre']=np.nan
                test(i,name+' '+s0+' → other aid growth',z,'USD m')
            for k in [s0+'_teachers',s0+'_pupils',s0+'_teachers_per_child','public_budget','domestic_budget','education_share']:
                z['pre']=lag(k,0)-lag(k,-3)
                z['post']=lag(k,6)-lag(k,3)
                z['mid']=lag(k,3)-lag(k,0)
                test(i,name+' '+s0+' → '+k,z,u[k])
                z['pre']=lag(k,0)
                z['post']=lag(k,3)
                test(i,name+' '+s0+' → '+k,z,u[k],kind='during')
            if name!='total':
                z['arm']=flag(ok&(a0>0)&(a3==0),ok&(a0>0)&(a3>0))
                z['pre']=z.residual_before
                z['post']=z.residual_after
                test(97,name+' '+s0+' exit → other aid',z,'USD m',kind='during',note='Explicit zero at end only')
tables=[]
compare()
t=pd.concat(tables)
t['other_fell']=t.other_change<0
t['full_offset']=(t.arm==1)&(t.total_change<=0)
t['replaced']=(t.arm==0)&(t.total_change>=0)
t.to_csv(out/'donor_windows.csv',index=False)
q=t.groupby(['donor','sector','arm']).agg(periods=('code','size'),countries=('code','nunique'),other_fell=('other_fell','sum'),full_offset=('full_offset','sum'),replaced=('replaced','sum'),median_change=('aid_change','median'),median_other=('other_change','median')).reset_index()
q.to_csv(out/'donor_summary.csv',index=False)
pd.DataFrame(results).to_csv(out/'donors.csv',index=False)
pd.DataFrame(audit).to_csv(out/'donors_support.csv',index=False)
pd.concat(details).to_csv(out/'donors_cases.csv.gz',index=False)
print(len(results),len(audit))
