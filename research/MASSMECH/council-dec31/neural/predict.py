"""Load the saved compact network and return changes in the original units."""
from model import prepare,root
from pathlib import Path
from regular import predict
import numpy as np
import pandas as pd
import argparse
def forecast(country,year,h):
    p,x,_,_=prepare(h)
    select=p.code.eq(country)&p.year.eq(year)
    if select.sum()!=1:raise ValueError('Select one observed country-year from panel.csv.gz')
    with np.load(root/f'compact_{h}.npz',allow_pickle=False) as model:
        value=x.loc[select,model['names'].tolist()].to_numpy(float)
        z=np.clip((value-model['mean'])/model['sd'],-5,5)
        missing=np.isnan(z)
        z=np.column_stack([np.nan_to_num(z),missing[:,model['mask']].astype(float)])
        params=[model[f'w{i}'] for i in range(4)]
        change=predict(z,params)[0]*model['scale']+model['loc']
        values=p.loc[select,model['targets'].tolist()].iloc[0]
        output=pd.DataFrame({'outcome':model['targets'],'start':values.to_numpy(),'change':change})
    output['end']=output.start+output.change
    output['country']=country
    output['start_year']=year
    output['end_year']=year+h
    scores=pd.read_csv(root/f'compact_scores_{h}.csv').query("scope=='all' and split=='time'")
    output=output.merge(scores[['outcome','network','flat','ridge','countries']],on='outcome',how='left')
    output=output.rename(columns={'network':'later_period_MAE','flat':'flat_MAE','ridge':'ridge_MAE'})
    return output.dropna(subset=['start'])
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('country')
    parser.add_argument('year',type=int)
    parser.add_argument('horizon',type=int,choices=[3,5])
    parser.add_argument('--output',type=Path)
    a=parser.parse_args()
    result=forecast(a.country.upper(),a.year,a.horizon)
    if a.output:result.to_csv(a.output,index=False,float_format='%.8g')
    else:print(result.round(3).to_string(index=False))
