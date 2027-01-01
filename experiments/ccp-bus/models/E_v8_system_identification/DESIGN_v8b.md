# V8b design: threat-triggered enforcement, tested by Monte Carlo sweep and ABC

Draft, 8 December 2026. This is a design for review only. Nothing in it has been run yet. It revises the bus rule in the v8 prototype, which made delivery failure the main trigger, to match the owner's own account of the mechanism given on 8 Dec.

## 1. Owner's mechanism, as stated (owner hypothesis, dated 8 Dec 2026)

- **Everyone near the top is corrupt.** Corruption rises with rank, and partly against a person's will: to rise you have to get on the bus. Evidence therefore exists on almost every senior official.
- **The centre tolerates this** (睁一只眼闭一只眼, "one eye open, one eye shut"). Corruption is the available charge. It is not the cause of a purge.
- **The eye opens when someone becomes a threat:**
  - (a) **Clique threat.** A network becomes an institutional threat, whatever its faction, including Xi's own appointees.
  - (b) **Successor threat.** A single official with a too-good CV starts to look like an heir apparent, and outsiders begin to ask "why keep the old man?". This is a hypothesis about a type of case; it makes no claim about any real person's removal.
  - (c) **Delivery failure.** This can matter, but it is a separate and secondary channel.
- **What this implies for the data:**
  - The official charge is almost always corruption, whatever the real trigger.
  - Purged officials are no more corrupt than unpurged officials of the same rank.
  - Purged officials are positively selected on CV, visibility and successor talk.

## 2. Rival rules (shared world; only enforcement differs)

| Rule | Eye opens on | Faction effect | CV effect | Clique co-purge | Timing |
|---|---|---|---|---|---|
| **bus-threat** (owner) | clique size or cohesion, and successor salience (CV × visibility × outside talk) | none: Xi's own included | **positive** | hub plus clique when the clique is large | rises with successor talk; peaks before Congresses |
| bus-delivery (v8 prototype, kept as a sub-variant) | delivery failure × misconduct | none | none | patron chain | follows failure share |
| paranoid (Torigian) | noisy loyalty signals; mistakes | none | ~0 | weak | rising temperature; pre-Congress |
| stalin | rival factions; denunciations | **rivals targeted, own faction safe** | ~0 | whole faction | front-loaded, then fades |
| null | evidence | none | ≤0 | weak | follows prevalence |

**Where they overlap:** both bus-threat and Torigian predict that top officials are at risk before successions. What separates them is the **CV × visibility interaction**:
- Bus-threat says the impressive and visible are targeted.
- Torigian says the target is close to random among the senior, given rank and timing.

## 3. Changes to the shared world

1. **Corruption by rank.** Misconduct probability = sigmoid(c0 + g_rank·rank_height + involuntary bus pressure − integrity). At the top it is near-universal, and how near is a parameter. Obligations work as before.
2. **Observable CV attributes.** Education (e.g. a PhD), age, speed of promotion, prominent posts held (Beijing, Shanghai, the Olympics), and competence. Visibility depends on office prominence.
3. **Successor salience.** Salience_i = CV_i × visibility_i × outside talk(t). Outside talk rises before Congresses and is fed by salience itself, with a feedback parameter.
4. **Cliques.** Patron networks grow by sponsorship. The clique threat is the size and cohesion of a network, plus its independent resource base (sectors, regions, PLA commands).
5. **Limited leader attention.** The centre opens its eye on k targets a year. The threat ranking chooses who; corruption makes the charge available.
6. **What a target brings down.** A purged hub can take its clique with it, in proportion to the clique's threat. A purged lone star can fall alone.

## 4. Method (three layers)

### A. Prior predictive Monte Carlo sweep (sensitivity)
- **Sampling:** Latin hypercube over every parameter of each rule. Roughly 2,000 draws per rule, 2 seeds each, at about 1 s per run.
- **Recorded statistics** (all observable): Politburo-level purge share per term; share of purged officials who were promoted under Xi; the CV gap between purged officials and their peers; co-purge clustering on the network; timing relative to Congresses; aggregate growth of cases; share of charges that are corruption.
- **Outputs:**
  - Which parameters move which statistics (partial rank correlations, plus first-order variance shares).
  - Which parameters are inert.
  - Which regions run away or degenerate.

### B. ABC: which settings work
- **Targets:** observed patterns with stated tolerances (§5). ABC rejection, with ABC-SMC if acceptance is too low.
- **Output 1:** accepted parameter regions per rule. This answers "which settings seem to work".
- **Output 2:** ABC model choice under equal prior weight per rule. The posterior rule weight is the share of accepted draws, and it is reported with a caution about whether the chosen statistics are sufficient.
- **Calibrating ABC itself:** run it on pseudo-observed data from each rule first. If ABC cannot recover the rule that generated the data, it will not be used on the real targets.

### C. Predictive cross-check
- Run the existing WHO and WHEN holdout tests on ccporg data.
- **Frozen 2027 forecasts**, timestamped before outcomes:
  - Bus-threat names the *kind* of official at risk: high-CV, visible, younger figures who are spoken of as successors.
  - Torigian predicts no CV gradient.
  - Stalin predicts that targets cluster in rival factions.

## 5. Targets and data (all retrospective except 2027)

| Pattern | Source | Status |
|---|---|---|
| ≥4 members of the current Politburo severely punished (Foreign Affairs, 7 Dec 2026) | public record | count to be verified |
| share of purged senior officials who were Xi-era promotions (e.g. PLA, Rocket Force) | ccporg | scraping |
| CV of purged officials vs peers of the same rank (education, age, promotion speed) | ccporg + CPED | to collect |
| co-purge network clustering | ccporg network | scraping |
| purge timing relative to Congresses | ccporg dates | scraping |
| national filings 2013–2025; Jan–Sep 2026 | CCDI | in repo |
| official charge type | CCDI announcements | to code |

These patterns were all known while the model was being built. Treat them as calibration patterns. Only the 2027 Congress cycle and later outcomes count as tests.

## 6. Open questions for the owner

1. **Heir-apparent threat.** Is it mainly what outsiders say (talk and media), or the person's actual ability to replace Xi (their base, their posts)? Or both?
2. **Lone star or clique.** When a star official falls, does his network follow, or does he fall alone?
3. **Clique threat.** Is it size, cohesion, or an independent resource base such as Shanghai or a PLA command?
4. **"Everyone is corrupt."** Roughly what share at Politburo level, at minister level and at bureau level? Where does the involuntary part start?
5. **Bus-delivery.** Should it stay as a separate rule, or become a third trigger inside bus-threat?
