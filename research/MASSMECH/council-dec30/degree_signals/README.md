# Would the name of the university change who gets an interview?

An employer sees two CVs. One applicant has a bachelor's degree and the other has a master's. Everything else on the applications matches, including the salary they would earn. Suppose the first applicant graduated from a highly ranked university and the second from an average one. Which CV scores higher?

In seven of nine country samples, the published score for a master's exceeded that for a bachelor's when the universities had the same standing. In four of the seven, the university advantage was large enough to put the bachelor's first in the study's model. In Spain and the UK, the bachelor's already scored higher before the university changed.

## How much did each feature count?

The first two columns of numbers give differences in the study's rating points. The last column subtracts the degree difference from the university difference. A positive number puts the bachelor's from the higher ranked university first. These are comparisons of average model scores for hypothetical CVs.

| Sample | Master's over bachelor's | Higher over average rank | Combined difference |
|---|---:|---:|---:|
| France | 9.5 | 9.9 | +0.4 |
| Italy | 6.7 | 9.6 | +2.9 |
| Netherlands | 5.3 | 8.3 | +3.0 |
| Sweden | 1.8 | 8.0 | +6.2 |
| Czech Republic | 10.6 | 10.1 | −0.5 |
| Germany | 15.9 | 7.4 | −8.5 |
| Poland | 17.4 | 9.8 | −7.6 |
| Spain | −7.4 | 6.0 | +13.4 |
| United Kingdom | −7.8 | 8.3 | +16.1 |

University reputation could therefore change the predicted order of applicants who held different degrees. In France the difference was slight. After allowing for rounding, an interaction that lowered the first applicant's relative score by just 0.2 points could bring the two scores to a tie. In Germany it would take at least 8.3 points in the other direction. Employers who require a master's for a particular post can exclude both a highly rated and a poorly rated bachelor's before comparing applicants. The exercise does not establish how common such rules were or whether they changed.

## Where the comparison comes from

[Humburg, van der Velden and Verhagen, *The Employability of Higher Education Graduates. The Employer's Perspective* (European Commission, 2013)](https://cris.maastrichtuniversity.nl/ws/portalfiles/portal/237546242/2013_Humburg_Van_der_Velden_Verhagen_Employability_final.pdf) reported a survey conducted in April–June 2012. The 903 online panel members had experience recruiting graduates. In each of ten choices, a respondent could invite one of three applicants to interview or decline all three. The researchers varied degree, university and other features at random. The occupations and respondent selection differed across samples. See pp. 13–18, 124–126 and [the sample and design check](DESIGN.md).

This is a secondary calculation from the printed labels in Figures 3.5 and 3.10 (pp. 33 and 38). Both concern the same interview task. The authors estimated a value for each feature level for each respondent. For each feature they subtracted that person's lowest value. They then scaled all values together to sum to 700 for that person. Subtracting two values for the same feature removes the arbitrary starting point. The common scale lets us add the two differences under the authors' model (pp. 26, 40, 122–124). When employers value the combination differently from the sum, the predicted ordering can change.

The report describes a common unweighted sample and supplies no separate respondent counts for the two figures. The calculation assumes that both use the same respondents in each country. It would be invalid if the figures used different samples or scales. Each label is rounded to a tenth. This leaves up to 0.2 points of rounding uncertainty for the combined contrast. No ordering hinges on rounding. The authors flag Sweden's initial degree contrast as statistically inconclusive (p. 33, note 10). The joint sampling uncertainty of the combined differences is unavailable. Spain was changing its degree system. The plotted Spanish average-university bar also appears taller than its printed label. We retain the printed label as specified. The baseline preference there comes entirely from the separate degree figure.

These averages cannot tell us how many people would switch choices or whether either candidate would get the job. The CVs leave actual skills unobserved. Employers may expect a candidate from one university to be better prepared. The exercise cannot separate such expectations from a preference for status.

## Reproduce the calculation

The [frozen rule](PLAN.md) followed inspection of the report and preceded the arithmetic. Atlas Bridge recorded it as 8ab1b9bb-f0a8-44b2-9d0a-f2b04de6f180, SHA-256 afc74264bf03cd31798f3ba9c76f25dff4b3462d7c8b545219a977c64147fd4e. Two readers transcribed the labels independently and agreed on all 36 values. The original PDF stays with its publisher.

Run `python3 -B compare.py` in this directory to reproduce `contrasts.csv` from `labels.csv`. D denotes the degree difference, P the university difference and C their combined result. The endpoints cover rounding only. The margin is the shortest distance from that range to zero. To check the numbers against the PDF linked above, run `python3 -B check_pdf.py /path/to/report.pdf` with PyMuPDF (tested with 1.28.2). This checks the file hash, country axes and printed values on PDF pages 40 and 45.
