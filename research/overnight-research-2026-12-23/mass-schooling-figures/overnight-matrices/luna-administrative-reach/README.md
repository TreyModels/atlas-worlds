# Do countries with greater public service capacity expand schooling faster?

Across 12 matched comparisons, every 95% interval includes zero. The estimates describe how much faster schooling grew over five years in the country with greater initial service capacity. The comparisons use one more hospital bed per 1,000 residents, 50 more police officers per 100,000 residents, or a one-percentage-point higher share of employment in public administration, defence and compulsory social security.

|School measure|Hospital beds|Police|Public administration|
|---|---:|---:|---:|
|Primary completion|−0.06 (49)|−0.12 (34)|−0.10 (33)|
|Lower-secondary completion|+0.07 (43)|+0.05 (41)|+0.12 (41)|
|Upper-secondary completion|−0.28 (46)|+0.08 (42)|+0.03 (35)|
|Tertiary gross enrolment|+1.26 (69)|−0.09 (11)|+0.11 (16)|

Cells give the difference in percentage points and the number of distinct systems in parentheses. Some countries contribute to several years. The tertiary hospital-bed interval runs from −0.17 to +2.69 points. Tertiary police and public administration have few matches. The results leave room for meaningful effects. Each service has its own eligible sample. Beds measure health infrastructure, police counts measure personnel, and the employment share measures an industry that includes defence. None directly measures the reach or quality of government services.

Match countries in the same calendar year, within 0.25 log points of income per person, 10 points of urban population share and 5 points of starting schooling. For completion, also match on the same side of 90%. Compute the ratio of summed differences in five-year gains to summed initial service gaps, multiplied by the unit above. The variance accounts for countries that appear in multiple pairs. The design compares countries with similar measured starting conditions. Unmeasured differences can still explain subsequent changes.

The 108 planned rows in results.csv cover the main contrasts and sensitivity checks. pairs.csv.gz, balance.csv and overlap.csv document the selection of countries. The nine imputed completion comparisons also have intervals that cross zero. School baselines and service densities remain observed. Missing school endpoints qualify only within bounded gaps. Coverage of nominal 90% prediction intervals under masking ranged from 84.8% to 91.5%. Straight-line interpolation had lower mean absolute error in all nine validation checks. Treat these draws as a sensitivity test. Tertiary enrolment has no validated endpoint model in this package.

Run match.py, imputed.py and Rscript verify.R from this directory. The Python scripts use the sibling infrastructure, service-reach and imputation packages. See [infrastructure data preparation](../luna-infrastructure/prepare.py) for WDI, ILO and UNODC sources, and [service reach](../luna-service-reach/) for schooling, income and urban series. The [change-order tests](../luna-infrastructure/) measure earlier changes in both orders. The test here compares baseline service density with later school growth.
