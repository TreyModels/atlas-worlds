"""Audit the sample overlap, staffing comparisons and change in mean forecast error."""
from argparse import ArgumentParser
from pathlib import Path
import pandas as pd


def main(repo, destination):
    research = repo / 'research'
    history = research / 'overnight-research-2026-12-23'
    cohort = pd.read_csv(history / 'mass-schooling-figures/entry-validation/systems.csv')
    completion = pd.read_csv(history / 'seven-systems-dec26/matched_stage_systems.csv')
    cohort = cohort.loc[cohort.prediction.isin(['open', 'rise', 'fall'])]
    completion = completion.dropna()
    assert cohort.code.is_unique and completion.COUNTRY_ID.is_unique
    sample = pd.DataFrame({
        'cohort': pd.Series(True, index=cohort.code),
        'completion': pd.Series(True, index=completion.COUNTRY_ID)
    }).eq(True)
    sample.rename_axis('code').sort_index().to_csv(destination / 'sample-membership.csv')
    staffing = pd.read_csv(history / 'pair-origins-dec26/common_offset_pairs.csv')
    staff = staffing.query("stage == 'primary' and metric == 'teachers_per_100_age' and period == 'before'")
    assert staff.pair.is_unique
    scores = pd.read_csv(research / 'MASSMECH/empirical-tests/mechanism_scores.csv')
    forecast = scores.set_index('test').loc['primary_intake to lower_roll']
    stats = {
        'cohort sample': sample.cohort.sum(),
        'completion sample': sample.completion.sum(),
        'in both samples': sample.all(axis=1).sum(),
        'primary staffing both dates exact': (staff.start_offset.eq(-5) & staff.end_offset.eq(0)).sum(),
        'primary staffing both dates shared': len(staff),
        'primary staffing difference positive': staff.difference.gt(0).sum(),
        'percent rise in mean squared forecast error': -100 * forecast.mean_gain / forecast.baseline_mse
    }
    pd.Series(stats, name='value').rename_axis('statistic').to_csv(destination / 'sample-checks.csv')


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('repo', type=Path)
    main(parser.parse_args().repo, Path(__file__).resolve().parent)
