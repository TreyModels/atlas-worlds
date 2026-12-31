# MASSMECH | Fifteen proposed tests

The first four address the persistence of expansion. These are proposals. For each comparison I would first count the countries with all required dates. I would preserve the country histories, report the earlier differences and use country-clustered intervals. Where there is a dated policy change I would compare the affected groups with eligible groups still awaiting the change. In the absence of such a change the estimates concern timing or prediction. I would adjust for multiple comparisons within each family of outcomes.

## 1. Primary intake

Does a larger final primary class predict more lower-secondary pupils three years later, even with a full year between the two changes? Compare the same countries and dates with and without the gap, controlling for age groups, prior enrolment growth and country trends. [Starting material](../four-tests/03/inputs/source.csv.gz)

## 2. Secondary continuation

After a pause, how much of the upper-secondary rebound comes from entry, repetition and staying on? Rebuild each grade roll at earlier continuation rates and check the residual against country tables. [Starting material](../progression-dec30/cohorts/cohort_grades.csv)

## 3. Teachers and pupils

When participation stalls, do schools hire teachers before pupils arrive or catch up afterward? Compare staffing and pupil counts around the first pause with similar systems still expanding, checking both earlier trends. [Starting material](../matrix-dec31/histories.csv)

## 4. Births and staffing

Do ministries hire in anticipation of a large entering class? Use births dated before entry, with the corrected January age convention, to predict changes in teachers before and after the children reach primary school. [Starting material](../council-dec30/birth_clock/calendar.csv)

## 5. Fertility in reverse

Do schooling gains precede lower fertility once the affected cohorts reach childbearing age? Compare both directions with age-appropriate lags. The existing national panel has total completion and fertility. A test specific to girls requires sex-specific records. [Starting material](../matrix-dec31/panel.csv.gz)

## 6. Tax capacity

Can we predict the income difference in the tax–completion relationship using trends estimated from earlier years only? Use an earlier training period and a later evaluation period with no shared outcome years. Report support first. [Starting material](../diagnostics-dec29/windows.csv.gz)

## 7. Budget allocation

When real revenue per person rises, does education gain because the budget grows or because its share rises? Decompose the two margins and test which precedes staffing and enrolment gains. [Starting material](../council-dec30/growth/input.csv)

## 8. Foreign aid

Do domestic payments and teacher numbers hold up when primary aid falls? Match on earlier staffing, budget growth and cohort size. Compare reported aid with recorded receipts using council-dec30/growth/input.csv where dates overlap. [Starting material](../council-dec30/primary_aid/national.csv)

## 9. Household substitution

When government cuts switch school levels, do families move their payments toward the affected level? Compare within the same country and year and use the earlier payment gap as a placebo. [Starting material](../spending-offsets/balanced_accounts.csv)

## 10. Job access

Does the gap in high-skilled employment between lower- and upper-secondary holders grow as the latter become more common? Use prime-age workers from the same survey source, with occupation mix and selection bounds. [Starting material](../progression-dec30/labour/occupation_panel.csv)

## 11. Paid employment

Does the cost of stopping rise through job access or through pay? Track both parts of expected employee earnings on identical country dates and check whether informal work absorbs the change. [Starting material](../progression-dec30/labour/floor_labour_windows.csv)

## 12. Credential competition

When poorer groups gain at one level, does the next level spread first among the middle quintiles? Compare quintiles within country and survey wave, allowing for starting odds and programme changes. Check disjoint dates. [Starting material](../competition-dec30/combined_windows.csv)

## 13. Structural change

Do school gains follow growth in wage jobs when the number of farm jobs actually falls? Compare those cases with wage growth alongside growing farm employment, matching on starting income and completion. [Starting material](../did-economy/econ.csv.gz)

## 14. Public services

Do electricity and vaccination coverage predict schooling jointly? Compare countries with similar initial coverage, separate common development trends and check whether the result holds on reported completion dates. [Starting material](../matrix-dec31/panel.csv.gz)

## 15. Regional learning

Can an economic model trained on one set of countries and years predict schooling or growth in different countries and later years? Hold out both dimensions, compare against simple forecasts and keep shared shocks out of training. [Starting material](../eight-studies/06/analysis.py)
