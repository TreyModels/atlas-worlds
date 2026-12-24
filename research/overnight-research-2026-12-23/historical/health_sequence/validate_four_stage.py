from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent/'four_stage.py';s=p.read_text().split('for d,m,f,s in itertools.product')[0];n={'__file__':str(p)};exec(compile(s,'four_stage_prefix','exec'),n);cross=n['cross'];years=np.arange(1990,2010)
def events(positions):
 return [cross(years,np.where(years<yr,lo,hi),cut,direction) for yr,lo,hi,cut,direction in zip(positions,[0,100,6,0],[100,10,2,100],[50,50,4,50],['up','down','down','up'])]
def classify(e):
 inv=[(i,j) for i in range(4) for j in range(i+1,4) if e[j]['upper_year']<=e[i]['lower_year']];ordered=all(e[i]['upper_year']<=e[i+1]['lower_year'] for i in range(3));return 'break' if inv else 'ordered' if ordered else 'overlap'
assert classify(events([1992,1994,1996,1998]))=='ordered';assert classify(events([1992,1996,1994,1998]))=='break';assert classify(events([1992,1994,1994,1998]))=='overlap';assert cross(years,np.ones(len(years))*60,50,'up')['status']=='left_censored';print('ordered, inversion, overlapping intervals and left censoring passed')
