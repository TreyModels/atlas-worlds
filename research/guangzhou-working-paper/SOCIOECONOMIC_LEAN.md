# Guangzhou's socioeconomic context in Lean

The working paper's `Admission.lean` checks seat displacement, the distinction between a fixed-size ranking and an inclusive cutoff with ties, and a score-conditioning example. The Atlas Bridge mirror also contains `GuangzhouSorting.lean`, the older real-valued two-gate benchmark. `Socioeconomic.lean` adds conditional accounting and capacity results around those models. It uses Lean 4.36.0 and its bundled libraries.

Run from this directory with the pinned toolchain on PATH.

```sh
lean Admission.lean
lean Socioeconomic.lean
```

The extension checks how the following constraints propagate through specified scenarios.

| Layer | Checked in Lean | Inputs needed for Guangzhou |
| --- | --- | --- |
| Admissions and physical assets | Graduation is bounded by seats for a single school cohort. Boarding is bounded by admissions and simultaneous usable beds. | Seat allocations, transfers, enrollment dates, bed closures, actual boarding and occupancy. A linked cohort is needed to use the graduation bound. |
| Movement across the city boundary | Paired inflows and outflows preserve the combined population with valid source counts. | Resident and hukou definitions, geographic scope, gross movement and separate births and deaths. |
| Shared transport | Student trips are bounded by the capacity left after worker and other trips on the same route and interval. | Route schedules, usable capacity, origin–destination data, time of day and travel burden. |
| School to work | If the cohort is accounted for and the only unresolved employment outcomes are in the unknown group, local employment is bounded by confirmed local jobs and confirmed jobs plus unknowns. | Linked cohort records, destinations, study and work overlap, and informal or missing employment. Define a primary outcome before aggregating. |
| Outside economy and hiring | External hires reduce the maximum number of local hires under a common vacancy ceiling. | Vacancies by occupation and period, employer demand, wages, external applicants and matching rates. |
| Public finance | Capital spending is bounded by available local funds and usable transfers after operations and other commitments. | Budget and expenditure timing, transfers and restrictions, outstanding commitments and costs to add or maintain seats and beds. |
| Municipal, provincial and national policy | For a scenario that applies eligibility rules jointly, adding a dated applicable requirement can only narrow eligibility. | Effective texts and dates, rule priority and exceptions, implementation, enforcement and take-up. |

The constraints use integer counts and explicitly supplied rules. The model leaves shadow-education effects, wealth–talent dependence, boarding effects, commuting elasticities, hiring rates and policy uptake available for calibration or sensitivity analysis. Results about causal effects or predictions require a specified behavioral model and evidence. The working paper's simulation draws provide candidate parameter ranges, and linked records would let us test the new school-to-work assumptions.

- The city bulletin provides aggregate counts by education stream as well as population, transport and employment totals. Annual admissions, enrollment and graduation are different measurements and may cover different cohorts. [Guangzhou statistical bulletin](https://www.gz.gov.cn/zwgk/sjfb/tjgb/content/post_10804075.html)
- Cross-border work and commuting are plausible model pathways, including between Guangzhou and Foshan. The development plan supplies regional scope. Flow counts and travel costs require observed data. [Greater Bay Area development plan](https://www.bayarea.gov.hk/filemanager/en/share/pdf/Outline_Development_Plan.pdf)
- Hukou, land use and local finances enter through distinct mechanisms. Eligibility, observed access and service use can be recorded separately. [World Bank and Development Research Center urbanization study](https://www.worldbank.org/en/country/china/publication/urban-china-toward-efficient-inclusive-sustainable-urbanization)
