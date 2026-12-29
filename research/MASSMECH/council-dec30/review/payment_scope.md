# What the SACMEQ II pupil questionnaire measures

Rowan · Institutional sociology · 30 December 2026 · Source check only

**SACMEQ asked Grade 6 pupils whether a teacher received payment for extra tuition in school subjects outside school hours.** It leaves the payer and the form and amount of payment unspecified. A pupil need not know who paid. The item gives no frequency or recall interval, site, identity of the teacher as the pupil's regular teacher, or reason for attending. Even a valid affirmative response does not establish household expenditure, parental choice, examination competition or demand for more places.

## What pupils saw

The 14 archived main-study pupil booklets below have the same structure on p. 12. Q31 asks pupils to tick all subjects in which they take extra tuition outside school hours. A tick carries code 2. The three groups are the specified language, mathematics and other subjects. No separate negative box is printed. Q32 asks everyone, with no printed skip, whether anyone pays the teacher for extra lessons outside school hours in school subjects. The pupil selects one option.

| Printed Q32 code | Meaning |
|---|---|
| 1 | Takes no extra tuition |
| 2 | Payment made |
| 3 | No payment |
| 4 | Does not know |

These are the IHSN public blank instruments, each linked to p. 12, Q31–32. This check establishes the archived wording. It cannot establish precisely how each item was translated or explained in the field.

| First subject in Q31 | System booklets |
|---|---|
| English | [Botswana](https://catalog.ihsn.org/catalog/4707/download/59342#page=12), [Kenya](https://catalog.ihsn.org/catalog/4708/download/59360#page=12), [Lesotho](https://catalog.ihsn.org/catalog/4709/download/59378#page=12), [Malawi](https://catalog.ihsn.org/catalog/4710/download/59396#page=12), [Mauritius](https://catalog.ihsn.org/catalog/4711/download/78039#page=12), [Namibia](https://catalog.ihsn.org/catalog/4713/download/59449#page=12), [Seychelles](https://catalog.ihsn.org/catalog/4714/download/59467#page=12), [South Africa](https://catalog.ihsn.org/catalog/4716/download/59503#page=12), [Swaziland](https://catalog.ihsn.org/catalog/4715/download/59485#page=12), [Uganda](https://catalog.ihsn.org/catalog/4718/download/59539#page=12), [Zambia](https://catalog.ihsn.org/catalog/4722/download/59573#page=12) |
| Portuguese | [Mozambique](https://catalog.ihsn.org/catalog/4712/download/59431#page=12) |
| Kiswahili | [Tanzania](https://catalog.ihsn.org/catalog/4717/download/59521#page=12), [Zanzibar](https://catalog.ihsn.org/catalog/4723/download/59590#page=12) |

## Which answers enter the tables

The [IHSN catalogue](https://catalog.ihsn.org/catalog/4714/related-materials) supplies an [archive of SACMEQ imputation rules](https://catalog.ihsn.org/catalog/4714/download/59480). Although listed under Seychelles, both scripts name a pooled input with all 14 system abbreviations on line 2.

1. In `IMPUTATION PQ31.SPS` and `IMPUTATION PQ32.SPS`, lines 5 and 13–15, missing subject entries become 1. The indicator `zpextany` starts at zero and changes to one if any subject has code 2. A wholly unanswered checklist is therefore indistinguishable from no participation in this indicator.
2. In `IMPUTATION PQ32.SPS`, lines 17–23, the checklist takes precedence. With a subject ticked, a denial of tuition or a missing payment answer becomes code 4. Without a subject ticked, payment answers 2, 3, 4 and missing become code 1. This removes even an affirmative payment report if no subject was ticked.
3. Lines 32–35 derive `zpextpay`. Code 1 becomes system missing, which removes classified nonparticipants from the payment denominator. Codes 2, 3 and 4 become 1 paid, 2 unpaid and 3 unknown. The derived unknown category includes both explicit uncertainty and answers reassigned in step 2.
4. PQ31 lines 21–29 label a mean by stratum as Table 8.3. PQ32 lines 41–50 label a row distribution by stratum as Table 8.3(b). The [Swaziland national report, pp. 162–163, Tables 3.15–3.16](https://catalog.ihsn.org/catalog/4715/download/59497#page=166) independently describes the payment denominator as pupils receiving extra tuition. Neither syntax excerpt sets a weight explicitly. The scripts establish intended classification, while their table numbers alone cannot certify the processing or weights of a later Table 7.10.

For a published comparison, the participation base and the conditional payment base must refer to the same pupils and weights under these rules, with unknowns retained among participants. The conditional measure gives the share reporting a payment to the teacher among Grade 6 pupils classified as taking extra tuition. For an all-pupil measure, state explicitly that both a subject tick and a reported payment are required. Assigning all unknowns among classified users to alternative payment categories would address only uncertainty inside that group. It cannot recover missed participants, answers overwritten after blank checklists, pupils outside the frame or reporting error. The scripts alone give no rate for any of those problems.

## Who was covered and when

The [SACMEQ II Swaziland report, ch. 2, pp. 28–29](https://catalog.ihsn.org/catalog/4715/download/59497#page=32) dates the main round for 12 systems to September–December 2000, with completion in Mauritius in July 2001 and Malawi in September 2002. Field teams could check pupil questionnaires overnight and seek missing information on day two. The [Malawi booklet](https://catalog.ihsn.org/catalog/4710/download/59396#page=12) carries an October 2002 document date. Use 2002 for Malawi and retain the report's month as attributed, since this document does not corroborate the exact month.

The desired population was pupils attending registered mainstream primary schools in Grade 6 in the first week of the eighth school month. The defined population varied by system. Special schools and schools below system-specific Grade 6 enrolment thresholds were excluded. Malawi also excluded private and inaccessible schools, Namibia excluded inaccessible schools, and Uganda excluded schools in areas of serious conflict. See [pp. 40, 42–43 and Table 2.3 on p. 45](https://catalog.ihsn.org/catalog/4715/download/59497#page=44). Tanzania and Zanzibar are separate reporting systems. This is a comparison of enrolled Grade 6 pupils across systems, with no observation of school-age children absent from the enrolment frame. [Page 34](https://catalog.ihsn.org/catalog/4715/download/59497#page=38) describes the sampling weights RF2 and its rescaled version pweight2. Such weights cannot undo the question-specific recodes.

## Verification

The source archive is kept outside the release. SHA-256 checksums are for original bytes, including the original line endings in the two text files. Inspect the named files with `unzip -p` and number all lines, including blanks. No SPSS syntax was run, no pupil records accessed and no participation estimates calculated.

| File | SHA-256 |
|---|---|
| `2b05_Imputation_Rules.zip` | `61ee28abe674cfec84ca3ad56345369a713a078b7bbef915c1afe787fbbda8fa` |
| `IMPUTATION PQ31.SPS` | `cae1f54277ef1da978c862ddbde31b069e718baadcf12a371d0848e26d483349` |
| `IMPUTATION PQ32.SPS` | `644a5738eb42704f6480a3f9b28246fba0c26afc65d1826de81d63adc994806d` |
