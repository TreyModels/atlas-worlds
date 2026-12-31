"""Sensitivity of graduate comparisons to educational changes within the birth cohort."""
from exposure import *
def main():
    s=source().set_index(keys)
    a=cohorts().set_index(keys)
    v=s[['grad20','grad25','secondary20','secondary25','income_group','size20','size25']]
    q=v.reset_index()
    q.year-=5
    a=a.join(v).join(q.set_index(keys).add_prefix('next_'))
    a=a.reset_index()
    a['graduate_gain']=a.next_grad25-a.grad20
    a['secondary_gain']=a.next_secondary25-a.secondary20
    a['cohort_growth']=a.next_size25-a.size20
    a['relative_gain']=a.next_grad25/a.grad20
    d=a.dropna(subset=['graduate_gain','secondary_gain','cohort_growth','u_a_change','u_i_change','u_diff_change','u_t_change'])
    d=d[d.grad20.gt(0)&d.next_grad25.between(0,100)&d.secondary20.between(0,100)&d.next_secondary25.between(0,100)]
    rows=[]
    for name,z in [('matched',d),('stable_size',d[d.cohort_growth.abs()<=10]),('small_grad_growth',d[d.graduate_gain.abs()<=5]),
                   ('small_proportional',d[d.relative_gain.between(.75,1.25)]),('low_growth',d[d.graduate_gain<=10]),
                   ('LMIC',d[d.income_group.ne('High income countries')]),('high_growth',d[d.graduate_gain>10]),
                   ('five_year_grid',d[d.year.mod(5).eq(0)])]:
        g=z.groupby('code')[['grad20','next_grad25','graduate_gain','secondary_gain','cohort_growth','u_a_change','u_i_change','u_diff_change','u_t_change']].mean()
        n=len(g)
        if n<5:continue
        r=dict(scope=name,countries=n,windows=len(z),**g.mean().to_dict())
        for label in ['u_a_change','u_diff_change']:
            ci=t.ppf(.975,n-1)*g[label].std()/np.sqrt(n)
            r[label+'_low']=g[label].mean()-ci
            r[label+'_high']=g[label].mean()+ci
        rows.append(r)
    out=pd.DataFrame(rows)
    out.to_csv(root/'composition.csv',index=False,float_format='%.8g')
    print(out.round(2).to_string(index=False))
if __name__=='__main__':main()
