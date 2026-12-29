# Could a family register a birth for free and still have to buy the certificate?

In [Uganda’s profile](https://data.unicef.org/crvs/uganda/), a family could register a birth for free. To obtain the certificate, the family had to apply and pay. The form named education as a use for the certificate. It left open when a school would ask for one and whether a family could present another document.

[UNICEF’s 2017 directory](https://data.unicef.org/resources/snapshot-civil-registration-sub-saharan-africa/) linked to 46 national profiles. Thirty-seven listed education as a use requiring a birth certificate without limiting the requirement to particular institutions. In 28 of those profiles, timely registration was free under the comparison rule. I checked what the family would have to pay to obtain the document.

| How the profile described the certificate | Profiles | Examples |
|---|---:|---|
| The ordinary application required payment | 1 | [Uganda](https://data.unicef.org/crvs/uganda/) |
| A fee was listed, with no clear statement about the first copy | 6 | [Comoros](https://data.unicef.org/crvs/comoros/), [Côte d’Ivoire](https://data.unicef.org/crvs/cote-divoire/), [Kenya](https://data.unicef.org/crvs/kenya/), [Malawi](https://data.unicef.org/crvs/malawi/), [Mauritania](https://data.unicef.org/crvs/mauritania/) and [Mozambique](https://data.unicef.org/crvs/mozambique/) |
| The first certificate was free or the form reported no certificate fee | 21 | [Angola](https://data.unicef.org/crvs/angola/) and [Madagascar](https://data.unicef.org/crvs/madagascar/) distinguished later copies |

**No profile in this comparison established both a charge for the initial certificate and a requirement to produce it at school entry.** Only two of the 28 specifically named school enrolment. Mauritania reported a certificate fee without specifying the first copy. [South Africa](https://data.unicef.org/crvs/south-africa/) listed no fee. Both readers interpreted South Africa’s further reference to matriculation in the light of [the education department’s use of the term for leaving examinations](https://www.education.gov.za/Portals/0/Documents/Publications/Thuto%20160.pdf#page=2). That decision has no bearing on the entry count.

School staff might have accepted other evidence. For all 46 profiles the availability of a free substitute for the same educational use remained unknown. Even when an initial certificate was free, a late declaration, a replacement or a trip to the registry could have cost a family money. The documents describe rules. They provide no count of admissions, refusals or payments. A separate [coverage check](../legibility/README.md) explains why the national birth registration series cannot resolve these questions.

## Cases outside the comparison

The [Democratic Republic of the Congo](https://data.unicef.org/crvs/democratic-republic-congo/) specified that some schools and universities requested proof. Four profiles omitted education from a visible list or disclaimed a general requirement. Four more left the use uncertain. [Chad](https://data.unicef.org/crvs/chad/), for instance, listed education under the production of vital statistics. The field for required uses was missing.

Among the 37 profiles listing education, seven charged for timely registration. [Togo](https://data.unicef.org/crvs/togo/) included the initial certificate in that charge. The remaining two, [Burundi](https://data.unicef.org/crvs/burundi/) and [Equatorial Guinea](https://data.unicef.org/crvs/equatorial-guinea/), described extra costs for births abroad. Counting only the ordinary domestic route in those two profiles would expand the comparison to 30 and the unspecified fees to eight. Uganda would still supply the sole explicit example. For this distinction I counted explicit extra charges for recording births abroad. The reference to possible administrative expenses in Mozambique did not specify such a charge.

## Source quality and verification

Two AI readers independently coded the birth sections of all 46 profiles after the [plan](PLAN.md) was fixed. Both had access to the same source and definitions. They agreed on 42 of 46 registration charges, 45 of 46 late penalties and all certificate categories, including one they both left unknown. I checked the [five disagreements](decisions.csv) against the profiles. Both readers found the Equatorial Guinea table through indexed UNICEF text after direct retrieval failed. [Rowan’s readings](reader1.csv) and [Mira’s readings](reader2.csv) retain timing, exceptions and unresolved entries. See [agreement](agreement.csv), [classifications and country links](profiles.csv) and [all counts and names](summary.txt).

[Somalia](https://data.unicef.org/crvs/somalia/) and [Sudan](https://data.unicef.org/crvs/sudan/) had identical text in all 20 birth fields, including laws and authorities. Those are two entries in the directory. The attribution to each country needs independent verification. Excluding both as a source check leaves 26 profiles in the comparison, with 19 reporting no initial fee, six unspecified charges and the same Uganda finding.

UNICEF compiled the country information in 2016–17 and the linked pages may have changed since then. This review classifies the published descriptions available to the readers and makes no determination about present law. Source [UNICEF Data](https://data.unicef.org/resources/snapshot-civil-registration-sub-saharan-africa/), [CC BY-NC 3.0 IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/) where applicable. The classifications, summaries and selection rules are our own. See the [directory check before coding](INVENTORY.md) for retrieval limits. No endorsement by UNICEF is implied.

In this directory, run `python3 -B score.py > summary.txt` and then `python3 -B independent.py` with Python 3.10. These commands repeat the tabulation and the [independent arithmetic check](check.txt) using both original coding files. For the judgements, consult the linked forms. The scripts do not reconstruct earlier versions of the pages.
