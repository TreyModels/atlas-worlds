import pandas as pd
import numpy as np

a=pd.read_csv('annual.csv').set_index(['code','year'])
s=pd.read_csv('staff.csv').query('stage=="primary"')
x=pd.read_csv('accounts.csv')
def values(z,field,offset):
    return a[field].reindex(pd.MultiIndex.from_arrays([z.code,z.year+offset])).to_numpy()
def real_growth(z,field,n):
    r=values(z,field,0)/values(z,field,-n)
    prices=values(z,'deflator_wdi',0)/values(z,'deflator_wdi',-n)
    return 100*np.log(r/prices)
assert np.allclose(s.pay_during,real_growth(s,'b_wages_prim_educ',1))
assert np.allclose(s.teachers_during,values(s,'primary_teachers',0)-values(s,'primary_teachers',-1))
assert np.allclose(s.ratio_during,s.pay_during-s.teachers_during)
assert np.allclose(s.intensity_during,s.teachers_during-s.pupils_during)
check=x.query('years==3 and cut and combined_loss')
def amount(z,k,j):
    return values(z,k,j)/values(z,'deflator_wdi',j)*np.exp(-values(z,'population',j)/100)
wage_drop=0
sector_drop=0
cap_drop=0
for k in ['educ','health']:
    for p,t in [('t','b_'+k),('w','b_wages_'+k),('c','b_capex_'+k)]:
        first=amount(check,t,-3)
        last=amount(check,t,0)
        assert np.allclose(100*np.log(last/first),check[k+p+'_during'])
        if p=='t':sector_drop+=first-last
        elif p=='c':cap_drop+=first-last
        else:wage_drop+=first-last
assert np.all((cap_drop>=sector_drop*.5)==check.absorb)
assert len(check)==85
rows=[]
for n in [1,2,3]:
    z=x.query('cut and years==@n and combined_loss')
    selections={'all':z,'first_eligible':z.drop_duplicates('code'),'first_cut':z.loc[z['first']],
                'confirmed':z.loc[z.cut_imf.eq(True)],'all_years_decline':z.loc[z.declines.eq(n)]}
    for label,selection in selections.items():
        for group,d in selection.groupby('absorb'):
            rows.append(dict(years=n,sample=label,absorbed=group,windows=len(d),countries=d.code.nunique(),
                both_payrolls_up=d.both_wage_during.eq(100).sum(),both_shares_up=d.both_shares_during.eq(100).sum()))
pd.DataFrame(rows).to_csv('capital-accounting.csv',index=False)
rows=[]
for n in [1,2,3]:
    z=x.query('cut and years==@n and prior and later')
    for k in ['budget','educw','healthw','educc','healthc','educw_share','healthw_share']:
        row=dict(years=n,item=k,windows=len(z),countries=z.code.nunique())
        for period in ['prior','during','later','cumulative']:
            y=z[k+'_'+period]
            row[period]=z.groupby('code')[k+'_'+period].mean().median()
            row[period+'_up']=y.gt(0).sum()
        rows.append(row)
pd.DataFrame(rows).to_csv('recovery.csv',index=False)
print('Verified all primary wage changes and all three-year cut cases with combined sector losses.')
