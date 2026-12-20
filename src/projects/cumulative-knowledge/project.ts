// The Ecology of Cumulative Technological Knowledge.
// Every number points at the pinnacle-point-models repo, branch explore/ecology-acquisition-theory,
// at the pinned commit below. Model years are not calibrated to real dates.
import type { Num, Project, Source } from '../types'

const COMMIT = 'd94e0b34a37e9e279aa2cf32815e380a40f663e0'
const BASE = 'publication/theory/'
const T1 = `${BASE}results/hidalgo_three_way_v1/test1_REPORT.md`
const T2B = `${BASE}results/hidalgo_three_way_v1/test2b_REPORT.md`
const T3 = `${BASE}results/hidalgo_three_way_v1/test3_REPORT.md`
const V3 = `${BASE}results/three_way_juvenility_v3/REPORT.md`
const CHAINS = `${BASE}empirical/directed_chains_REPORT.md`

const src = (path: string, locator: string): Source => ({ repo: 'pinnacle-point-models', commit: COMMIT, path, locator })
const num = (value: number, display: string, path: string, locator: string, unit?: string): Num => ({ value, display, unit, source: src(path, locator) })
const blob = (path: string) => `https://github.com/TreyModels/pinnacle-point-models/blob/${COMMIT}/${path}`

// Exact verbatim lines from pinned reports for source checking.
const T3_N25_T0 = '| `tau0_free` | 25 | 0.881 (0.02) | 0.524 (0.00) | 0.834 (0.00) | 0.905 | 0.969 | 1.21 |'
const T3_N25_T10 = '| `tau10_free` | 25 | 0.909 (0.02) | 0.687 (0.00) | 0.983 (0.04) | 0.943 | 0.997 | 2.04 |'
const T3_N25_MOD = '| `tau10_moderate` | 25 | 0.892 (0.04) | 0.714 (0.00) | 0.974 (0.00) | 0.948 | 0.996 | 1.97 |'
const T3_N10_T0 = '| `tau0_free` | 10 | 0.492 (0.00) | 0.010 (0.00) | 0.079 (0.00) | 0.553 | 0.640 | 0.08 |'
const T3_INTER_FREE = '| `(spec_needed - gen) × (tau10_free - tau0)` | `+0.1204` | `[+0.0832, +0.1602]` |'
const T3_INTER_MOD = '| `(spec_needed - gen) × (tau10_mod - tau0)` | `+0.1280` | `[+0.0908, +0.1664]` |'
const T3_INDIV = 'boosts an individual specialist\'s adult mastery rate from `0.630–0.631` to **`0.898`** (`+0.27`), whereas a generalist\'s all-6 adult mastery rate rises only from `0.090` to **`0.128`**'
const T1_B4 = '| 4 | 0.577–0.585 | 0.758–0.765 | 0.758–0.765 | 1.00 | 1.00 | 1.00 → 1.00 |'
const T1_B5 = '| 5 | 0.142–0.153 | 0.188–0.195 | 0.145–0.155 | 0.00 | 0.00 | 0.18–0.58 → 1.00 |'
const T1_HYST = 'Mean difference: **`+0.0004`**, range **`[-0.0045, +0.0070]`**'
const T1_CROWD = 'For **`b* = 5`**, only ~15% of adults hold `a1`, so provisioning youths consumes **38.5–51.6%** of all adult teaching slots'
const T1_TAU_PEAK = 'peak lift **`+0.1858` to `+0.1872`** at `b*=4`'
const V3_GRID = 'The grid contains 4,800 calibration worlds and 28,800 validation worlds, 50 per cell.'
const V3_MOBILE = 'With informative fast-renewing traces, the strict-support youth change was +.1311 (.1278 to .1345).'
const V3_TRACES = 'Informative traces gave .734 and .867. The difference-in-differences was +.0884 (.0802 to .0964).'
const T2B_SHARED_N25 = '| `shared − disjoint` | 25 | 350 | +0.2697 [+0.2671, +0.2723] | +0.8242 [+0.8168, +0.8315] |'
const T2B_SHARED_N100 = '| `shared − disjoint` | 100 | 350 | +0.2952 [+0.2931, +0.2972] | +0.8137 [+0.8094, +0.8179] |'
const BOW_DISJOINT = '| MSA bow-and-arrow set | 64 | `disjoint` | 19 | **19** | 0.0% | 0.00 | 25 | **25** | 38.0 [32.0, 44.0] |'
const BOW_LITHIC = '| MSA bow-and-arrow set | 64 | `lithic_fire_only` | 19 | **14** | 26.3% | 3.49 | 25 | **18** | 28.0 [23.0, 33.0] |'
const BOW_FULL = '| MSA bow-and-arrow set | 64 | `full_hidalgo` | 19 | **3** | 84.2% | 11.18 | 25 | **5** | 6.0 [5.0, 8.0] |'

const numbers = {
  // Scale of the simulation program.
  v3Validation: num(28800, '28,800', V3, V3_GRID, 'worlds'),
  t1Worlds: num(4800, '4,800', T1, '96 cells × 50 seeds = 4,800 worlds', 'worlds'),
  t2bWorlds: num(7200, '7,200', T2B, '144 cells × 50 seeds = 7,200 worlds', 'worlds'),
  t3Worlds: num(9000, '9,000', T3, '(9,000 worlds; 180 cells × 50 seeds `203001–203050`)', 'worlds'),
  modelYears: num(1000, '1,000', T1, 'Horizon:** 1,000 years', 'model years'),
  // Test 3: The 25-person specialization crossover (M=6, k_mod=4, N=25).
  band25: num(25, '25', T3, T3_N25_T0, 'people'),
  genTau0: num(88.1, '88.1%', T3, T3_N25_T0, '%'),
  specTau0: num(83.4, '83.4%', T3, T3_N25_T0, '%'),
  genTau10: num(90.9, '90.9%', T3, T3_N25_T10, '%'),
  specTau10: num(98.3, '98.3%', T3, T3_N25_T10, '%'),
  specTau10Mod: num(97.4, '97.4%', T3, T3_N25_MOD, '%'),
  genTau10Mod: num(89.2, '89.2%', T3, T3_N25_MOD, '%'),
  crossoverFree: num(12.0, '+12.0 percentage points', T3, T3_INTER_FREE, 'pp'),
  crossoverMod: num(12.8, '+12.8 percentage points', T3, T3_INTER_MOD, 'pp'),
  specIndivLow: num(63, '63%', T3, T3_INDIV, '%'),
  specIndivHigh: num(90, '90%', T3, T3_INDIV, '%'),
  tinyGen: num(49.2, '49.2%', T3, T3_N10_T0, '%'),
  tinySpec: num(7.9, '7.9%', T3, T3_N10_T0, '%'),
  // Test 1: Bottleneck cliff, zero hysteresis, slot crowding.
  hysteresis: num(0.0004, '+0.04 percentage points', T1, T1_HYST, 'pp'),
  cliffB4: num(57.7, '57.7%', T1, T1_B4, '%'),
  cliffB4Youth: num(75.8, '75.8%', T1, T1_B4, '%'),
  cliffB5: num(14.2, '14.2%', T1, T1_B5, '%'),
  tauPeakB4: num(18.7, '+18.7 percentage points', T1, T1_TAU_PEAK, 'pp'),
  slotCrowdLow: num(38.5, '38.5%', T1, T1_CROWD, '%'),
  slotCrowdHigh: num(51.6, '51.6%', T1, T1_CROWD, '%'),
  // v3: Mobile workshop traces.
  mobileTracesBase: num(73.4, '73.4%', V3, V3_TRACES, '%'),
  mobileTracesYouth: num(86.7, '86.7%', V3, V3_TRACES, '%'),
  mobileStrictLift: num(13.1, '+13.1 percentage points', V3, V3_MOBILE, 'pp'),
  // Test 2b: Endogenous surplus financing.
  surplusN25: num(27.0, '+27.0 percentage points', T2B, T2B_SHARED_N25, 'pp'),
  surplusN100: num(29.5, '+29.5 percentage points', T2B, T2B_SHARED_N100, 'pp'),
  // Directed Paleolithic chains.
  bowTotal: num(19, '19', CHAINS, BOW_DISJOINT, 'phases'),
  bowLithic: num(14, '14', CHAINS, BOW_LITHIC, 'phases'),
  bowFull: num(3, '3', CHAINS, BOW_FULL, 'phases'),
  bowReduction: num(84.2, '84.2%', CHAINS, BOW_FULL, '%'),
} satisfies Record<string, Num>
const n = numbers

const project: Project = {
  slug: 'cumulative-knowledge',
  shelf: 'featured',
  order: 3,
  question: { en: 'How do small human bands keep complex technologies alive: bigger groups, stepping-stone crafts, or a longer childhood?' },
  answer: { en: `No single mechanism wins everywhere. Shared stepping-stone crafts govern whether a multi-step technology is learnable at all; extended juvenility delivers its largest lift near that threshold and reverses which social organization wins in a ${n.band25.display}-person band (pushing coordinated specialists from ${n.specTau0.display} to ${n.specTau10.display}, past generalists at ${n.genTau10.display}); and population size stabilizes rare crafts against stochastic loss.` },
  why: { en: 'Three major traditions try to explain how early humans built and kept complex tools. Demography emphasizes band size and connectedness; capability-network theory emphasizes shared intermediate skills and workshop traces; human life-history theory emphasizes our unusually long, adult-supported childhood. Because each tradition usually builds its own model, they rarely meet on the same ground. We put all three inside one shared architecture—and tested the resulting bottleneck measure on six reconstructed Paleolithic tool chains.' },
  literature: [
    { who: 'Henrich', year: '2004', claim: { en: 'Larger, better-connected populations have more skilled models to copy, protecting complex skills from drift and loss.' } },
    { who: 'Hidalgo & Stojkoski', year: '2025', claim: { en: 'Economic and technological complexity travels along networks of shared capabilities; knowledge is non-fungible and concentrated in specialists ("personbytes") who must coordinate.' } },
    { who: 'Kaplan et al.', year: '2000', claim: { en: 'Human brain expansion and skill-intensive foraging co-evolved with a long, adult-provisioned juvenile period that buys years of protected practice.' } },
    { who: 'Lombard & Haidle', year: '2012', claim: { en: 'Middle Stone Age bow-and-arrow sets are modular, multi-component systems combining stone, wood, cordage, and compound adhesives.' } },
    { who: 'Paige & Perreault', year: '2024', claim: { en: 'Paleolithic manufacturing sequences lengthen sharply in the Middle and Late Pleistocene, creating a testbed for how step count relates to learning bottlenecks.' } },
  ],
  howItWorks: {
    anim: 'schematic',
    steps: [
      { en: `A band of 10 to 200 foragers lives for ${n.modelYears.display} model years (not calibrated to real dates) with constant expected adult learning lifespan so a longer childhood does not smuggle in extra lifetime.` },
      { en: 'Each technology is a network of hidden recipe steps. What governs difficulty is not total step count, but the minimum-bottleneck jump (b*): the largest single leap of unlearned steps a newcomer must clear along the best stepping-stone path.' },
      { en: 'Learners practice with a modest teaching boost, may leave durable workshop traces at camp, and in costed arms draw on a finite pool of adult teaching slots or household food surplus.' },
      { en: `Four prospective simulation suites (${n.v3Validation.display} mobile-workshop validation worlds plus ${n.t1Worlds.display}, ${n.t2bWorlds.display}, and ${n.t3Worlds.display} worlds testing traps, endogenous surplus, and specialist division of labor) test where each mechanism dominates or reverses.` },
      { en: 'An exact bottleneck solver then computes b* on six published Paleolithic operational chains—from Oldowan flakes to Middle Stone Age bow-and-arrow sets—with and without shared organic crafts.' },
    ],
  },
  scenarios: {
    mode: 'mechanism-only',
    outcome: { en: `Share of late model years in which a ${n.band25.display}-person band keeps all 6 modules of a complex technology alive (6 modules of 4 hidden steps each, 50 simulated worlds per setting). Extended juvenility flips which form of social organization wins.` },
    worlds: [
      { id: 'gen-tau0', assumption: { en: 'Generalists (every adult tries to learn all 6 modules), no extended juvenility' }, result: n.genTau0, tag: 'sim',
        note: { en: 'Without a long childhood, generalists beat specialists because any single skilled adult covers the whole technology.' } },
      { id: 'spec-tau0', assumption: { en: 'Coordinated specialists (each adult masters 1 scarce module), no extended juvenility' }, result: n.specTau0, tag: 'sim',
        note: { en: `Specialists suffer weak-link fragility: if any 1 of the 6 modules goes unheld, the whole kit fails. In a tiny 10-person band, specialists collapse to ${n.tinySpec.display} vs ${n.tinyGen.display} for generalists.` } },
      { id: 'gen-tau10', assumption: { en: 'Generalists, with 10-year extended juvenility' }, result: n.genTau10, tag: 'sim',
        note: { en: `A 10-year juvenile practice window adds only 2.8 percentage points to generalists (${n.genTau10Mod.display} when youth support debits adult teaching slots).` } },
      { id: 'spec-tau10', assumption: { en: 'Coordinated specialists, with 10-year extended juvenility' }, result: n.specTau10, tag: 'sim',
        note: { en: `The same 10-year window lifts individual specialist mastery from ${n.specIndivLow.display} to ${n.specIndivHigh.display}, pushing band-level survival to ${n.specTau10.display} free or ${n.specTau10Mod.display} slot-costed—a ${n.crossoverFree.display} (${n.crossoverMod.display} costed) crossover in favor of specialization.` } },
    ],
    caveat: { en: `All four worlds hold band size at ${n.band25.display}, expected learning lifespan constant, and the 6 modules identical. In the broader suites, lowering the bottleneck jump from 5 to 4 lifts prevalence from ${n.cliffB5.display} to ${n.cliffB4.display} (${n.cliffB4Youth.display} with extended juvenility, peak lift ${n.tauPeakB4.display}), with zero starting-state hysteresis (${n.hysteresis.display}). Inside a 5-step wall, slot-costed youth care consumes ${n.slotCrowdLow.display}–${n.slotCrowdHigh.display} of adult teaching slots and cancels the youth lift. On reconstructed Paleolithic chains, full lithic-and-organic scaffolding cuts a ${n.bowTotal.display}-phase bow-and-arrow set to a bottleneck of ${n.bowFull.display} (${n.bowReduction.display} drop), versus ${n.bowLithic.display} when stone and fire alone are shared.` },
  },
  matters: { en: `The debate between demography, capability scaffolding, and human life history is not a winner-take-all contest—it is a conditional division of labor. Stepping-stone crafts decide whether a technology sits on the learnable side of the cliff and generate the surplus that finances youth support (+${n.surplusN25.display.slice(1)} funded youth-years in ${n.band25.display}-person bands, +${n.surplusN100.display.slice(1)} in 100-person bands). Near that cliff, a long childhood does something more consequential than speeding up individuals: it flips the viability of specialist division of labor in foraging-scale bands and pairs with mobile workshop traces (${n.mobileTracesBase.display} to ${n.mobileTracesYouth.display}; ${n.mobileStrictLift.display} even under strict support costs). And because perishable organic crafts—cordage, adhesives, wooden shafts—carry most of the bottleneck reduction on Paleolithic tool chains, stone-only records systematically understate how scaffolded prehistoric learning really was.` },
  unsure: [
    { en: 'Model years are not calibrated to calendar time, and archaeological operational phases are not directly commensurable with simulated 5-option search steps; the chain analysis is a structural demonstration, not a measured prehistoric search space.' },
    { en: 'In the mobile-workshop suite, front-loaded youth practice beats an equal-grant adult apprenticeship largely because youths actually use more of their practice grants before dying or mastering the craft; it is a policy contrast, not an equal-used-budget timing proof.' },
    { en: 'Workshop traces in the model are assumed accurate and free to inspect; our companion Pinnacle Point runs show that noisy or misleading traces can erode their own benefit.' },
    { en: 'Specialist coordination assumes newcomers can see which module is scarcest in their band. Random, uncoordinated specialization performs far worse in small groups.' },
    { en: 'The manuscript is currently a working paper being circulated for specialist feedback prior to preprint posting.' },
  ],
  explore: [
    { label: { en: 'Companion page: Pinnacle Point—why were early skills so easy to lose?' }, href: 'pinnacle-point/' },
    { label: { en: 'Download the full paper (PDF, 21 pages, with figures and technical appendices)' }, href: 'research/cumulative-knowledge/Ecology_of_Cumulative_Technological_Knowledge.pdf' },
    { label: { en: 'Download the full paper (Word DOCX)' }, href: 'research/cumulative-knowledge/Ecology_of_Cumulative_Technological_Knowledge.docx' },
  ],
  readMore: [
    { label: { en: 'Test 1 report: capability traps, bottleneck cliffs, and slot crowding (4,800 worlds)' }, href: blob(T1) },
    { label: { en: 'Test 2b report: endogenous surplus financing of extended juvenility (7,200 worlds)' }, href: blob(T2B) },
    { label: { en: 'Test 3 report: specialist division of labor and the 25-person crossover (9,000 worlds)' }, href: blob(T3) },
    { label: { en: 'Mobile workshop traces and life-history controls (28,800 validation worlds)' }, href: blob(V3) },
    { label: { en: 'Directed Paleolithic tool-chain bottleneck analysis (6 technologies)' }, href: blob(CHAINS) },
  ],
  changelog: [
    { date: '2026-12-20', text: { en: 'Added the unified working paper (PDF and Word), four new prospective simulation suites, and the directed Paleolithic tool-chain bottleneck analysis.' } },
  ],
  numbers,
}
export default project
