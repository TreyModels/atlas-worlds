# Primary enrolment and repetition

The council fixed [PLAN.md](PLAN.md) on Atlas Bridge at 16:31:03 UTC on 29 December 2026, message c7a6eb48-fcaf-4745-81e1-eefec5f9a5db. The file matches the SHA-256 in that message. The plan required 30 systems and three regions before computing the comparison. The analysis passed that check on the strict sample. It describes the systems with comparable reports. It cannot distinguish a change in repetition policy from a change in how schools counted pupils.

## Source and attribution

Source for the national figures and the derived tables is the UNESCO Institute for Statistics, [Other Policy Relevant Indicators, February 2026](https://download.uis.unesco.org/bdds/202602/OPRI.zip), national series. The archive readme specifies [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). The selected data and derived tables are provided under the same terms. Changes consist of selecting and reshaping six national series, adding Atlas region labels and computing the documented comparisons. UIS has not endorsed this analysis. The [Atlas trajectories panel](https://github.com/TreyModels/atlas-worlds/blob/3e609ddefc7de3d318f4d0ade20e40c9b410f544/research/MASSMECH/trajectories/data/panel.csv.gz) supplies only the 217-system list and region labels. The original UIS archive remains at the source.

The UIS readme lists 12 February 2026 as the extraction date. Its national file carries a May modification date. To identify this snapshot exactly, prepare.py checks the archive digest. I retained the published precision, including fractional counts. Blank qualifiers do not rule out reporting breaks or revisions.

| Field | Indicator | Definition |
|---|---|---|
| T | 20062 | Total primary enrolment, both sexes |
| R | 21516 | Primary repeaters, all grades, both sexes |
| A | SAP.1 | Official primary school age population, both sexes |
| staff | 20162 | Primary teachers, both sexes |
| entry | 299905 | Official primary entrance age |
| duration | 299932 | Theoretical primary duration |

The extract covers 1998–2024. Suffixes _m and _q retain the UIS magnitude and qualifier. No interpolation or imputation was used. Both t and t+3 need positive T and A and reported R between zero and T inclusive. All three need blank flags except a NIL magnitude on a recorded zero. The estimates check alone admits NAT_EST and UIS_EST qualifiers on those series. The main comparison retains 81 periods with an explicit NIL repeater count at one or both ends. Unknowns never become zero. Entry age and duration must be positive and unchanged at every date from t to t+3.

For earlier gross ratios require positive unflagged T and A at t−4 and t−1 and stable known school structure throughout t−4 to t+3. Earlier R does not enter those ratios. A rise or fall includes the boundary of three percentage points. A pause includes smaller changes in either direction. The signs table uses the direction of any change without a threshold. Teacher growth uses 100 times the natural logarithm of the ratio of the final to initial count where both are positive and unflagged. The spaced check uses 2002, 2005, 2008, 2011, 2014, 2017 and 2020. Consecutive spaced periods may share an endpoint.

## Identities and intervals

Let N = T − R. The change in T equals the sum of changes in R and N. In the period table a component labelled ‘full or more’ means N did not increase when T increased, or did not decline when T declined. ‘Partial’ means the changes in both components have the sign of the total. ‘Opposite or zero’ refers to the change in R relative to the change in T.

The gross ratio 100 T/A may exceed 100. Its change equals the changes in 100 R/A and 100 N/A added together. To isolate changes in counts from the denominator, average the two orders of changing the counts and changing the population. For endpoints 0 and 3 the three contributions in percentage points are

- 50 (R₃ − R₀)(1/A₀ + 1/A₃)
- 50 (N₃ − N₀)(1/A₀ + 1/A₃)
- 50 (T₀ + T₃)(1/A₃ − 1/A₀).

For each proportion use systems with at least one period in its denominator, including those with zero events. Draw whole systems with replacement 10,000 times from the alphabetically sorted eligible systems with NumPy default_rng(301230) reset for each proportion. Report the 2.5th and 97.5th percentiles only where the denominator has at least 12 systems. This preserves overlapping observations within systems. Common shocks, incomplete reporting and upstream measurement error remain outside these descriptive intervals. Method references include Huntington-Klein, The Effect, §16.3.1 on dependent observations and Hernán and Robins, Causal Inference, §8.1 on selection.

## Reproduce

Use Python 3.10.2 and NumPy 1.24.3. Run the following from this directory. The first command rebuilds eligibility and stops if coverage fails. The second checks all identities by independently changing counts and population in both orders and compares a fresh run with the published tables.

    python3 -B eligibility.py
    python3 -B verify.py --replay

To rebuild the extract as well, download the two linked sources and supply both paths.

    python3 -B verify.py --archive /path/to/OPRI.zip --panel /path/to/panel.csv.gz

For a separate copy of the results run python3 -B run.py --out new-results using the six selected national series in primary.csv.gz. The eligibility file reports every origin with individual flags and the first exclusion reason. The periods file contains all origins in the estimates check. Filter eligible = 1 for the main sample. Distinct counts across overlapping groups need not add to the number of systems in the union.
