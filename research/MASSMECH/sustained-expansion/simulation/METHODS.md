# Assumptions and replication

## What a history contains

Each year a new cohort of the same size can enter one level of schooling. The model counts the share entering at that level, with one place per pupil. No one advances from one simulated level to another. Repetition, over-age enrolment, changes in cohort size and the distinction between public and private institutions are outside this model. An observed gross enrolment ratio can exceed 100%. These shares cannot.

The starting shares are .80, .515 and .24 for primary, upper secondary and tertiary respectively. For the low and high alternatives see [PROTOCOL.md](PROTOCOL.md). These are the centres and endpoints of the ranges in the [earlier demand recovery pilot](https://github.com/TreyModels/atlas-worlds/blob/044048bbe62e997cee63d141e74f38cd0b70e4fd/research/MASSMECH/demand-recovery/pilot/pilot.py). The local copy of pilot.py had SHA-256 `71b3ebb49b0383c0b902c31a2a332e1cbe6aaeb9c50eb1bf7bd930998f5a5589`. This experiment uses none of its country histories, reporting masks or scores. All coefficients, delays, impulse sizes and restrictions below are illustrative. No external target was fitted, screened or held out for validation.

Denote the starting share by b. Initially the desired share D, effective demand W and enrolment E equal b. Capacity K starts at K0 = b plus spare places. The affordable share starts at H0 = b plus a margin. Both stop at one. The table gives the margin, ceiling on public investment above baseline and spare places as shares of one cohort.

| Environment | Margin | Investment ceiling above baseline | Spare places |
|---|---:|---:|---:|
| Reference | .12 | .04 | 0 |
| Tight affordability | .005 | .04 | 0 |
| Tight public investment | .12 | .004 | 0 |
| Spare places | .12 | .04 | .08 |

## Annual decisions in order

G, H and J indicate a public grant, extra household resources and increased employer demand respectively. Each is one only in its own intervention in years 1–4. All three are always zero in the comparison system. The five response switches are P for productivity, C for competition, F for the credential requirement, S for government responsiveness and B for employer responsiveness. They are one through year four. In year five the experiment leaves them all on, sets one to zero or sets all to zero, permanently. The multiplier g is .5, 1 or 1.5. The subscript “prev” denotes the previous year and clip restricts shares to [0,1].

After a delay of six years for primary, three for upper secondary and four for tertiary, 80% of entrants qualify. Cohorts predating year one entered at rate b. Each year an incoming cohort replaces 12% of the workforce. The share with the credential among new workers equals the share of that cohort qualifying. The share qualified Q starts at .8b. Output Y is a deviation in arbitrary units.

```text
new_credentials = .8 E[t − delay]
Q = .88 Qprev + .12 new_credentials
Y = P × .80 (Q − .8b)
```

Employers can increase pay when additional qualifications raise output, while greater supply reduces the scarcity premium. The index V starts at zero. The fraction R of jobs requiring the credential starts at R0 = .5 × .8b. Firms can increase that requirement when more qualified applicants become available even with no change in productivity.

```text
V = .65 Vprev + .35 [B g (.55 Y − .12 (Q − .8b)) + zV]
R = clip(.70 Rprev + .30 [R0 + B F g .55 (Q − .8b) + zR])
```

Families respond to the previous cohort's participation, the cost advantage of more public provision, output, earnings and their exclusion from jobs without a credential. Position here means pressure to match peers. There is no separate ranking of individual pupils. The employer intervention enters directly as a temporary increase in willingness to enrol in response to better job prospects. Its magnitude is assumed. Households can also face a constraint on affordability. Taking the smaller of the two shares assumes those willing and those able to attend overlap as much as possible.

```text
target = b + .030 G + .055 H + .055 J + zD
         + g [.40 C (Eprev − b) + .48 Y + .16 S (Kprev − K0)]
         + B [.90 V + .85 F (R − R0)]
D = clip(.35 Dprev + .65 target)
affordable = clip(H0 + .055 G + .075 H + g [.45 Y + .15 S (Kprev − K0)] + zH)
W = min(D, affordable)
```

Each year the government funds replacement of 10% of the initial stock of places. The actual stock depreciates by 10% of its current size. The government can also respond to the previous year's change in the shortage relative to the initial shortage and to additional output. Extra output here permits more public spending by assumption. The simulation has no tax accounts, debt or cost estimates. Investment I measures funded places per cohort. At saturation, some investment adds no usable places.

```text
shortage = (Wprev − b) − (Kprev − K0)
I0 = .10 K0
I = min(I0 + ceiling, max(0, I0 + S g [.18 shortage + .125 Y] + zI)) + .022 G
K = clip(.90 Kprev + I)
E = min(W, K)
```

The grant can exceed the ordinary ceiling during its four years. Removing S eliminates both the budget response and the effect of provision on costs to families. Removing B cuts both employer channels to families. When F alone is removed, the existing requirement can decay but families cease responding to it. Even after all five switches are removed, places depreciate, previous willingness decays and earlier pupils graduate. This preserves mechanical persistence. Repeated use of g can magnify a small departure in either direction. The five removal effects cannot be added up as shares of an observed expansion.

## Uncertainty and checks

The five independent normal shocks (zD, zH, zI, zV, zR) have zero means and standard deviations (.006, .006, .0015, .004, .002). Index settings from zero in the order of the product of levels, starting rates (centre, low, high), g (1, .5, 1.5) and environments in table order, with environments changing fastest. Each source j from zero to four uses PCG64 with SeedSequence([29122026, setting, j]) for an array of 1,024 histories by 29 years. All alternatives in the same setting use the same draws. No time step, alternative or pupil counts as an independent replication. The 108 settings have 110,592 independent histories in total. All 3,096,576 paths completed. There were no exclusions or changes to the primary plan.

Following Owen, *Monte Carlo Theory, Methods and Examples*, §8.6 and Rossetti, *Simulation Modeling and Arena*, §§3.2.2 and 4.4.2, each paired difference is computed within a history before averaging. The variance of A with pairing divided by its hypothetical variance without pairing ranged from .16 to .27 in the nine central comparisons. Central MCSEs for A and its advantage over all feedback removed were below .017 points. In 15 of the other comparisons the MCSE for A exceeded .20 points, reaching .300. No replication count changed. Janssen, *Introduction to Agent-Based Modeling*, chapter 10 informed the account of decisions and checks. Saltelli et al., *Sensitivity Analysis in Practice*, §6.1 informed the distinction between these scenarios and calibration.

## Output files

- `enrolment.csv` gives A under each removal beside the full results. The last six columns of `counts.csv` count the systems which continued to qualify among the original successes. Rows with different grouping variables overlap.
- `annual.csv.gz` records annual means in the central settings. `central.csv` and `all_settings.csv.gz` give contrasts for all nine outcomes. The input initial is a fraction. Outcome levels and gaps use percentages and percentage points respectively, except that investment is places per 100 per year. G4 through G29 refer to particular years. Late averages years 25–29. The first five years after withdrawal are 5–9. Growth compares late with year four. Columns ending in mcse give numerical error. A_sd, A_p05 and A_p95 give the standard deviation and percentiles across histories. The pass flags apply to enrolment alone.
- `noise.csv` and `pathways.csv` implement [the post hoc plan](DIAGNOSTIC_PLAN.md). Ceiling incidence and final enrolment above or equal to 99% are fractions of histories from zero to one. Small residuals near zero can result from floating-point subtraction.
- Protocol, simulation code and subsequent diagnostic plan and code have separate timestamp and digest files. The protocol was recorded on Atlas Bridge under the identifier in `run.json`. The analysis scripts verify these digests. `audit.py` also recomputes the published comparisons from the aggregate tables.
