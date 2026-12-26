"""Equal-country comparison among systems observed with narrowing and widening wage gaps."""
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent
data=pd.read_csv(root.parents[1]/'surplus-actors-dec26/modern_windows.csv.gz')
data=data.query("actor=='family' and outcome in ['tertiary_ger','upper_ger'] and x!=0").copy()
data['narrowing']=data.x<0
data['expanded']=data.y>0
rates=data.groupby(['outcome','h','code','narrowing']).expanded.mean().unstack().dropna()
rates.columns=['widening','narrowing']
rates['difference']=rates.narrowing-rates.widening
rates.to_csv(root/'wage_balance_systems.csv')
print(rates.groupby(['outcome','h']).agg(systems=('difference','size'),narrowing=('narrowing','mean'),widening=('widening','mean')))
