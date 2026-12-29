# Why were young people still seeking apprenticeships when places stood empty?

At the end of September 2024, providers in Germany had 69,405 registered apprenticeship places still open. The employment service listed 31,152 applicants who had yet to find a place or an alternative. Another 39,234 continued to look despite having an alternative. Counting those applicants changed the national balance from 38,253 more places than applicants to 981 more applicants than places.

In Austria, 9,751 people without a hiring commitment were available to start, against 9,349 vacancies available immediately. The Austrian tables do not distinguish applicants who had another option. The two agencies cover different groups. We examined each country separately.

## Could applicants and openings simply be in different states?

All 16 German states and all nine Austrian states had applicants and vacancies at the same time. Consider Vienna. There were 4,401 applicants and 840 places. Even if no one crossed a state boundary, employers could in principle have filled all 840 if every applicant could take any place in the state immediately. Distance within Vienna, the trade, starting pay, qualifications and time to arrange a contract could all matter. The registers give us the size of each group but no way to tell which people and places suited one another.

For the records assigned to a state, we calculated how many pairs would be possible under two assumptions. First allow each applicant to take any place in the country. Then allow only places in the applicant's own state. We count one applicant per opening.

| Who remained available | States with more places | States with more applicants | Pairs anywhere | Pairs within states | Reduction | Share still possible |
|---|---:|---:|---:|---:|---:|---:|
| Germany, no alternative | 14 | 2 | 30,198 | 27,885 | 2,313 | 92.3% |
| Germany, all still seeking | 6 | 10 | 69,108 | 50,754 | 18,354 | 73.4% |
| Austria, immediately available | 6 | 3 | 9,349 | 6,055 | 3,294 | 64.8% |

State boundaries alone cannot account for the coexistence of the two groups under immediate matching. The counts in the table are upper limits. We cannot rule out zero feasible pairs once we allow for other restrictions. A place still open on 30 September could fill the next day. Registration tells us little about who paid for the place or whether a subsidy led an employer to offer it.

## Accounting checks

The German figures illustrate why geography matters for the calculation itself. Among records with a state assigned, there were 69,402 vacancies and 69,108 applicants still searching, a surplus of 294 places. Germany's published totals include records without a state. The separate unassigned row lists 6 vacancies and 1,275 applicants. The national totals exceed the sums for named states by 3 and 1,278 respectively. Germany rounds each figure separately. In Austria all state totals add up exactly.

Allowing every German stock to vary by two in either direction leaves the national signs and all 16 cases of coexistence intact. Only Brandenburg could switch sides in the broader comparison, with 2,184 places and 2,187 applicants. [Rounding checks](rounding.csv) give conservative bounds by combining the extremes of the two totals separately. [An independent check](check.txt) bounds the loss more tightly using state surpluses and deficits. Neither exercise covers errors in estimated cells or incomplete registration.

## Sources and reproduction

Germany's [BIBB Table 71](https://www.bibb.de/de/192718.php) reports contracts over the year and places and applicants left at the reporting date. We used contracts only to check the arithmetic. The [BIBB report, p. 38](https://www.bibb.de/dienst/publikationen/download/19712#page=38) describes assignment by place of work and residence. [Austria's source note](AUSTRIA.md) gives the AMS definitions, dates and reference tables. Training providers can include institutions outside ordinary firms.

See [the plan](PLAN.md) for the original rules and source hashes, [Germany](germany.csv) and [Austria](austria.csv) for published counts, [states](states.csv) for each comparison and [limits](limits.csv) for both sets of residual counts. Run from this directory with Python 3.10+, openpyxl 3.1.5 and PyMuPDF 1.28.2. Keep assertions enabled.

```sh
curl -fLsS 'https://www.bibb.de/dokumente/xls/naa309/naa309_2024_tab071_1land_mzkt.xlsx' -o table71.xlsx
curl -fLsS 'https://www.ams.at/content/dam/download/arbeitsmarktdaten/%C3%B6sterreich/berichte-auswertungen/001_spezialthema_0924.pdf' -o ams0924.pdf
python3 -B match.py table71.xlsx ams0924.pdf >results.txt
python3 -B check.py table71.xlsx ams0924.pdf >check.txt
```
