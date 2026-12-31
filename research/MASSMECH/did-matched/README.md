# Did a move out of agriculture precede school expansion?

[Workbook](MASSMECH-matched.xlsx) · [Country matches](matches.csv.gz) · [Overlap by design](coverage.csv) · [Labour timing](timing.csv.gz) · [All estimates](all_tests.csv.gz)

The comparison depends on whether we count people or look at the distribution of employment. In low-income countries there were 177 three-year periods in which the agricultural share of employment fell and the wage and salary share rose. The number of people employed in farming rose in 130 of these periods. In 41, the number in farming fell and the number in wage work rose. A change in shares can describe expansion outside agriculture while agriculture itself continues growing.

## Matching the four groups

I used the same three-year definition as the earlier comparison. GDP per person grew if it rose in constant purchasing-power units. Completion expanded if it rose at least two percentage points. The non-expanding group had zero or negative change. For gross enrolment I used a three-point threshold. Comparisons use the same starting year, with a maximum distance of 0.40 natural log units in income and ten points in completion. I chose the closest eligible period in each comparison group using squared distances scaled by those limits. The income limit allows a ratio of about 1.49 at the outer edge. The mean matched differences are much smaller.

At upper secondary, there were 12 matched sets for the four groups. The six countries in which both increased were Albania, China, Paraguay, Ecuador, Mongolia and Bhutan. The three comparison groups consisted of Colombia alone, Brazil and Ecuador, and Jordan alone. The groups can contain the same country in different years. There were no low-income sets. A narrower match yielded no sets, while permitting wider distances produced 46 sets globally, with just five countries in the smallest group. Requiring the same region or similar labour-market starting points eliminated the four-way overlap. I retained the descriptive four-group contrasts and withheld intervals for small arms.

For pairwise comparisons I used the same limits but required only the two relevant groups to be present. Among growing middle-income economies, the weighted starting completion rates were 47.08% and 47.13% for economies with and without an increase in completion. The corresponding log income levels multiplied by 100 were 905.58 and 905.29. The estimate for employment growth was −0.64 log points (−5.15 to +3.86) and for wage employment growth was −1.11 (−7.15 to +4.94). The difference in the change in the farm share was −0.09 points (−1.28 to +1.09). The low-income version had three countries in the expanding arm and four in the comparison arm. [Matched contrasts](contrasts.csv.gz)

## Which came first?

I defined a shift as a fall in the agricultural share and a rise in the wage and salary share over the same three years. I compared each country with one reporting neither change together, matching in the same calendar year on income and completion at the start of that interval. The outcome was completion growth. The difference in differences compares growth in the three years before the shift with growth in the three years after the shift interval. The preceding three years provide a separate earlier-trend check.

| Income group | Countries with shift / comparison | Before gap | During gap | After gap | Difference in differences | 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| Low | 15 / 9 | −0.10 | −0.28 | −0.07 | +0.03 | −0.46 to +0.52 |
| Middle | 77 / 55 | −0.09 | +0.04 | +0.18 | +0.28 | −0.37 to +0.92 |
| Lower middle | 34 / 22 | −0.52 | +0.35 | +0.35 | +0.87 | −0.28 to +2.02 |
| Upper middle | 38 / 32 | +0.17 | +0.06 | +0.06 | −0.11 | −0.93 to +0.71 |

The lower- and upper-middle-income comparisons use matches within each category. The pooled middle-income comparison permits matches across the two categories. The differences between the earlier growth gaps were −0.19 points for low-income countries and −0.11 for middle-income countries. Both intervals included zero. Matching on the previous changes in income and completion as well as their levels yielded +0.08 points for low-income countries and −0.06 for middle-income countries. The sample changes with the match.

Using counts instead of shares, the middle-income estimate was +0.28 (−0.25 to +0.81). The low-income estimate was −0.08 with only seven comparison countries. In the middle-income group, requiring each share to move by at least one point and comparing with shifts in the opposite direction gave +0.64 (−0.62 to +1.90).

The reverse calculation compares school expansion with flat or falling completion. In matched middle-income countries, the employment shift was already more common in the three years before expansion. It occurred in 73% of weighted periods compared with 51% for the comparison group. In the following three years the proportions were 70% and 68%. These comparisons use 129 matched sets and just eight distinct comparison countries. The interval for the change in the gap ran from −46 to +7 points. [Shift frequencies](shift_frequency.csv)

## Timing of the first observed changes

Among the 52 middle-income countries with complete upper-secondary histories for the 2001–2018 starting dates, 47 had both changes. In 33 the first three-year intervals overlapped. The labour shift came first in nine and schooling in five. With farm and wage job counts, 44 had both changes. Schooling came first in 17, the shift in three and the intervals overlapped in 24. Only eleven low-income systems had complete histories. These are first observed changes within the window. When we exclude systems already expanding or shifting at the start, just three middle-income systems show both share changes and school expansion. [Episode dates](episode_dates.csv) · [Order by definition and starting year](episodes.csv)

The evidence supports a shift in employment composition alongside education expansion. A change in sector shares is compatible with a growing number of farm workers, and wage work can occur in agriculture. The comparison cannot establish the sequence of individual workers moving into wage jobs. The timing of national changes is also sensitive to whether schooling is measured by completion or gross enrolment and to the date at which we begin observing the series.

## Reproduction and uncertainty

The panel uses the fixed WIDE income categories and the ILO employment estimates from the preceding economy analysis. The programme uses the existing econ.csv.gz, income.csv, structure.csv and observed.csv.gz inputs in the sibling did-economy directory. Run match.py, timing.py, episodes.py and export.py in that order from a working directory containing those files. The output directory is matched. The workbook includes the nearest-neighbour results and alternatives.

The same country can contribute multiple overlapping periods. The closest comparison can be used more than once. Each anchor country has equal total weight, divided across eligible periods. Country-clustered intervals account for repetition across matched sets. I withheld intervals when the smallest arm had fewer than eight distinct countries. The reported intervals are pointwise. The combined analysis has 19,769 specifications and 7,216 usable tests of changes in gaps. No test survives the combined Holm or Benjamini–Yekutieli adjustment. The comparison addresses timing and persistence. It does not identify a causal effect of labour-market change.
