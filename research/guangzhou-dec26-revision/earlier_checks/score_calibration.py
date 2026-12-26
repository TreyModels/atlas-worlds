from pathlib import Path
import pandas as pd
import numpy as np

root = Path(__file__).parent
draws = pd.read_csv(root.parent / 'draws.csv').set_index('draw')
phi = pd.read_csv(root / 'phi.csv').query("ensemble == 'noses'").set_index('draw')
f9 = pd.read_csv(root / 'f9.csv').query("k == 0").set_index('i')
arms = pd.read_csv(root / 'arms.csv').set_index('draw')
eligible = draws.loc[
    draws.error.isna()
    & (draws.local_demand < 0.90)
    & draws.rev26_pre_share.between(0.15, 0.30)
    & draws.rev26_post_share.between(0.20, 0.40)
    & draws.rev26_pre_ratio.between(2.5, 6.0)
]
assert len(draws) == 20480 and len(eligible) == 753
assert phi.index.is_unique and set(phi.index) == set(eligible.index)
cohort = eligible.join(phi, validate='one_to_one')
assert np.allclose(cohort.base_gap, 100 * (cohort.rev26_rich40 - cohort.rev26_poor40))
assert np.allclose(cohort.base_T, cohort.rev26_T)
assert np.allclose(cohort.total_gap, cohort.sum_phi_gap)
frozen = cohort.rev26_R2zk.between(.08, .17)
assert set(cohort[frozen].index) == set(arms.index) == set(f9.index)
scenarios = [('Frozen', .08, .17), ('Anhui', .08, .10), ('Jilin', .0341, .0541),
             ('Anhui, wider', .07, .11), ('Jilin, wider', .0241, .0641), ('No score screen', None, None)]
rows = []
for label, lo, hi in scenarios:
    sub = cohort if lo is None else cohort.loc[cohort.rev26_R2zk.between(lo, hi)]
    row = dict(scenario=label, lower_r2=lo, upper_r2=hi, settings=len(sub), overlap_with_frozen=sub.index.isin(arms.index).sum(),
               median_wealth_score_r2=sub.rev26_R2zk.median(), median_gap_pp=sub.base_gap.median(),
               p05_gap_pp=sub.base_gap.quantile(.05), p95_gap_pp=sub.base_gap.quantile(.95),
               median_poor40_pct=100*sub.rev26_poor40.median(), median_rich40_pct=100*sub.rev26_rich40.median(),
               median_gap_extreme_tenths_pp=(100*(sub.rev26_rich10-sub.rev26_poor10)).median(),
               median_T=sub.base_T.median(), median_S=sub.rev26_S.median(), median_Sstar=sub.rev26_Sstar.median(),
               mean_six_contributions_pp=sub.total_gap.mean())
    for mechanism in ('home', 'zone', 'routes', 'tutoring', 'kindergarten', 'boarding'):
        contribution=sub[f'shapley_{mechanism}_gap'].mean()
        row[f'{mechanism}_mean_pp']=contribution
        row[f'{mechanism}_share_pct']=100*contribution/sub.total_gap.mean()
    if sub.index.isin(arms.index).all():
        policy = arms.loc[sub.index]
        gap = lambda arm: 100*(policy[f'{arm}_rich40'] - policy[f'{arm}_poor40'])
        assert np.allclose(gap('base'), sub.base_gap)
        row['median_restriction_minus_no_restriction_pp']=(gap('base')-gap('nored')).median()
        row['median_removing_boarding_pp']=(gap('allday')-gap('base')).median()
        tutoring=f9.loc[sub.index]
        row['median_tutoring_regression_sd']=tutoring.est.median()
        row['median_tutoring_assigned_gain_sd']=tutoring.avg.median()
        row['n_nonpositive_tutoring_coefficients']=sum(tutoring.est<=0)
        row['n_coefficients_below_assigned_gain']=sum(tutoring.est<tutoring.avg)
    rows.append(row)
out=pd.DataFrame(rows)
assert round(out.iloc[0].median_gap_pp, 2)==25.72 and round(out.iloc[0].home_share_pct, 2)==60.53
assert round(out.iloc[-1].median_gap_pp, 2)==24.13 and round(out.iloc[-1].home_share_pct, 2)==58.81
out.to_csv(root.parent / 'score_calibration_sensitivity.csv',index=False,float_format='%.6f')
print(out[['scenario','settings','median_gap_pp','p05_gap_pp','p95_gap_pp','median_T','median_S','median_Sstar','home_mean_pp','home_share_pct','zone_share_pct','tutoring_mean_pp','tutoring_share_pct','median_restriction_minus_no_restriction_pp','median_removing_boarding_pp','median_tutoring_regression_sd','median_tutoring_assigned_gain_sd','n_nonpositive_tutoring_coefficients','n_coefficients_below_assigned_gain']].round(4).to_string(index=False))
