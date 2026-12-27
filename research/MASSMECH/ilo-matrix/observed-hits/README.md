# Why the 66 observed-endpoint ILO discoveries lost significance

All 66 reproduced on precisely the original country-years under both input modes. All 66 remained positive on the expanded sample; 56 had nominal p below .05. None survived catalogue-wide adjustment on that expanded sample. This is a retrospective diagnosis of selected hits, not replication in fresh data.

| Coverage in each comparison | Median systems | Median windows | Median correlation | Hits, common Holm |
|---|---:|---:|---:|---:|
| Original published endpoints | 45 | 81 | .429 | 66 |
| Same country-years, original 20-draw procedure | 45 | 81 | .429 | 66 |
| Add eligible years in original systems only | 45 | 102 | .399 | 2 |
| Add eligible new systems to original rows, withholding extra years in the old systems | 112 | 209 | .181 | 0 |
| Add both | 112 | 230 | .175 | 0 |

Rows three and four are parallel comparisons against the original. Each re-estimates period means. For the common Holm calculation, replace the selected p-values at each step while keeping the other entries of the original 339,414-test vector fixed. An identical simple cutoff of .05/339414 gives the same hit counts in all five rows. Using all the actual imputed p-values for the original family also gives zero final hits. Applying even the more stringent .05/504572 cutoff to the original p-values leaves 58. Changing the size of the correction alone cannot explain the disappearance.

Of 7,308 added comparison-windows, 7,010 required at least one schooling endpoint to be filled and no ILO endpoint; 138 needed ILO endpoints alone, 113 needed both, and 47 had complete endpoints but their anchor became eligible only as coverage grew. These are appearances across selected comparisons; many repeat the same country, school record and date. The new systems and new years enter largely because gaps are filled. Their missing true values remain unknown.

Between-draw uncertainty matters among old countries. Holding the pooled Fisher estimate fixed but suppressing the between-draw variance and using country degrees of freedom gives nine old-system hits at the fixed cutoff instead of two. Even that optimistic counterfactual yields zero with new systems added. Averaging completed inputs into one dataset before fitting gives different estimates and understates uncertainty; it is a diagnostic only. Deleting one country at a time on the original rows put 58 of 66 above the common Bonferroni cutoff in at least one deletion. Positive estimates can be highly sensitive to sample composition even before filling a gap.

## Which hits?

44 involved overlapping sex and age counts from a single UN working-age population series distributed by ILO. 26 had population first and primary completion later; 18 had lower-secondary completion first. 16 counted employment classified by educational mismatch, including matched and total categories split by education, industry or employment status. The remaining six involved specific labour-force or employment counts. None involved tertiary schooling. The six were prime-age male labour force; female employment in mining and utilities; male intermediate-educated workers aged 25–34; male intermediate-educated workers outside the formal sector aged 25–34; male intermediate-educated workers working 49+ hours; and female intermediate-educated employees in a broad service-industry group. These overlap and do not represent 66 independent labour mechanisms.

[hits.csv](hits.csv) names every indicator, stratum and direction and gives its two original catalogue results. [steps.csv](steps.csv) gives each support contrast and correction, [windows.csv.gz](windows.csv.gz) lists membership and missing endpoint years, [deletions.csv.gz](deletions.csv.gz) lists every country omission, and [pooling.csv.gz](pooling.csv.gz) checks the contribution of between-draw uncertainty. Run diagnose.py and pooling.py with the parent matrix inputs and local results database. Rule commit aad27f44 preceded the support replays.
