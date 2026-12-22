# What is the historical comparison measuring?

*Measurement review · 22 December 2026*

The question I would retain is how often large, durable political organizations formed in specified regions, how much territory they governed, and what powers held them together. “China” and “Europe” identify places in which these organizations operated. Neither is a single government followed continuously for two millennia. A dynastic name, a coronation, a territorial conquest and a functioning common administration describe different observations.

Three research agents checked the original paper's measurement, Chinese consolidation chronology and European forms of overlapping authority. No additional simulations were run for this review. The simulation checkpoint and its continuation remain frozen; this note proposes a historical measurement design rather than a new two-thousand-year data series.

## What we have measured so far

The 2014 paper counts sovereign states, with European observations at century intervals, and separately reports 1,007 years under one authority during CE 1–1800: 55.94%. Its printed pp. 4–6 acknowledge incomplete European coverage, exclude vassals and include Northern Song among unified dynasties. The paper does not supply the annual unity ledger or an operational territorial criterion. That limits reproduction from this paper alone; it does not establish that its reported total is wrong. [Original working paper](https://hit-u.repo.nii.ac.jp/record/2057398/files/wp2014-7.pdf)

Our experiments then used several different outcomes. They should remain separately named.

| Exercise | Observation and criterion | What the outcome means |
|---|---|---|
| Earlier district model | Simulation year; one remaining state on the district map | Complete consolidation of that model's map |
| Fine-grid scale measure | Region at a five-year observation; any state owns at least 1m km² inside the reporting window | Presence of a large modeled state |
| Durable regional scale | Entry above a stated area for a minimum spell, with an explicit exit threshold | A persistent regional size condition; the qualifying government can change |
| Controlled-collapse footprint | Same polity holds at least 80% of a selected former footprint for 50 years | Durable territorial recovery after that imposed disruption |
| Undisturbed footprint control | Same footprint criterion without imposing collapse | Maintenance of territorial control, not recovery |

The million-km² threshold is only 13.61% of Europe's reporting land and 11.13% of East Asia's. Those percentages were computed from the processed cell inputs, whose in-window land sums are 7,349,405 and 8,986,814 km². The criterion cannot be described as regional unification. Model ownership also does not require full collection authority: taxes recover gradually after transfers. A detailed grid therefore supplies precise areas for a stylized political assignment, not independently verified direct administration. [Input and window methods](../../../macroregions/METHOD.md) · [Fiscal rules](../../../macroregions/economy/METHOD.md) · [Metric register](current-metrics.csv)

## Units of observation

The underlying historical record should identify a territory, date and authority relationship. From those records, derive two useful observations: a polity at a date, and the political configuration of a fixed reporting region at that date. Size and authority belong to the first; regional concentration belongs to the second. Large-state spells are events derived from a sequence of these observations. Dynastic labels and ruler identities remain attributes, with successor relationships recorded separately.

“Year” is a target temporal unit, not a promise about source resolution. An observation known only within a decade should retain that interval. Interpolation from occasional maps must be labeled, and an annual percentage should not acquire artificial precision from repeated copies of the same uncertain boundary. The two existing study windows also differ: the fine-grid model runs from 300 BCE through 1701 CE, while the original paper's historical figure covers CE 1–1800. Their denominators are not interchangeable.

## A small set of headline measures

| Measure | Operational definition | Qualification |
|---|---|---|
| State size | Controlled area of each polity at each dated observation; preserve both its whole footprint and its in-window footprint | A transregional state must not disappear because much of it lies outside a reporting window |
| Regional concentration | Largest polity's controlled area inside a fixed window divided by that window's total reference land | Report missing coverage alongside it; do not divide only by the conveniently mapped land |
| Large-state persistence | Duration of a continuous same-polity spell meeting stated size and authority criteria | Date entry from the criterion, not the founding of a dynasty; retain uncertainty and censoring |
| Frequency and recurrence | Count distinct qualifying spells and time between them; distinguish return anywhere in the region from recovery of the former footprint | Report the number of eligible losses and follow-up, not just a return percentage |
| Form of integration | Record common ruler, military command, revenue/remittances, appointments and adjudication separately | Keep imperial, tributary and religious recognition relations visible without automatically combining territory |

Absolute area and regional concentration answer different questions. A million-km² state may be substantial without dominating its region. A government can also dominate a small reference region while being small in absolute terms. I would show size and duration distributions and several declared thresholds rather than assign every political configuration to one unified/divided category. Population shares could be added where independent reconstructions support them; simulated population and a backdated economic-complexity score should not substitute for historical measurement.

## Historical examples that change the coding

Yuan gives a clean illustration of the date problem. Kublai chose the Yuan name in 1271, while conquest of Southern Song was completed in 1279. Those dates mark different events, and neither supplies a timeless definition of the territory to be consolidated. The same chronology records concurrent Song, Liao and Jin rule. A large Chinese state can therefore be present while several governments coexist. [Metropolitan Museum chronology, 1000–1400](https://www.metmuseum.org/zh/toah/ht/07/eac)

The Habsburg case makes the same distinction on the European side. Ferdinand's acquisition of crowns in 1526 did not give him control of all the claimed Hungarian kingdom. Rival kingship and Ottoman conquest left only part under his rule. Austria-Hungary's 1867 arrangement is outside both current windows, but its earlier Habsburg predecessors belong within the historical comparison. The later arrangement also illustrates meaningful shared foreign and military institutions alongside separate territorial institutions. [Ferdinand's acquisitions](https://www.habsburger.net/en/chapter/ferdinand-i-new-crowns-habsburgs) · [Austrian military museum on 1867](https://www.hgm.at/fileadmin/hgm/2024/HGM/pdf/Saalzettel/Hall_5_1867-1914_v280624_EN.pdf)

Papal recognition belongs in the authority record without making all recognized governments one state. Charles V was elected by the imperial electors and was the last emperor crowned by a pope. The history of his conflict with the princes makes the difference between claims of universal authority and effective powers especially visible. The same distinction should apply to Chinese recognition and dependency relationships: neither a common title nor a subordinate label automatically establishes one fiscal and military administration. [Charles V and imperial authority](https://www.habsburger.net/en/chapter/charles-v-and-dream-universal-monarchy)

Byzantium and the Carolingians should remain substantive cases. Byzantine history includes eastern Roman continuity, the fragmentation following 1204 and restoration at Constantinople in 1261. Carolingian imperial coronation in 800 and territorial division in 843 also mark different events. Whole-period imperial labels conceal changing footprints and governing arrangements. These histories should be coded under the same rules used for Chinese governments, including the treatment of composite rule. [Byzantium overview and restoration](https://www.metmuseum.org/essays/byzantium-ca-330-1453) · [Carolingian historical atlas](https://diercke.de/content/europe-empires-at-the-end-of-charlemagne-s-reign-circa-814-978-3-14-100890-6-58-1-1) · [Verdun chronology](https://www.metmuseum.org/ja/toah/ht/06/euwc)

## What the data can support

Cliopatria offers a common worldwide starting point for dated political footprints and recognizes composite entities. Its authors caution that coverage, resolution and border uncertainty vary; a polygon does not settle the degree of control. CHGIS supplies a richer record of Chinese administrative units and places, with its own geographic coverage limits. It is not a ready-made series of effective imperial sovereignty. These resources can support case checking, but neither warrants treating unknown territory as ungoverned or reading institutional depth directly from a boundary. [Cliopatria methods](https://www.nature.com/articles/s41597-025-04516-9) · [CHGIS scope](https://chgis.fas.harvard.edu/pages/intro/)

I would next audit a small set of disputed transitions before building another long panel: dynasty foundation versus territorial expansion, overlapping successor governments, composite monarchy and recognition without common administration. Each case needs the claimed date, observed footprint, actual powers, source resolution and an alternative coding where historians disagree. That audit would show whether the same rules can describe both regions. Until then, the reported 56% remains an attributed historical claim, and “large, durable governments repeatedly emerged” remains a proposition to measure rather than a result already established by our simulations.
