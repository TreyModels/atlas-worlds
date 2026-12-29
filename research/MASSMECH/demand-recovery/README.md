# What would we need to observe to tell who pushed for more schooling?

## MASSMECH · Educational demand · 29 December 2026

Suppose more families wanted their children to finish secondary school. The government hired teachers and built classrooms. Now suppose the government acted first. With a place at a nearby school, more families could afford to keep a child in school. In either case the number of pupils went up. Could an observer tell which change came first?

The observer knew when the second period began. It could see changes in enrolment, the share of pupils in private institutions, government spending, relative pay and income. When I limited the choice to families and government, the observer could usually distinguish the two in simulated histories. When it had to choose among seven explanations operating together, it seldom recovered both the initial and the later push.

The exercise concerns a new expansion in an existing system. It gives no estimate of how many families in a particular country wanted a place, how many places governments intended to provide or what originally brought mass schooling into being.

## What the observer could see

I used actual income changes, regions and patterns of reporting in 187 systems from 1998 through 2024. The other four series were simulated. Each simulated history covers the entire panel, with a common source of pressure across systems in each period. The model treats levels separately. The earlier period covers 1999–2011 and the later one 2012–24.

Families can want better skills, a better position in a queue for work or the qualification needed to enter the queue at all. Employers may need more productive workers or find it cheaper to screen applicants by diploma. Governments may value a more capable administration and a larger fiscal base. The model combines the state's interests in one decision to support schooling. It cannot recover those interests individually.

The seven alternatives give extra weight to family demand, government provision, employers' demand for skills, rising hiring requirements, regional imitation, general development or feedback among families, firms and government. The last case represents one version of the surplus motor. I chose equations for the response of spending, pay and enrolment to these pressures. Those choices give the observer its clues.

## The original experiment

The [advance plan](pilot/PROTOCOL.md) called for 1,176 training histories and 3,136 new test histories. It crossed seven initial sources of pressure with seven later ones. When I let all seven operate together, I gave 75% of the weight to a common mixture and 25% to the particular pressure the observer had to identify. This is a deliberately difficult test. The percentages are assumptions about how to run the experiment.

| School level | Both periods right with distinct pushes | Both right with mixed pushes | Both right with mixed pushes and complete reporting |
|---|---:|---:|---:|
| Primary | 55.3% | 6.4% | 6.4% |
| Upper secondary | 63.3% | 7.1% | 6.8% |
| Tertiary | 63.6% | 6.5% | 6.7% |

An equal guess gets both periods right about 2% of the time. The predeclared test applies to each period separately. It requires 70% correct overall and at least half the histories of each kind correctly identified. The observer met both requirements in all six comparisons with distinct pushes and historical gaps. It missed them in every mixed comparison.

One confusion bears directly on the relational floor. In 448 simulated histories in which tighter hiring requirements gave upper secondary its initial push, the observer recognised 265, attributed 102 to families and 62 to employers wanting greater productivity. A family can pursue the next diploma because an employer raised the minimum. These were the cases with distinct pushes.

## What changes when the observer learns from mixtures?

The [separate two-actor plan](audit/PAIR_PLAN.md) preceded the original results. It asks how often the observer would succeed if an outside source had already narrowed the possibilities to households and government. The original observer often mistook government action for household pressure. In the later upper-secondary period it recognised 447 of 448 family pushes and only 136 of 448 government pushes in mixed histories.

After seeing these errors I specified a [new test](audit/MIX_PLAN.md) with new random draws. One observer learned from distinct pushes and the other from mixtures. Both judged the same 3,136 new mixed histories with the historical reporting gaps. At each level and period, 896 of these histories qualified for the two-actor comparison. The table reports the results for the observer trained on mixtures.

| Level | Family or government, initial | Family or government, later | All seven, initial | All seven, later | All seven, both periods |
|---|---:|---:|---:|---:|---:|
| Primary | 85.0% | 84.4% | 27.8% | 31.8% | 8.5% |
| Upper secondary | 84.9% | 87.8% | 28.2% | 35.6% | 9.6% |
| Tertiary | 82.8% | 92.1% | 28.4% | 37.4% | 10.7% |
| Equal guessing | 50% | 50% | 14.3% | 14.3% | 2.0% |

For example, in the fresh upper-secondary comparison, learning from mixtures raised accuracy on the later two-actor choice from 69.9% to 87.8%. The paired gain was 18.0 percentage points with a Monte Carlo standard error of 1.4 points. The observer identified 86.8% of government pushes and 88.8% of household pushes. With seven possibilities, learning from mixtures raised accuracy on both periods together from 6.8% to 9.6%. With complete reporting the observer trained on mixtures got both right in 18.6% of these upper-secondary histories.

The two-actor calculation uses the same seven scores. It compares the household and state scores only in histories where one of those labels is correct. It cannot decide whether either label belongs on an actual country. Training on the exact mix used for testing also gives the observer information we lack in historical work. The results describe these rules and this observer, leaving open how much a different set of measures or a different model could recover.

## Where to look for actual demand

The [coverage check](feasibility/README.md) describes the aggregate files available for a separate empirical study. A useful next observation would be how many eligible graduates applied before a government authorised more places, followed by how many received offers and took them up. The observed OECD admissions shares apply to people who already applied. At the other end of the comparison, a dated budget commitment or approved intake gives evidence about government action before the seats fill. School ownership alone tells us little about who paid.

A credible comparison will need evidence on timing, fees, hiring requirements and the circumstances of the families who could apply. A check against independent published household aggregates would test who benefited. The present experiment has not performed a historical validation or used individual records.

## Files and checks

* [Pilot report](pilot/README.md), [methods and textbook decisions](pilot/METHODS.md), [original confusion tables](pilot/confusion.csv), [original results](pilot/performance.csv).
* [Two-actor scores](audit/two_actor_scores.csv), [paired comparisons](audit/paired_contrasts.csv), [fresh mixed-history results](audit/mixed_scores.csv), [fresh confusions](audit/mixed_confusion.csv). All proportions and standard errors in the files use a 0–1 scale.
* [Methods audit and replay instructions](audit/README.md), [observed coverage](audit/observation_counts.csv), [frozen plans](plans.json). The original design and supplementary two-actor plan were saved in [commit 174cddea](https://github.com/TreyModels/atlas-worlds/commit/174cddea175fb9add005255524c8933d5cf04e72). The later training diagnostic has its own [Bridge receipt](audit/mix_receipt.json).
