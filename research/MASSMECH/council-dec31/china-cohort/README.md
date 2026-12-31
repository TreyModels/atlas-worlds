# Did the same junior-secondary students move into senior secondary?

This owner-run script compares the same children across the 2020 and 2022 China Family Panel Studies. The earlier Guangzhou calibration tabulated two separate groups aged 16–18. This script follows the 2020 cohort and distinguishes movement into ordinary senior high, vocational schooling and further study from remaining in junior secondary or leaving school.

## Run locally

Use only the licence holder's local copy of the data. No agent should run the script against CFPS microdata. The script needs Python 3.10 or later with pandas and NumPy. Point it to an extracted folder with one version of each of the six files below. The output path must be a new JSON file.

    python transition.py --owner-run --data /path/to/CFPS --output transition_2020_22.json

The synthetic check uses no real inputs.

    python test_synthetic.py

## Inputs and classification

The file prefixes are cfps2020person, cfps2020childproxy, cfps2020famconf, cfps2020famecon, cfps2022person and cfps2022childproxy. All files are Stata files. No raw records or identifiers are written. Conflicting person or household keys terminate the run. The join uses the stable person identifier, with a separate link from the 2020 family roster to household finances.

The questionnaire fields follow research/guangzhou-v1.2/cfps/cfps_calibration.py and research/guangzhou-v2/docking/yang_src/sup/data_processing_submission.py. In person and child-proxy files the script uses age, gender, cfps2020sch or cfps2022sch, school attendance qc1 or wc1, and high-school type qs5 or ws5. It prefers a valid person value before a proxy value, except for tutoring. The baseline requires age 13–15, attending and school stage 3. The script uses the established stage mapping of 3 for junior secondary, 4 for senior secondary and 5–8 for higher education. Confirm the value labels for the local releases before relying on this mapping. The high-school type mapping uses 1 for ordinary high school and 3–6 for vocational or technical routes. A student still in school with a missing or other high-school type can count as having progressed without being classified in either named track.

The baseline further uses rswt_natcs20n, urban20, kr425, and tutoring indicators wt1, wt2, wt3 and wt8, with pt counterparts where available. The 2020 family roster links pid to fid20. The family economic file supplies fincome1 and familysize20. Net income per person is household net income divided by family size. The higher-income indicator compares each child to the baseline weighted median among children with valid income. Baseline family size does not measure fertility.

For academic tutoring, a positive subject, competition or home-tutor response takes precedence. A negative requires either a reported absence of tutoring or negative responses to all three items. Other incomplete responses remain missing. The rank contrast compares the top quarter to the remaining reported rank groups. Schools without published rank are excluded from that comparison.

## Interpreting the output

The positive 2020 person cross-sectional weight defines the baseline cohort. No claim is made that this is a two-wave longitudinal weight. The linked outcome uses all baseline children. The observed outcome requires a link, an age increase of one to three years, consistent sex if known, and classifiable schooling in 2022. An unmatched person is never assigned to the out-of-school group. The advanced indicator records current senior-secondary or higher attendance. It cannot measure whether a child previously completed the level and left education. The separate in-school measure uses any known attendance status after basic consistency checks.

The contrasts give the two weighted rates for each binary characteristic. For older, one is age 14–15 and zero is 13. For sex and urban, the codes are those of the original files. For the other fields, one means above the median, reported tutoring or top-quarter rank. The age-standardized differences compare the two groups using the same distribution of baseline ages 13, 14 and 15. Gap estimates are in percentage points, with group one minus group zero. The comparison does not adjust away selection into tutoring or attrition. The output contains descriptive rates, with no design-based errors or causal claims.

The script rounds counts to the nearest ten and rates to three decimals. It suppresses binary cells with fewer than 30 observations on either side, small missing categories and some related track breakdowns. The age-standardized comparisons also need at least 30 students per age and group. A null is a suppressed or unavailable statistic. Review any output against the applicable data-use agreement before sharing. No microdata were used to test the script.
