# Upper secondary enrolment by programme

Rowan · 30 December 2026 · Definitions only

**General and vocational programmes should exhaust upper secondary enrolment.** The [UIS glossary, calculation and quality standards](https://databrowser.uis.unesco.org/resources/glossary/3149) divides each orientation’s enrolment by total enrolment at the same level in the same academic year. All orientations together should account for 100%. [ISCED 2011, §175 and the level 3 correspondence, p. 51](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/04/isced-2011-operational-manual-guidelines-for-classifying-national-education-programmes-and-related-qualifications-2015-en_1.pdf#page=51) specifies the two categories. Vocational orientation alone establishes neither a workplace placement nor a firm’s decision to train someone.

The [November 2026 OPRI](https://download.uis.unesco.org/bdds/202611/OPRI.zip) and [February 2026 OPRI](https://download.uis.unesco.org/bdds/202602/OPRI.zip) have identical labels in `OPRI_LABEL.csv` for all three both-sex indicators. `20070` counts enrolled upper secondary students. `GTVP.3.GPV` and `GTVP.3.V` give general and vocational percentages respectively. Multiplying each by the total and dividing by 100 gives **inferred headcounts**. The labels provide no assurance that historical mappings stayed fixed.

## Time comparability

ISCED 1997 had a third, pre-vocational category. ISCED 2011 placed most such programmes in general education. The new classification assigns programmes reviewing upper secondary content for tertiary entrance examinations to level 3. The earlier classification could place them in level 4. The [November release, §14.1, PDF p. 64](https://download.uis.unesco.org/bdds/202611/UIS-Data-Release-Background-Doc-EN-Nov-2026.pdf#page=64) dates implementation to the 2014 collection. UIS formal education surveys before 2014 and joint UNESCO–OECD–Eurostat returns in 2004–12 omitted formal adult programmes. The separate 2018 change concerns SDG 4.3.3 and short-cycle tertiary study. Start after the transition and check [country mappings](https://www.uis.unesco.org/en/methods-and-tools/isced/mapping-and-diagrams). Collection year need not equal the first affected reference year.

## Comparing growth

Use the same endpoints for both orientations. Require positive total enrolment, both reported percentages in range and a sum consistent with 100 after rounding. Leave discrepancies visible. Never infer a missing share by subtraction. Check source changes in `OPRI_METADATA.csv` and both flag fields in the release README. Both NA and NIL appear as zero. NA means inapplicable. Preserve NIL separately and flag national and UIS estimates. A log comparison requires strictly positive counts.

Show both changes in headcount, including contractions. Dividing each change by the same starting total gives additive contributions to total growth, subject to rounding. Subtracting the change in log general enrolment from the change in log vocational enrolment cancels total enrolment exactly. It measures a change in the mix and can favour a programme whose numbers fell. Neither comparison identifies switches by individual pupils, additional places or employer demand.

November archive SHA-256 `eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac`. Only labels, documentation and source metadata reviewed.
