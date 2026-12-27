"""Validate the catalogue ledger and summarize distinct, comparable results."""
from pathlib import Path
import sqlite3
import pandas as pd
from fetch import here,cache,catalogue
db=sqlite3.connect(cache/'results.sqlite')
cov=pd.read_csv(here/'coverage.csv')
assert cov.id.is_unique and set(cov.id)==set(catalogue.id)
assert not db.execute('select 1 from scores where p is not null and (systems<10 or windows<20 or p<0 or p>1 or lo>r or hi<r or bh<p-1e-10 or holm<p-1e-10) limit 1').fetchone()
assert not db.execute('select 1 from scores group by id,stratum,stage,mode having count(*)!=2 or min(systems)!=max(systems) or min(windows)!=max(windows) limit 1').fetchone()
both=pd.read_sql("""
select i.id,i.stratum,i.stage,i.direction,i.r as imputed_r,i.systems as imputed_systems,i.holm as imputed_holm,
o.r as observed_r,o.systems as observed_systems,o.holm as observed_holm
from scores i join scores o using(id,stratum,stage,direction)
where i.mode='imputed' and o.mode='observed' and (i.holm<=.05 or o.holm<=.05)
order by i.holm,o.holm""",db)
both.to_csv(here/'paired_discoveries.csv.gz',index=False)
n=int(cov.estimated.sum())
assert n==db.execute('select count(p) from scores').fetchone()[0]
counts=pd.read_csv(here/'counts.csv')
overview=counts.groupby('mode')[['estimable','holm_hits','bh_hits']].sum()
valid=pd.read_csv(here/'imputation_validation.csv.gz')
coverage=(valid.masked*valid.coverage95).sum()/valid.masked.sum()
stable=both[(both.imputed_holm<=.05)&(both.observed_holm<=.05)&(both.imputed_r*both.observed_r>0)]
meta=catalogue.set_index('id')
examples=stable.sort_values(['imputed_systems','imputed_holm'],ascending=[False,True]).drop_duplicates('id').head(8)
lines=['# Schooling and work in the ILOSTAT catalogue','',
       f'The catalogue contains {len(cov):,} tables. {sum(catalogue.freq=="A"):,} are annual. The matrix yielded at least one estimate in {sum(cov.estimated>0):,} tables. It kept every reported category as a separate comparison if support permitted; the same worker populations appear in many related classifications. Counts of tests are not counts of independent findings.','',
       '| Inputs | Estimable directional comparisons | Holm at 5% | BH at 5% |','|---|---:|---:|---:|']
for mode,r in overview.iterrows():
    lines.append(f'| {mode} | {int(r.estimable):,} | {int(r.holm_hits):,} | {int(r.bh_hits):,} |')
lines+=['',f'{len(stable):,} comparisons in {stable.id.nunique():,} ILO tables passed Holm in both modes with the same sign. The tests in the two modes share records. Agreement is a sensitivity check, not independent replication.','',
        '## Examples with the widest country coverage among those passing both screens','',
        '| ILO measure | Stratum | School stage | Earlier change | Systems (imputed) | r (imputed) | r (source endpoints) |','|---|---|---|---|---:|---:|---:|']
if examples.empty:
    lines=lines[:-4]+['','All three imputed Holm hits measure the same demographic association: earlier tertiary enrolment growth and later change in the population aged 30–34, for both sexes combined, men and women separately. The correlations range from −.24 to −.26 in 82 systems. Population counts include people outside employment. None of the imputed job outcomes passed Holm. The fourth BH hit concerned later informal employment among people aged 65 or older in a union; its 17 systems and 23 windows make it particularly sensitive to individual observations. The two modes use different support, uncertainty and family sizes.']
for r in examples.itertuples():
    title=meta.loc[r.id,'indicator.label']
    lines.append(f'| {title} | {r.stratum.replace("|",", ")} | {r.stage} | {r.direction} | {r.imputed_systems} | {r.imputed_r:.3f} | {r.observed_r:.3f} |')
lines+=['','## Reading the matrix','',
'CR.1, CR.2 and CR.3 are primary, lower-secondary and upper-secondary completion. GER.5T8 is tertiary gross enrolment. Compare five-year changes separated by a whole year on the same records for the two orders. The coefficients are partial correlations after centering changes by calendar period. There is no control for unobserved national trends, national income, fertility or common changes peculiar to a region. Reversing order cannot identify a policy effect. Population growth can raise employment counts even if shares fall. Source revisions and evolving ICLS employment definitions matter, particularly for own-use farm production.',
'',f'The masked-year check hid {int(valid.masked.sum()):,} reported labour values across {len(valid):,} strata and found {coverage:.1%} inside the nominal 95% draw interval. This tests interior years with reported adjacent observations. It leaves uncertainty about longer gaps and non-random missingness. Draws condition on the fitted innovation scale, and estimates treat source-provided modelled values as fixed. An observed endpoint here means published by the source; ILO modelled and imputed observations can appear in both modes. Disaggregations can share identical modelled national trends.',
'','## Agricultural employment','',
'The two-digit occupation file separates market-oriented skilled agricultural workers (ISCO-08 61), subsistence farmers/fishers/hunters/gatherers (63) and agricultural/forestry/fishery labourers (92). The separate ISIC 01 row counts crop and animal production, hunting and related services. See farm_occupation_counts.csv.gz and farm_occupation_scores.csv. For ISCO 61, the two secondary stages had 22 and 20 imputed systems, with no catalogue-adjusted hit. Primary and tertiary lacked sufficient windows. In Indonesia the broader agricultural workforce rose from 37.9 to 40.7 million between 2019 and 2024, while its employment share slipped from 28.7% to 28.4%. Use farming_scores.csv for the separately locked 16-test family, and farming_latest_pairs.csv for all 130 latest reported five-year pairs. In 98 systems the agricultural share fell; in 24 of those, employment in the sector increased. None of the 16 tests passed Holm in either input mode. Shares divide agricultural employment by all employment in the same source and year. The sector extends beyond people whose occupation is farmer.',
'','## Files and reproduction','',
'catalogue.csv defines the input universe. retrieval.csv records raw input hashes and errors; coverage.csv, excluded_strata.csv.gz and the empty score cells distinguish exclusions from misses. matrix.csv.gz includes all scored and unscored attempted combinations and their uncertainty. discoveries.csv.gz contains both error-control screens; paired_discoveries.csv.gz aligns the two input modes. counts.csv gives stage and direction totals. labels.csv.gz decodes ILO categories. The protocol, real-earnings supplement and farm rule were committed before the respective scores.',
'','Run fetch.py, inputs.py, matrix.py, collect.py, farming.py and summarize.py with Python, NumPy, pandas, SciPy and requests. For the original vintages use the matching raw bulk files in ~/overnight-research-local/massmech-ilo. The public catalogue and files may change. The school panel uses the project’s archived observed-audit/draws and November 2026 UIS SDG bulk release. The CPI supplement used World Bank FP.CPI.TOTL, hash 2f8ac97f8cf69e70a392b5e8b523aa2c41bd7408bd5037bc4f24a6e5d645b2da. Percentages in a classification may overlap; do not aggregate the strata without the definition of the original questionnaire.']
(here/'README.md').write_text('\n'.join(lines)+'\n')
