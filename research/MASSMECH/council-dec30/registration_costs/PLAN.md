# Can registration be free when the certificate costs money?

Retrospective comparison. The council has seen the directory and some of the forms. This plan precedes systematic coding. The question concerns the rules that UNICEF reported for families seeking proof of a child's birth. A fee on the first certificate, in a setting where the family can register the birth on time for free and education is a stated reason to require proof, would defeat an inference that free registration removes this direct charge.

Use the 46 linked profiles from UNICEF's [2017 civil registration directory](https://data.unicef.org/resources/snapshot-civil-registration-sub-saharan-africa/). Retain every page in directory order. A failed page is an unknown. Record the source link and field location. The publication describes the 2016–17 compilation. Record changes mentioned by later pages. Treat the rules as described in the linked profiles. No inference to current laws. Do not collect individual records or archive the pages in the release.

## Evidence for each country

Two readers independently review the birth sections before seeing each other's answers. Use the English country pages, trying both listed and short URLs. Record one row per profile. Name the relevant fields and paraphrase the specific reason for unusual codes. Keep numbers in local currencies if present. No pooling of amounts. Use the registration and certificate fields, deadline, issuance procedures and stated uses. Ignore marriage and death sections.

* Access. Use read, partial, or missing. Mark unverified cells unknown.
* Educational use. Use listed for an explicit education or school entry in the field listing uses requiring a birth certificate, omitted for a visible complete list that does not mention education, conditional for a qualified or selective requirement and unknown otherwise. Omission cannot establish the absence of a requirement. A school enrolment requirement, a test registration rule and a general mention of education are distinct. Retain the stated scope in notes.
* Timely registration. Use free for an explicit no charge for an ordinary timely registration, charged if a charge applies, mixed for differences by place, group or channel, unknown for unclear descriptions. Exclude late fees. Do not assume that an optional hospital fee is a statutory charge.
* Certificate. Use first_charge for a fee explicitly due on the first ordinary certificate, general_charge for a reported certificate fee where the rule for a first copy is unstated, free for an explicit no fee or free first certificate with subsequent copies charged, mixed for differences by group or issuing authority or unresolved contradictions, unknown for an incomplete description. Record late penalties, replacement fees, timing limits and exemptions separately in notes. An optional short form or alternative free proof may change what the family needs to pay.
* Record later registration charges or penalties separately as yes, no, conditional or unknown.

## Adjudication and stop

Report agreement counts per field and retain both readings. Revisit disagreements against the profile and explain decisions in a separate ledger. Preserve unknown when unresolved. Count confirmed cases with listed education, free registration and first_charge. Report general_charge separately, as a broader measure of stated charges. Provide all denominators, country names, missing cases and the list of cases with a free first certificate. Keep conditional or mixed cases separate. No claim of a necessary cost if a free document satisfies the stated requirement. No tests against chance. This is a review of a defined collection of rules. It cannot tell us whether a family paid a fee, whether a principal enforced a rule or whether a child went to school. Stop after the 46 profiles.

## Reader instructions

Use directory.csv, SHA256 bcfbcb607a2074511bf0fac417bb410ad7fede57ce31f9154778a329b37714f7. Use the short route first and retry the listed route when the short route is incomplete. Preserve the names and ordering used by the directory. Retain the full 46-country denominator. Count agreement for each categorical field both over the full frame and where both readers gave an answer other than unknown. Resolve against the text even where the readers agree if the field is suspect. Do not impute an obligation or a fee.

Write UTF-8 CSV with this exact header and one row per country. The URL should identify the page used. The notes column should give a short original paraphrase for exceptions, amounts, restrictions, alternatives and uncertainties. Never reproduce blocks of page text. The field labels in this plan apply to the birth table only.

```
directory_name,url,access,education,scope,registration,certificate,late,substitute,notes
```

* access = read, partial, missing. Use read if the relevant fields were accessible, even if the source is ambiguous.
* education = listed, omitted, conditional, unknown. A restriction to specified examinations or stages alone is recorded under scope. Use conditional for a requirement explicitly qualified in practice, restricted to certain people or subject to exceptions.
* scope = general, enrolment, exams, both, other, unknown. An unqualified reference to education is general. Use both for enrolment and examinations. Use unknown if the education use is omitted or cannot be seen.
* registration = free, charged, mixed, unknown.
* certificate = first_charge, general_charge, free, mixed, unknown. A fee in the certificate field alone is general_charge. Use first_charge only for explicit evidence that the ordinary initial issue costs money. A no-fee first copy followed by a charge for duplicates is free.
* late = yes, no, conditional, unknown. A single definite late fee or penalty counts as yes even if its amount varies. Use conditional if payment or penalty depends on an additional condition.
* substitute = accepted, ruled_out, unknown. This requires explicit evidence on acceptance of alternative cost-free proof for the same educational use. Silence is unknown even where the form says that a certificate is required.

Consult the procedures and notes for contradictions. A deadline after which registration attracts a fee is a late charge. If there is no evidence that the higher price applies to ordinary timely issuance, keep it out of initial costs. Separate uncertainty in the form from incomplete retrieval.
