# What changed after the lotteries?

A pupil with a school place on paper could still need help getting through the door. The [Ghana report](https://www.3ieimpact.org/sites/default/files/2019-01/3ie%20Impact%20evaluation%20report%2042_0.pdf#page=13) gave winners through the second term of 2009/10 to use the award. Staff called the winners and informed head teachers about their late arrival. The 75% and 20% figures on printed page 9 refer to enrolment during 2008/09. I could verify neither a guarantee of equally available places nor the denominator for that year's comparison. The [later follow-up](https://www.3ieimpact.org/sites/default/files/2019-01/3ie%20Impact%20evaluation%20report%2042_0.pdf#page=47) gives separate counts for the survey and for ever having enrolled. The latter cover 1,000 female and 980 male respondents.

For Bogotá, [Table 3](https://eml.berkeley.edu/~saez/course131/angristetalAER02.pdf#page=8) allows a comparison at a common date. Among those surveyed in 1998, the estimated differences associated with winning the 1995 lottery were 15.3 percentage points for attending a private school and 0.7 points for attending any school. Switching providers could produce that pattern. The smaller estimate has a standard error of 2.0 percentage points. The survey leaves room for some additional attendance, and it does not tell us which particular pupils would have switched. The 5.7-point difference for starting sixth grade in a private school concerns a different date.

## Independent source check

Use the files GH16 and CO02 from the [source register](../offers_trials/sources.csv). With PyMuPDF 1.28.2 installed, run the following in this directory.

    python3 -B check_trial_sources.py /path/to/GH16.pdf /path/to/CO02.pdf

The script checks the two file hashes and reads the Ghana annual percentages on printed p. 9, enrolment cells and respondent counts from Table F2, and the Colombian Table 3 entries used in the audit. It uses the PDF text layer. In the supplied Colombian PDF a control character stands for a minus sign. The manual checks of timing, allocation, response and school procedures remain necessary. A successful replay confirms the transcription only.
