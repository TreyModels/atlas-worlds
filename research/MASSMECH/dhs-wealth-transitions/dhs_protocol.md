# DHS survey extraction rules

Freeze these rules before estimating new country contrasts. This is a retrospective check. The Philippine series has been studied before. The known Philippine 1998 missing category prompted a common screen for all waves.

## Files and coverage

Use the existing country and survey folders. A year is the start of a survey label. Keep its original period, including any second year. Use household member (PR) files. Do not substitute the women’s survey or a differently selected sample. Keep Vietnam 2005 AIS separate because its purpose and sampling may differ. For wealth use the survey-wide asset quintile HV270, or the corresponding historical WI quintile WLTHIND5 linked within the same country and survey by a unique household key. A nonunique WI key, linkage below 95% or missing wealth measure rules out that wave. Never reconstruct a quintile or a missing attainment category from another survey. No person-level outputs or join keys may be saved.

## Measures

Use positive household weights HV005 and de facto members HV103 = 1 with sex coded 1 or 2. Examine ages 25–34, then 30–39. Compare quintiles 4 and 5 with 1 and 2 using the original survey quintiles. Estimate an overall share including the middle quintile. Use the overall age group with known schooling for that share. Current assets are measured after much of this schooling. The comparison is descriptive.

Accept only HV109 codes 0 through 5. At least primary completion uses codes 2–5, at least secondary completion 4–5 and any higher participation 5. The two further shares divide the secondary numerator by the primary numerator, then the higher numerator by the secondary numerator. These are attainment ratios among adults who reached the prior threshold. They do not trace graduates through school. Check labels and flag any attainment category with fewer than 10 de facto adults ages 25–39. Omit a threshold and both ratios that rely on it if its defining category (2, 4 or 5) has fewer than 10 members in this combined adult band. The other thresholds may remain observable. Record missingness and flag ambiguities. Never recode missing responses to failure. The definition of the national school level can change even with identical recode labels.

## Precision

For each age band, require at least 85% weighted coverage of valid attainment and wealth together, plus 85% valid attainment in each wealth group. For each estimate and each wealth group require 100 observations, 20 PSUs, ten successes and ten failures. Suppress failed comparisons and record a reason. Round released sample sizes to the nearest ten. Report only safe aggregate diagnostics. Include all sampled PSUs with positive weight in variance estimation, even with zero eligible people. Use HV021, or HV001 only when PSU absent. Use HV022 if populated with multiple strata, PSUs nested and at least two PSUs per stratum. If invalid, try HV023, then region by residence, region, finally unstratified clusters. Keep the earlier Philippine survey choices (2003 HV023 and 2008 region HV024). Distinguish all fallbacks. If a PSU code legitimately repeats across regions, nest by region. If no usable clusters, omit.

Estimate each proportion as the ratio of weighted successes to eligible weight. Within each PSU sum the weighted deviations divided by the group's total weight. Subtract bottom from top PSU contributions before estimating variance. Center within strata and multiply squared sums by m/(m−1) for m PSUs in that stratum. Use a two-sided 95% t interval with total PSUs minus strata degrees of freedom. This is a with-replacement survey approximation. It preserves the covariance between groups. It does not cover errors in school classification or asset rank. No modelling of absent questions or years.
