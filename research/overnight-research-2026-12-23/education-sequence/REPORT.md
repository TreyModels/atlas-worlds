# How educational expansion overlaps across levels

The historical question has two parts. In the nineteenth century, governments and local communities built primary systems, and expansion accelerated internationally after World War II. In the US, high school enrolment increased from 18% to 71% between 1910 and 1940. These historical figures come from different measures and should not be spliced into the modern series. [Meyer, Ramirez and Soysal](https://eric.ed.gov/?id=EJ455101), [Goldin and Katz](https://www.nber.org/papers/w10075).

## Comparison

The UNESCO Institute for Statistics series via Our World in Data cover 1970–2025 with uneven reporting. Primary, lower and upper secondary use net enrolment at the intended level, separately for girls and boys. For school, 50% is a majority milestone and 90% a near-universal benchmark. Neither measures completion or attendance. For tertiary, the gross enrolment ratio includes students of all ages. The 15% and 50% thresholds are illustrative counterparts to [Trow's stages](https://eric.ed.gov/?id=ED091983), not literal cohort participation. Tertiary includes education beyond universities.

The first crossing requires two successive recorded values at or above the benchmark no more than three years apart. The interval is the last below-threshold year to the first qualifying year. A gap over five years is flagged separately. Already-high first observations are left-censored. Unresolved includes no qualifying crossing and inadequate follow-up. This rule does not guarantee permanent attainment. The ordering comparison requires both intervals to be observed and nonoverlapping. The results describe national series, not the progression of the same birth cohort. Source links and hashes are in sources.json.

## Results

Across girls' series, primary reached 50% before lower secondary in all ten countries with jointly observed crossings, and lower secondary reached 50% before upper secondary in all five observable cases. The order differs when the earlier level must reach 90%. In eight of ten countries, lower secondary reached 50% before primary reached 90%. In ten of eleven, upper secondary reached 50% before lower secondary reached 90%. At an 80% benchmark for lower secondary, six of twelve had upper secondary first, four had lower secondary first and two overlapped. These are selected cases. The series start too late to date many transitions, and the samples change with thresholds.

The 2019 snapshot gives broader coverage with both measures in the same year. Among 91 countries with girls' lower secondary net enrolment at least 50%, 19 had primary below 90%. Among 94 with upper secondary at least 50%, 28 had lower secondary below 90%. The corresponding counts for boys were 21 of 90 and 26 of 90. The snapshot measures coexistence and cannot determine historical order.

Morocco's girls reached primary 50% in 1993–94, lower secondary 50% in 1999–2000, primary 90% in 2009–10, upper secondary 50% and tertiary 15% in 2010–11, lower secondary 90% in 2021–22 and tertiary 50% in 2022–23. Cambodia's girls reached primary 90% in 2000–03, lower secondary 50% in 2005–06 and upper secondary 50% in 2020–21. Tanzania's girls reached primary 90% in 2005–06 and lower secondary 50% in 2022–23. See milestones.csv and summary.json.

## Reproduction

Download the four UNESCO chart archives from sources.json, extracting the primary CSV and metadata as primary_net.csv and primary_net.json here. Keep the existing lower_secondary_net_enrolment, upper_secondary_net_enrolment and tertiary_gross_enrolment folders under the second argument. Run python3 sequence.py /path/to/archived/meta.json /path/to/education/extract. The metadata defines the same nonaggregate economies as the previous matrix. Source revisions may change the results. No regression was refit.
