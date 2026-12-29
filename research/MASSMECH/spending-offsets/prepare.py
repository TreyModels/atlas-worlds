"""Rebuild the two input tables from the pinned public MASSMECH release."""
from pathlib import Path
import sys, hashlib
import pandas as pd
ROOT = Path(__file__).resolve().parent
prior = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'persistence-hysteresis'
def load(name,sha):
    f = prior/name
    assert hashlib.sha256(f.read_bytes()).hexdigest()==sha, f'Wrong input vintage: {f}'
    return pd.read_csv(f)
h = load('household.csv','a370fbc9888b598819490bcc45f95c77c60ef6ede50abea1d75afa54354c99e9')
g = load('government/spending.csv','fb09dbb4b5d7c50108ecfb6ddb0d6fb85b95337cefa3fcc9f8326c3fea4cecdc')
d = load('same_dates.csv','dea4eff4b7d0e2438e7e54470de054f96d9fb3f10775f05cc5938d5a5fd98514')
keys = ['code','stage','year']
keep = keys+['population','real_total','flag']
def valid(x):
    return x.loc[(x.population>0)&(x.real_total>0),keep]
z = valid(g).merge(valid(h),on=keys,suffixes=('_g','_h'),validate='1:1')
assert z.population_g.eq(z.population_h).all()
z.drop(columns='population_h').rename(columns={'population_g':'population'}).sort_values(keys).to_csv(ROOT/'matched.csv',index=False)
d.drop(columns=[c for c in d if c.endswith('_student')]).to_csv(ROOT/'episodes.csv',index=False)
