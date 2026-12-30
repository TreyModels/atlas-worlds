# Upper secondary growth during population decline

Use population_windows.csv from the population study. Run inspect_cases.py then review.py. The 46 windows use the prior selection: survey, disjoint, upper, positive earlier lower completion and positive enrolment in both periods, non-growing upper-secondary-age population later. Dates in the summary tables refer to the later interval. The original 17 have a nonpositive fixed-transition projection. The 29 others had positive projections, which need not cover the full observed increase. Windows can overlap. Sums are only descriptive sums of changes, not counts of distinct students.

The baseline projection is initial enrolment times the ratio of official age populations times the ratio of lower completion rates, minus initial enrolment. The gap in percentage points is the end completion rate needed to keep projected enrolment flat minus the measured end rate. model_expected uses UIS CR.MOD.2 at the original dates. expected_lag4 uses modelled completion four years later to approximate the timing of completion, with other shifts in audit.csv. Missing endpoints are left blank. The proxy assumes the relevant cohorts move together, a fixed transition rate and fixed time enrolled. Its residual combines departures from these assumptions with measurement error.

The programme and sector decompositions multiply UIS upper enrolment by the recorded vocational and private shares at each endpoint. General and public are complements. These decompositions overlap. NERT.3.CP and NART.3 measure participation at any level among upper-secondary-age youth, in enrolment and household attendance respectively. Multiply by official age populations to estimate counts. Theoretical duration does not capture actual time enrolled. Teacher counts cover available official observations.

Thailand 2013–16 is flagged as conflicting with national Table 7.6. The national change is shown separately. Turkey's year labels follow school year ending. Open high school counts increased from 1,395,621 to 1,452,331 between 2017/18 and 2020/21. This accounts for 56,710 of the 629,175 increase.

Sources
- https://backoffice.onec.go.th/uploads/Book/1676-file.pdf Table 7.6
- https://sgb.meb.gov.tr/yayinlarimiz/yayin/131 open high schools
- https://sgb.meb.gov.tr/meb_iys_dosyalar/2025_03/19143714_meb_istatistikleri_orgun_egitim_2023_2024.pdf total enrolment
- https://repositori.kemendikdasmen.go.id/21578/1/Pengaplikasian%20Pola%20Multi%20Entry-MultiExitb.pdf Indonesia vocational schools
- https://www.uis.unesco.org/sites/default/files/medias/fichiers/2026/05/UIS_Glossary_Education%20Metadata_0.pdf total net enrolment
