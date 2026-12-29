# Who was still looking for an apprenticeship at the end of September 2024?

### Source check before scoring · Mira, household economics · 30 December 2026

Austria’s Arbeitsmarktservice (AMS) counted people seeking an apprenticeship and training places that establishments had asked it to fill. Both counts refer to the end of September 2024. They permit a comparison within the Austrian register. The two tables give us no way to restrict that comparison to people without any other option and places offered exclusively by ordinary training firms.

## Reproducing the source

Nadine Grieger and Vinka Mlakić, [*Übersicht über den Lehrstellenmarkt 2023 und aktuell*](https://www.ams.at/content/dam/download/arbeitsmarktdaten/%C3%B6sterreich/berichte-auswertungen/001_spezialthema_0924.pdf), AMS Österreich, September issue, Vienna, October 2024, six pages. To retrieve a separate copy and check its SHA256, run

```sh
curl -fLsS 'https://www.ams.at/content/dam/download/arbeitsmarktdaten/%C3%B6sterreich/berichte-auswertungen/001_spezialthema_0924.pdf' -o ams0924.pdf
printf '%s  %s\n' e4e0cb65667ed4ba13c24c346464697fc4a9d8133717e6ad20b1787bf541417c ams0924.pdf | shasum -a 256 -c -
```

Page 1 dates the comparison to month end, 30 September 2024. The [AMS Tirol September release](https://www.ams.at/regionen/tirol/news/2024/10/arbeitslosigkeit-nimmt-in-tirol-seit-einem-jahr-zu) gives the reporting date explicitly. Page 2 of the national report describes September as a usual peak for new seeker registrations. Closing the month does not imply that recruitment had ended or that a person on the register would remain without a place.

## What enters the comparison

Use the first numeric column, *Bestand* under September 2024, in [Table 1, p. 2](https://www.ams.at/content/dam/download/arbeitsmarktdaten/%C3%B6sterreich/berichte-auswertungen/001_spezialthema_0924.pdf#page=2) and [Table 2, p. 3](https://www.ams.at/content/dam/download/arbeitsmarktdaten/%C3%B6sterreich/berichte-auswertungen/001_spezialthema_0924.pdf#page=3). For Austria read the *gesamt* row, treating periods within the printed integers as thousands separators. Check each national entry against the text on p. 1 and, independently, against the sum of its Länder. Flag any discrepancy before interpreting it.

* **Table 1 counts people.** Include all ages. AMS counted a person registered for apprenticeship placement if the person had no hiring commitment (*ohne Einstellzusage*) and the requested start date had passed. Someone also seeking ordinary work counts primarily as an apprenticeship seeker. Someone still at school with a future start date falls outside this stock. An applicant without a hiring commitment could have other options, including continuing in school.
* **Table 2 counts places.** Establishments gave AMS a mandate to fill an apprenticeship or training place. The desired starting date had passed and placement was still open, without a hiring commitment. One establishment can ask AMS to find several apprentices.
* **Geography differs across the tables.** Match Burgenland, Kärnten, Niederösterreich, Oberösterreich, Salzburg, Steiermark, Tirol, Vorarlberg and Wien by name. AMS assigns each seeker to the Land of residence and each place to the training site. A person living in Niederösterreich could seek a place in Wien. A state boundary tells us little about commuting or which occupations the person would accept.

The [June 2024 AMS Kärnten glossary, printed p. 13, PDF p. 15](https://www.ams.at/content/dam/download/arbeitsmarktdaten/k%C3%A4rnten/200_mb_2024_06.pdf#page=15) gives the registration, location and availability rules. The [national AMS glossary](https://www.ams.at/arbeitsmarktdaten-und-medien/arbeitsmarkt-daten-und-arbeitsmarkt-forschung/fachbegriffe), updated 26 June 2026, explains under *Lehrstellenmarkt* that openings follow the same availability rule as other vacancies. Both September tables specify immediate availability. The 2024 glossary has SHA256 `1dc6cc912437c49ed38ff6dce1f2fa2a9ad1e10a48bfa827a9e5fd10398329d7`.

## Where the evidence ends

Exclude *Zugang*, which counts entries over the month and includes future starts. For people it also includes those with commitments. Leave out prior-year changes, the 2023 annual averages, Tables 3–5, current apprentices and contracts. The two occupational lists rank occupations separately. Absence from either short list leaves the corresponding cell unknown.

AMS could commission providers to train young people unable to secure a suitable company place. In [section 5.1(1) of its report](https://www.parlament.gv.at/dokument/XXVII/III/291/imfname_938977.pdf), the Austrian Court of Audit describes that route (*überbetriebliche Lehrausbildung*, ÜBA). A commissioned training place alone establishes no AMS vacancy listing. The September tables supply neither an exclusion rule covering all providers and special programmes nor a subtotal with which to remove them. The exclusion of subsidised employment and administrative re-registrations on p. 3 belongs to a separate 2023 measure of AMS coverage among new apprentice registrations. Applying that exclusion or coverage ratio to September’s stock would change the population without evidence.

Keep Austria and Germany separate and record the breakdown by fallback option as unavailable for Austria. Within each register ask whether the agency still had seekers and places open at the same time, retaining its date and local definitions. A pooled comparison requiring identical eligibility, employer type or fallback status fails the coverage check. With only a snapshot, reporting lags and time to arrange interviews remain possible explanations for any coexistence. These tables cannot identify a rejected match, measure the whole market or establish who created an extra place.
