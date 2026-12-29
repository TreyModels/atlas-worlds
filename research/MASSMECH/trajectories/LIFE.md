# How long did the earlier direction last?

[Life table](results/life.csv) · [System histories](results/life_cases.csv) · [Protocol](PLAN.md)

I classified each system by the change in its gross enrolment ratio between 2002 and 2005. A gain of at least three percentage points counted as growth. A loss of at least three points counted as decline. I grouped smaller changes together. To enter the comparison, a system also needed a positive ratio and positive income per resident in 2006. Each eligible system contributes once at each level, regardless of whether a match was available.

I compared 2006 with 2009, then 2009 with 2012, continuing every three years to 2024. For a system that had grown in 2002–05, either a pause or a fall could end its run. The table records which happened first. For instance, a drop in 2006–09 followed by renewed growth in 2009–12 still counts as a first drop. The three-year intervals share an endpoint. They can miss reversals within a period.

## Reading the table

* Each row gives a level, earlier direction, sample and end year. The main sample includes everyone eligible in 2006. The complete sample requires all six later endpoints, including observations after a first change.
* Of the systems still following their earlier direction (entering), some lacked the next ratio (censored). They leave at the start of that interval. Those with the next observation constitute the risk count. No system re-enters after a gap.
* In each interval, divide the number first moving to a particular alternative by the risk count. Multiply by the estimated share still following the original direction at the previous endpoint. Adding these contributions gives the cumulative probability of that first change. Multiply the preceding remaining share by the fraction staying in the risk group to update it. The three probabilities sum to one where estimable.
* For an earlier direction of up, prob_up gives the estimated fraction still growing in every interval. The other two probabilities give the cumulative incidence of a first pause or first decline. Read the other starting directions the same way. No exit into the original direction is possible. Unsupported marks a row where there was no cohort or no one could be observed while risk remained.
* Each known count divided by the original number of systems gives a lower bound. Assigning every system censored so far to that same outcome gives an upper bound. These marginal bounds describe what the missing histories could change. Their upper endpoints cannot all occur together.

The main estimates assume that, within each level and earlier direction, systems lost before an interval would have had the same chances as those still observed. Reporting gaps may coincide with disruption. The complete sample also selects systems on their later reporting history. The bounds require neither assumption. Run `python3 -B life.py` to regenerate both files.

## Where did systems go after a pause?

The systems below had changed by less than three points in either direction in 2002–05. Some first moved down, some first moved up, and others continued to show small changes. For example, I could observe the first move up in 27 of 42 upper-secondary systems. Ten histories ended before I could establish their first move. Counting none of those ten as moving up first gives 27/42. Counting all ten gives 37/42.

| Level | Systems | First up | First down | Stayed flat | Lost before a move | Bounds on first up by 2024 |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 74 | 19 | 25 | 13 | 17 | 25.7–48.6% |
| Lower secondary | 47 | 25 | 8 | 7 | 7 | 53.2–68.1% |
| Upper secondary | 42 | 27 | 4 | 1 | 10 | 64.3–88.1% |
| Tertiary | 39 | 21 | 2 | 2 | 14 | 53.8–89.7% |

Even assigning all interrupted histories to growth leaves primary below half. At the other levels the observed first moves up alone exceed half of the starting group. Membership and starting enrolment differ among levels. A system that moved down first may also have grown later.

Among systems that had grown in 2002–05, 21 primary, 28 lower-secondary, 24 upper-secondary and 29 tertiary systems reported every required endpoint. Only Chile at tertiary level gained at least three points in every three-year interval from 2006 to 2024. A system could gain considerably across 18 years with one or more slow periods. A falling gross ratio could also accompany rising pupil numbers.
