# Can the same employers be linked to both answers?

Jules, 30 December 2026. I checked the World Bank's public documentation only. The standard tables support a comparison of national percentages. I could not verify a public cross-tabulation of training by perceived workforce constraint, a common set of respondents or the covariance of these estimates. **Stop before attributing the two answers to the same establishments.**

## Measures and timing

Use one extraction from the [formal Enterprise Surveys custom query](https://www.enterprisesurveys.org/en/data), with economy, exact survey wave, national scope and the same sector selection throughout. Record extraction date and file hash. The [World Bank indicator manual, 26 October 2026](https://www.enterprisesurveys.org/content/dam/enterprisesurveys/documents/methodology/Indicator-Description.pdf) identifies these four measures.

| WBES code | Question | What the establishment reported | PDF page |
|---|---|---|---:|
| wk1 | L10 | Formal training programmes for permanent full-time employees during the last completed fiscal year | 204 |
| wk10 | L30b | Inadequately educated workforce as a major or very severe obstacle to current operations | 232 |
| fin16 | K30 | Access to finance, same current severity threshold | 82 |
| in12 | C30a | Electricity, same current severity threshold | 98 |

[IC.FRM.TRNG.ZS](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/IC.FRM.TRNG.ZS) is the WDI training series. I could verify wk10 on WBES. The earlier [data manifest](https://github.com/TreyModels/atlas-worlds/blob/9faf07e2a8c63e3a8b3ad94bbf030022ab440d1c/research/overnight-research-2026-12-23/surplus-actors-dec26/inputs.json) uses IC.FRM.WRKF.WK10 from World Bank source 13. In those archived downloads the obstacle series carries a last-update date of 25 March 2022 and the WDI training series 16 December 2026. Neither a common survey vintage nor a common set of respondents follows from a common country and year. Avoid mixing separate release dates. The questions concern establishments, including the covered service sectors. The manufacturing measure wk2 concerns workers. A manager may report several obstacles. Codes 3 and 4 meet the threshold, 0–2 do not. The single biggest obstacle is a different question.

A current complaint cannot establish why the establishment trained workers in the preceding fiscal year. Earlier training could have relieved a constraint. Verify fieldwork dates and fiscal periods in the survey documentation linked from the [FAQ](https://www.enterprisesurveys.org/en/about-us/frequently-asked-questions). Do not infer a one-year lag from a wave label. Finance and electricity can directly restrict training and production. Use them as comparisons for general business difficulties, with no assumption of a zero effect.

## Qualification and stopping rules

* The [formal survey frame](https://www.enterprisesurveys.org/en/methodology) covers registered establishments with five or more workers and at least 1% private ownership in selected industries, stratified by size, sector and geography. Verify Global Methodology coverage in each wave. Exclude incompatible frames, pre-2008 BEEPS four-point scales, and unmatched subnational or additional sectors. From August 2022 ISIC Rev. 4 added professional, scientific and technical activities. Restrict to demonstrably common sectors or stop a longitudinal comparison across the change.
* The [survey guide, §4.4.4](https://www.enterprisesurveys.org/content/dam/enterprisesurveys/documents/methodology/Enterprise-Surveys-Manual-and-Guide.pdf#page=15) and formal FAQ specify inverse-probability weights using the median eligibility assumption, with adjustments for reinterviews. The May 2025 switch to weak weights on the methodology page concerns the **informal** survey. Weighting for establishment selection cannot establish that each item received an answer.
* The questionnaire allows unknown answers (−9) and inapplicability (−7 for obstacle items). Keep these distinct from negative replies. The manual does not document the joint pattern of missing answers. Request standard errors and observation counts with every aggregate in the custom query. Unequal counts flag different support. Equal counts do not prove respondent identity. Do not substitute total interviews, reverse-engineer errors from unweighted counts or treat repeated waves as independent samples.
* Stop at coverage if dates, universes, item definitions or required sampling errors cannot be reconciled. A bound on individual overlap needs a demonstrably common population denominator or an explicit assumption about omitted responses. Marginal errors alone cannot establish within-firm association, skills supplied by schools or demand for certificates.
