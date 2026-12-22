# Territorial scale and hegemonic authority

*Common rules for the four-case chronology · 22 December 2026*

The historical question is whether a government could sustain a large domain, direct other governments, or do both. Territorial size, regional predominance and hegemonic authority are recorded separately. A large land area does not establish the ability to direct another government. An imperial title, a shared dynasty or religious recognition does not establish that ability either. The source register and chronology preserve evidence for particular powers rather than assign a single centralization score.

## Observations and identity

The basic observation is a governing organization at a dated event, with its relationships to territories and other governments. The chronology is a selected-event audit, not a continuous annual panel. `date_start` and `date_end` bound an event, campaign or dating interval; the `date_precision` field states which. They do not assert that one unchanged political configuration existed throughout the interval. Names, rulers, courts, dynastic descent and imperial claims receive separate descriptions when the distinction changes the interpretation.

An accession or new dynastic name does not automatically create a new governing organization. A partition can create several organizations within one dynasty. A retreat from a reporting region need not extinguish a government, and recovery of a capital does not establish recovery of the old domain. For cross-regional polities, preserve the whole footprint and the part inside each fixed reporting window. The simulation domain may truncate the former; its clipped outputs cannot recover a missing whole-state footprint.

## Three outcomes

| Outcome | Operational observation | What does not establish it |
|---|---|---|
| Territorial scale | Area actually governed at a dated observation, with a stated geographic scope | Largest historical extent assigned to all years of a dynasty |
| Regional predominance | Size relative to other governments and the region, with coverage and the comparison set declared | Absolute area alone; land is also an imperfect proxy for military and economic resources |
| Hegemonic authority | Evidence that a leading government repeatedly shaped another government's consequential decisions, particularly war, diplomacy, succession or required military support | A title, shared religious allegiance, one victory, or a tribute payment whose terms and consequences are unknown |

The hegemony definition is an operational choice for this study, not a claim that the literature has one agreed definition. Scholarship distinguishes capabilities, leadership, hierarchy and authority in several ways. A documented dependency can establish a specific relationship without showing hegemony over an entire region. Broader religious or normative leadership can also be recorded, but should not be silently converted into security control. [Ikenberry and Nexon, introduction](https://www.dhnexon.net/wp-content/uploads/2018/10/1_Ikenberry-Nexon-Introduction-final_2.pdf) · [Musgrave and Nexon, 2018](https://www.cambridge.org/core/journals/international-organization/article/defending-hierarchy-from-the-moon-to-the-indian-ocean-symbolic-capital-and-political-dominance-in-early-modern-china-and-the-cold-war/1A48863DA2EE573CA0899DF939CCEE1D)

## Authority evidence

Use the same questions in all four cases. Record their answers in words, with a source and scope, until the evidence can support more formal coding.

| Field | Evidence sought |
|---|---|
| Military command | Who could require mobilization, direct campaigns or enforce peace? Distinguish orders from demonstrated compliance. |
| Fiscal coordination | What resources were owed to a center, through which intermediaries, and what is known about receipts? Shared offices do not imply uniform taxes. |
| Appointments | Who could appoint, remove or confirm officials or subordinate rulers? Is the right legal, exercised, contested or unknown? |
| Adjudication | Which decisions or appeals could reach a common authority, and is enforcement documented? A legal text establishes a prescription, not universal implementation. |
| External authority | Which decisions of another government were constrained, with what documented obligations or interventions? |
| Recognition | Who acknowledged a ruler, title or religious superior? Preserve this evidence without assuming additional powers. |

The schema uses `unknown` when this review has not established a power. Unknown is not absence. `Not established by this event` likewise prevents an acquisition or coronation from answering every institutional question. Sources here include primary orders, museum syntheses, public university lectures and specialist chapter summaries. These have different evidential roles, recorded in the source register. No continuous annual functional scores have been manufactured from them.

## Alternative aggregation rules

1. **Territorial government:** aggregate land where one governing center exercises the relevant domestic sovereign powers through its officials and institutions. Delegation and local legal variation do not automatically disqualify a state. Evidence of command, receipts and adjudication should determine what can be said about integration.
2. **Common-crown domain:** separately aggregate territories actually governed by one ruler across multiple crowns. Keep local institutions visible. Relatives ruling different branches do not become one government merely because they share a dynasty.
3. **External authority:** retain directed ties among distinct governments, identifying the domain of authority. If a future map shows a hegemonic reach measure, it must use a declared relationship rule, resolve overlap without double counting, and keep the underlying governments visible.
4. **Recognition:** record titles, precedence and religious legitimation separately. A future broader measure of political order could use this layer, but it would answer a different question from common military or fiscal control.

These rules are alternatives to report in parallel, not definitions to switch opportunistically between cases. The present evidence supports selected classifications, not complete territorial totals for every layer.

## Roman size sensitivity

The immediate recalculation uses the already archived **2,588,186.2047 km² Roman footprint inside the European reporting window around 117 CE**. It does not use the whole Roman Empire. Both regions' saved simulated in-window areas are compared with the same absolute reference. The fractions requested are 0.6, 0.7, 0.8, 1.0 and 2.0, yielding approximately 1.553, 1.812, 2.071, 2.588 and 5.176 million km². None is designated the natural boundary of hegemony.

Cross those thresholds with minimum regional high spells of 0, 25 and 50 years and exit thresholds of 100% or 80% of entry. The regional series is sampled every five years and permits the qualifying leader to change. A supplementary same-label check uses the original polity ledgers every 25 years; it requires three above-threshold observations spanning 50 years. It cannot establish what happened between those observations. The time-share measure counts five-year intervals from their starting observations and excludes the final endpoint from the elapsed-year denominator.

The recalculation covers the original 96 region/treatment/seed histories and the 304 existing initialization histories. Each initialization map retains its own eight-seed denominator; maps are not pooled into a larger historical sample. Economic controls and local-autonomy treatments remain separate. No new simulation is run. `recalculated/reference.json` records scope and input hashes, `summary.csv` reports thresholds and eligible losses, and `same-label-spells.csv` distinguishes same-government evidence at the available cadence.

Changing the size threshold can recalculate presence, duration and recurrence from those saved areas. It cannot retrospectively measure hegemony: the regional and polity ledgers do not preserve a complete history of diplomacy, compliance or enforceable rights over other governments. They also cannot convert area into a backdated economic-complexity index. Those missing observations must remain missing.
