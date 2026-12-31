from data import *
from scipy.stats import spearmanr
def age_gap():
    s=pd.read_csv(root.parent/'youth-global'/'age_series.csv.gz')
    s=s[s.code.ne('USA')].copy()
    names=['u_15_19','u_20_24','u_25_29','u_adult']
    s=s.dropna(subset=names)
    s=s.drop_duplicates(['code','year'],keep=False)
    s['gap']=s.u_20_24-s.u_25_29
    s['adult_gap']=s.u_20_24-s.u_adult
    s['young_gap']=s.u_15_19-s.u_20_24
    s['teen_gap']=s.u_15_19-s.u_adult
    x=histories()
    s['peer']=s.code.isin(x.code)
    s['early']=s.year.lt(2019)
    rows=[]
    for scope,b in [('global',s),('peers',s[s.peer]),('pre2019',s[s.early]),('peer_pre2019',s[s.peer&s.early])]:
        for field in ['gap','adult_gap','young_gap','teen_gap']:
            v=b.groupby('code')[field].agg(['size','median','min'])
            rows.append(dict(scope=scope,field=field,countries=len(v),windows=len(b),
                             median=v['median'].median(),positive_median=v['median'].gt(0).sum(),
                             all_positive=v['min'].gt(0).sum(),fraction_positive=b.groupby('code')[field].apply(lambda z:(z>0).mean()).mean()))
    pd.DataFrame(rows).to_csv(root/'age_gap.csv',index=False,float_format='%.8g')
    a=s[s.peer&s.year.isin([2019,2023])].set_index(['code','source','year'])
    z=a.xs(2023,level='year')[names+['gap','adult_gap']]-a.xs(2019,level='year')[names+['gap','adult_gap']]
    z.dropna().to_csv(root/'age_changes.csv',float_format='%.8g')
    print(pd.DataFrame(rows).round(2).to_string(index=False))
    print(z.dropna().median().round(2),len(z.dropna()))

def mix():
    a=pd.read_csv(root/'attainment.csv.gz')
    a=a[a.year.isin([2019,2023]) & a.code.isin(histories().code)].copy()
    a['edu']=a.edu.replace({'LTB':'low','BAS':'low','INT':'intermediate','ADV':'advanced','TOTAL':'total'})
    a=a.groupby(['code','age','source','year','edu'])[['POP_3WAP','EAP_3EAP','UNE_3UNE']].sum(min_count=1).unstack()
    rows=[]
    for key,g in a.groupby(level=['code','age','source']):
        if len(g)!=2:continue
        g=g.droplevel([0,1,2]).sort_index()
        if not g.index.equals(pd.Index([2019,2023],name='year')):continue
        parts=['low','intermediate','advanced']
        pop=g.POP_3WAP[parts]
        lf=g.EAP_3EAP[parts]
        unemployed=g.UNE_3UNE[parts]
        if pop.isna().any().any() or lf.isna().any().any() or unemployed.isna().any().any():continue
        if (lf<=0).any().any() or (unemployed>lf).any().any():continue
        if (abs(pop.sum(axis=1)-g.POP_3WAP.total)/g.POP_3WAP.total>.02).any():continue
        if (abs(lf.sum(axis=1)-g.EAP_3EAP.total)/g.EAP_3EAP.total>.02).any():continue
        if (abs(unemployed.sum(axis=1)-g.UNE_3UNE.total)/g.UNE_3UNE.total>.02).any():continue
        weights=lf.div(lf.sum(axis=1),axis=0)
        rates=100*unemployed/lf
        change=(weights*rates).sum(axis=1).diff().iloc[-1]
        comp=weights.diff().iloc[-1]*rates.mean()
        within=rates.diff().iloc[-1]*weights.mean()
        assert np.isclose(change,comp.sum()+within.sum())
        rows.append(dict(code=key[0],age=key[1],source=key[2],increase=change,mix=comp.sum(),within=within.sum(),
            tertiary_share=100*weights.advanced.diff().iloc[-1],tertiary_population=pop.advanced.diff().iloc[-1],
            tertiary_rate=rates.advanced.diff().iloc[-1],secondary_rate=rates.intermediate.diff().iloc[-1],
            low_rate=rates.low.diff().iloc[-1],tertiary_contribution=within.advanced,secondary_contribution=within.intermediate,
            low_contribution=within.low))
    d=pd.DataFrame(rows)
    d.to_csv(root/'mix.csv',index=False,float_format='%.8g')
    print(d.groupby('age').mean(numeric_only=True).round(2).T)
    print(d[['code','age','increase','mix','within','tertiary_share','tertiary_rate','secondary_rate']].round(2).to_string(index=False))
if __name__=='__main__':
    age_gap()
    mix()
