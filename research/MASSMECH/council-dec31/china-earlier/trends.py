"""Compare observed provincial shares and period differences without imputation."""
from pathlib import Path
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
early=pd.read_csv(root/'moe.csv')
late=pd.concat([pd.read_csv(root.parent/'china-provinces'/f) for f in ['moe.csv','moe_extra.csv']])
x=pd.concat([early,late],ignore_index=True)
assert not x.duplicated(['year','province','stage']).any()
panel=x.set_index(['province','year','stage']).unstack('stage')
panel.columns=['_'.join([stage,name]) for name,stage in panel.columns]
panel['ordinary_share']=100*panel.ordinary_entrants/(panel.ordinary_entrants+panel.vocational_entrants)
panel['ordinary_intensity']=100*panel.ordinary_entrants/panel.junior_graduates
panel['entry_intensity']=100*(panel.ordinary_entrants+panel.vocational_entrants)/panel.junior_graduates
panel.to_csv(root/'panel.csv',float_format='%.6f')
available=panel.ordinary_share.unstack('year')
national=pd.read_csv(root.parent/'china-progression/harmonized.csv').set_index('year')
for year in available:
    if pd.notna(available.loc['总计',year]):assert abs(available.loc['总计',year]-national.loc[year,'ordinary_share_narrow'])<.000001
available.loc['总计']=national.ordinary_share_narrow
available.to_csv(root/'shares.csv',float_format='%.6f')
out=[]
for key,row in available.iterrows():
    observed=row.dropna()
    old=observed[observed.index<=2020]
    new=observed[observed.index>=2021]
    if 2015 not in old or 2021 not in new or 2024 not in new:continue
    prior=np.polyfit(old.index,old,1)[0] if len(old)>=2 else np.nan
    current=np.polyfit(new.index,new,1)[0]
    anchor=(new.loc[2021]-old.loc[2015])/6
    record=dict(province=key,n_prior=len(old),years_prior=' '.join(map(str,old.index)),pre_2015_20_slope=prior,post_2021_24_slope=current,
                difference=current-prior,anchor_slope_2015_21=anchor,anchor_difference=current-anchor,
                observed_2021_24=new.loc[2024]-new.loc[2021],expected_from_prior=3*prior,expected_from_anchor=3*anchor,
                observed_above_anchor=new.loc[2024]-new.loc[2021]-3*anchor)
    out.append(record)
r=pd.DataFrame(out)
r.to_csv(root/'trend.csv',index=False,float_format='%.6f')
z=r[r.province!='总计']
print('Province coverage',z.n_prior.value_counts().to_dict())
print('Above earlier 2015–21 anchor slope',sum(z.anchor_difference>0),'of',len(z))
print('Above earlier 2015–21 anchor increase',sum(z.observed_above_anchor>0),'of',len(z))
print('National',r[r.province=='总计'].round(3).to_string(index=False))
print('First quartile and median',z.anchor_difference.quantile([.25,.5]).round(2).to_dict())
print('Below anchor',z[z.anchor_difference<=0].province.tolist())
