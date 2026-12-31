# Signed employment contracts in China

The archived 2022 analysis found a 16.73-point gap in signed contracts for upper-secondary versus junior-secondary education among currently employed adults aged 25–54. The model adjusted for age, sex, residence, province and occupation. This package tests whether the gap was present in 2020 using the same comparisons. It contains the earlier aggregate benchmarks and new code tested on synthetic data. No confidential survey file was used in writing or testing this package.

## What the two surveys ask

Both CFPS questionnaires ask whether a contract was signed for the respondent’s main job. The definition covers written arrangements with enterprises, public institutions and public agencies. The job section can also ask about a recently ended job, so the analysis requires current employment. The three in-scope job classes are paid agricultural work, nonagricultural employment and nonagricultural casual work. The own-farm and other self-employment categories skip the contract question. The questionnaire can classify agricultural employees of organizations among jobclass 4. The 2020 and 2022 items use the same wording and routing. [2020 questionnaire, GE and G5](https://www.isss.pku.edu.cn/cfps/docs/20211231105840852013.pdf#page=65) · [2022 questionnaire, GE and G5](https://www.isss.pku.edu.cn/cfps/docs/20230418165546339659.pdf#page=64)

The questionnaires print 1 for yes and 5 for no. The prior 2022 analysis used a released 0/1 variable. The runner reads the attached value labels and only accepts a documented pair. Unsupported coding stops the run. The 2016 questionnaire has the same item, but the earlier Guangzhou audit reported that the public files lack PSU identifiers. We therefore omit 2016 from the paired PSU comparisons. [2016 questionnaire](https://www.isss.pku.edu.cn/cfps/docs/20210423123448359274.pdf)

The original model uses cross-sectional nonresponse-adjusted person weights and PSU-clustered intervals. The education coding matches prior CFPS checks. The main specification excludes code 9, consistent with the 2022 replication. A sensitivity groups it with primary or less. Residence codes refer to urban or rural location. Two-digit occupation uses the leading two digits of the four-digit ISCO field. The scripts keep the same occupation-valid sample for the baseline and adjusted regressions. The new comparison includes a jobclass-4 restriction, an employer-type adjustment, and the model without an occupation-availability requirement. These describe conditional differences in access to contracts. They cannot establish a hiring minimum or what would happen to an individual who completed more schooling.

## Authorized local analysis

This runner is for the data custodian under the terms of the research agreement. Keep inputs local. Place the two benchmark CSVs beside contracts.py. Supply the two original Stata files and a separate directory for aggregate output.

```sh
python3 test_contracts.py
python3 contracts.py --file2020 /path/to/2020-person.dta --file2022 /path/to/2022-person.dta --output /path/to/aggregate-results
```

The 2022 comparison is checked against contracts_china_2022.csv and contract_gaps_china_2022.csv before any outputs are saved. A mismatch stops release. The other outputs are rates.csv, contrasts.csv and changes.csv. Rates and contrasts are released only when all four groups have sufficient observations on both sides of the contract question. A missing output row may mean insufficient support or unavailable occupational or employer codes. Counts are rounded to the nearest ten. Intervals for a change use the sum of both marginal standard errors as a conservative upper bound on uncertainty under unknown cross-wave covariance. Holm covers the full set of estimable model contrasts and changes. The analysis does not infer independent annual samples from repeated person records. No microdata are written or printed.

The preceding [China study](https://github.com/TreyModels/atlas-worlds/blob/d30558f6/research/overnight-research-2026-12-23/mass-schooling-figures/markets-notes.md) supplied the two aggregate benchmark tables. The included protocol is PLAN.md. The synthetic checks cover both binary encodings, negative skip codes, optional columns, sparse samples, the adjacent contrast calculations and the uncertainty adjustment.
