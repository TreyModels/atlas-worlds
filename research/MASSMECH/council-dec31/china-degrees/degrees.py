"""Scale advertised eligibility counts by the annual flow of graduates at each level."""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent


def main():
    grads = pd.read_csv(root/'graduates.csv').set_index('year')
    transfers = pd.read_csv(root/'transfers.csv').set_index('year')
    jobs = pd.read_csv(root.parent/'china-hiring/slots.csv').set_index('year')
    data = grads.join(jobs[['openings','junior_possible','junior_no_degree',
                            'bachelor_possible','graduate_minimum']]).join(
                            transfers[['academic_transfer','vocational_transfer']])
    data['bachelor_graduates'] = data.academic_bachelor + data.vocational_bachelor
    data['transfer_entrants'] = data.academic_transfer + data.vocational_transfer
    data['transfer_per_100_short'] = 100 * data.transfer_entrants / data.short_graduates
    for label, places, graduates in [
        ('short', 'junior_possible', 'short_graduates'),
        ('short_no_degree', 'junior_no_degree', 'short_graduates'),
        ('bachelor', 'bachelor_possible', 'bachelor_graduates'),
        ('postgraduate', 'graduate_minimum', 'graduate_degrees')]:
        data[label+'_per_million'] = 1e6 * data[places]/data[graduates]
        data[label+'_prior_year'] = 1e6 * data[places]/data[graduates].shift()
    assert (data.bachelor_graduates + data.short_graduates).loc[2020] == 7971991
    assert (data.bachelor_graduates + data.short_graduates).loc[2024] == 10593802
    data.round(5).to_csv(root/'access.csv')
    print(data[['short_per_million','short_no_degree_per_million','bachelor_per_million',
                'postgraduate_per_million','transfer_per_100_short']].round(2).to_string())
    for year in [2019, 2020, 2021]:
        print('Change to 2025, % from',year)
        for col in ['short_graduates','bachelor_graduates','graduate_degrees',
                    'junior_possible','junior_no_degree','bachelor_possible','graduate_minimum',
                    'short_per_million','short_no_degree_per_million','bachelor_per_million','postgraduate_per_million']:
            print(col,round(100 * (data.loc[2025,col]/data.loc[year,col]-1),1))
    print('Timing check, vacancy year 2026 to 2025 graduate flow')
    print((1e6*jobs.loc[2026,['junior_possible','junior_no_degree','bachelor_possible','graduate_minimum']].to_numpy(float) /
           data.loc[2025,['short_graduates','short_graduates','bachelor_graduates','graduate_degrees']].to_numpy(float)).round(2))


if __name__ == '__main__':
    main()
