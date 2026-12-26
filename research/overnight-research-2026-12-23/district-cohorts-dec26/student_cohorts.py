"""Aggregate offer contrasts for the Colombia lottery and Kenya admissions cutoff."""
import argparse
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import t

OUT = Path(__file__).resolve().parent


def arm_contrast(arms, group, outcome):
    assert all(len(a) >= 30 and a.isin([0, 1]).all() for a in arms)
    v = np.array([a.var()/len(a) for a in arms])
    df = v.sum()**2 / sum(vi**2/(len(a)-1) for vi, a in zip(v, arms))
    se = np.sqrt(v.sum())
    effect = arms[1].mean() - arms[0].mean()
    ci = t.ppf(.975, df) * se
    return dict(group=group, outcome=outcome,
                     n_approx=10*round(sum(map(len, arms))/10),
                     loser_pct=100*arms[0].mean(), winner_pct=100*arms[1].mean(),
                     diff_pp=100*effect, low_pp=100*(effect-ci), high_pp=100*(effect+ci))


def colombia(raw):
    d = pd.read_sas(raw / 'aerdat4.sas7bdat')
    rows = []
    for group, mask in {'all': d.SEX2.notna(), 'female': d.SEX2.eq(0),
                        'male': d.SEX2.eq(1)}.items():
        for outcome in ['FINISH6', 'FINISH7', 'FINISH8', 'REPT', 'INSCHL', 'HASCHILD']:
            sample = d.loc[d.BOG95SMP.eq(1) & mask]
            if outcome != 'HASCHILD':
                sample = sample.loc[sample.TAB3SMPL.eq(1)]
            arms = [sample.loc[sample.VOUCH0.eq(i), outcome].dropna() for i in (0, 1)]
            rows.append(arm_contrast(arms, group, outcome))
    frame = d.loc[d.BOG95SMP.eq(1) & d.TAB3SMPL.eq(1)]
    for group, mask in {'mother_at_most_grade5': frame.MOM_SCH.le(5),
                        'mother_above_grade5': frame.MOM_SCH.gt(5)}.items():
        arms = [frame.loc[mask & frame.VOUCH0.eq(i), 'FINISH8'].dropna() for i in (0, 1)]
        rows.append(arm_contrast(arms, group, 'FINISH8'))
    arms = [frame.loc[frame.SEX2.eq(0) & frame.VOUCH0.eq(i), 'HASCHILD'].dropna() for i in (0, 1)]
    rows.append(arm_contrast(arms, 'female_schooling_sample', 'HASCHILD'))
    pd.DataFrame(rows).to_csv(OUT/'colombia_lottery.csv', index=False, float_format='%.4f')


def colombia_exam(raw):
    with ZipFile(raw/'colombia-exam.zip') as z, z.open('aerdata_colombia2.dta') as f:
        d = pd.read_stata(f, convert_categoricals=False)
    d = d.loc[d.checkid.eq(1) & d.age.between(9, 25)]
    rows = []
    for group, mask in {'all': d.vouch0.notna(), 'female': d.sex_name.eq(0),
                        'male': d.sex_name.eq(1)}.items():
        for match in ['match_i', 'match_ic', 'match_i7', 'match_ic7']:
            arms = [d.loc[mask & d.vouch0.eq(i), match].dropna() for i in (0, 1)]
            rows.append(arm_contrast(arms, group, match))
    pd.DataFrame(rows).to_csv(OUT/'colombia_exit_exam.csv', index=False, float_format='%.4f')


def kenya(raw):
    with ZipFile(raw/'kenya.zip') as z, z.open('ozier2018JHRv1_1/dta/ozier_jhr_rep_data_v1_1.dta') as f:
        d = pd.read_stata(f, convert_categoricals=False)
    rows = []
    for cutoff in ['author_sex_specific', 'common_250']:
        if cutoff == 'common_250':
            d = d.loc[d.rkcpe.notna()].copy()
            d['rkcpe'] = (d.kcpe_confirmed_first.astype(float)-250)/100
            d['passrkcpe'] = d.rkcpe.ge(0).astype(float)
            d['int_pass_rkcpe'] = d.rkcpe * d.passrkcpe
        for band in [0.8, 0.6, 0.4]:
            # Convert Stata floats to doubles before comparison, as in Stata expressions.
            sample = d.loc[d.rkcpe.astype(float).abs() < band]
            for group, mask in {'all': sample.female.notna(), 'male': sample.female.eq(0),
                                'female': sample.female.eq(1),
                                'female_age18plus': sample.female.eq(1) & sample.age_at_klps2_approximate.ge(18)}.items():
                outcomes = ['anysecondary', 'finishsecondary']
                if group == 'female_age18plus':
                    outcomes.append('pregnant_by_18')
                for outcome in outcomes:
                    s = sample.loc[mask, ['passrkcpe', 'rkcpe', 'int_pass_rkcpe', outcome]].dropna()
                    assert s.groupby('passrkcpe').size().min() >= 30
                    x = np.column_stack([np.ones(len(s)), s.iloc[:, :3]])
                    y = s[outcome].to_numpy(float)
                    b = np.linalg.lstsq(x, y, rcond=None)[0]
                    scores = pd.DataFrame(x * (y-x@b)[:, None]).groupby(s.rkcpe.to_numpy()).sum().to_numpy()
                    n, k = x.shape
                    g = len(scores)
                    bread = np.linalg.inv(x.T @ x)
                    se = np.sqrt((bread @ (scores.T @ scores) @ bread)[1, 1] * g/(g-1)*(n-1)/(n-k))
                    ci = t.ppf(.975, g-1) * se
                    rows.append(dict(cutoff=cutoff, bandwidth_points=round(band*100), group=group, outcome=outcome,
                                     n_approx=10*round(n/10), score_clusters=g, diff_pp=100*b[1],
                                     low_pp=100*(b[1]-ci), high_pp=100*(b[1]+ci)))
    pd.DataFrame(rows).to_csv(OUT/'kenya_cutoff.csv', index=False, float_format='%.4f')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw', type=Path)
    raw = parser.parse_args().raw
    colombia(raw)
    colombia_exam(raw)
    kenya(raw)
