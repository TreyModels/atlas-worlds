"""Synthetic children, with no CFPS inputs."""
from pathlib import Path
import tempfile
import pandas as pd
import numpy as np
import parents

rng = np.random.default_rng(712)
n = 4000
children = np.arange(1, n + 1)
families = np.repeat(np.arange(1, 1 + n // 2), 2)
mother = families + 10000
father = families + 20000
age = rng.integers(10, 16, n)
sex = rng.integers(0, 2, n)
districts = rng.integers(1, 81, n // 2)
psu = np.repeat(districts, 2)
goal = rng.choice([5, 6, 7, 8, 9], n)
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    for year in [2020, 2022]:
        s = str(year)[-2:]
        age_now = age + year - 2020
        current = np.where(age_now >= 16, 5, np.where(age_now >= 13, 4, 3))
        proxy = pd.DataFrame(dict(pid=children, age=age_now, gender=sex, psu=psu,
                                  respc1pid=mother, pid_a_f=father, pid_a_m=mother,
                                  wc3=current, wc1=1, ws5=1, wd2=goal,
                                  wd4=rng.integers(0, 2, n), wt1=rng.integers(0, 2, n),
                                  wd402=rng.integers(0, 2, n)*1000, wd503r=rng.integers(0, 2, n)*500,
                                  wf501=rng.integers(1, 5, n), wf502=rng.integers(1, 5, n)))
        proxy['fid'+s] = families
        proxy['urban'+s] = psu % 2
        proxy['provcd'+s] = psu % 10 + 11
        proxy['rswt_natcs'+s+'n'] = rng.uniform(.5, 2, n)
        if year == 2020:
            proxy['we103'] = rng.integers(1, 5, n)
            for field in ['we403', 'we404', 'we405', 'we407']:
                proxy[field] = rng.integers(0, 11, n)
            proxy.loc[0, 'wd2'] = 11
            proxy.loc[1, 'wd2'] = -8
            proxy.loc[2, 'respc1pid'] = -8
            proxy.loc[3, 'wd4'] = 79
        else:
            proxy = proxy.loc[proxy.age.lt(16)]
        adult = pd.DataFrame(dict(pid=mother[::2], age=rng.integers(33, 52, n//2), gender=0,
                                  employ=1, jobclass=4, qg5=rng.integers(0, 2, n//2)))
        adult[f'cfps{year}edu'] = rng.integers(2, 7, n//2)
        school = pd.DataFrame(dict(pid=children, age=age_now, gender=sex,
                                   qc1=rng.integers(0, 2, n), qs5=rng.choice([1, 3, 5], n)))
        school[f'cfps{year}sch'] = current - 1
        people = pd.concat([adult, school], ignore_index=True)
        finances = pd.DataFrame({'fid'+s:families[::2], 'fincome1_per':rng.uniform(0, 50000, n//2)})
        for name, table in [('childproxy',proxy),('person',people),('famecon',finances)]:
            table.to_stata(root / f'cfps{year}{name}_generated.dta', write_index=False)
    tables = {y: parents.load(root, y) for y in [2020, 2022]}
    base = parents.prepare(tables[2020], 2020)
    assert base.loc[1, 'degree'] == 0 and pd.isna(base.loc[2, 'degree'])
    assert pd.isna(base.loc[3, 'unsigned']) and pd.isna(base.loc[4, 'saving'])
    results = parents.report(tables)
    assert len(results['primary']) == 12
    assert results['primary']['2020_degree_to_2022_ordinary'] is not None
    assert results['siblings']['2022_saving']['pairs'] > 100
    assert results['same_parent_same_child']['degree']['change_pp'] == 0
    assert all(row['holm'] >= row['p'] for row in results['primary'].values() if row)
    assert parents.contrast(base[:50], 'degree', 'saving', ['age']) is None
    people = tables[2022][1].iloc[0:0]
    x = parents.follow(base, tables[2022][0], people)
    assert x.observed.sum() == 0 and x.advanced.isna().all()
    print('Synthetic checks passed.')
