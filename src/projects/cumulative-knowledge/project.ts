// The Ecology of Cumulative Technological Knowledge (v2, incorporating Astra's Dec 20 follow-up suite).
// Every number points at pinnacle-point-models, branch explore/ecology-acquisition-theory, at COMMIT below.
// Model years and practice costs are hypothetical and not calibrated to real dates.
import type { Num, Project, Source } from '../types'

const COMMIT = '327d778416f724ae537b93093ea77674f49c0b85'
const BASE = 'publication/theory/'
const FREAD = `${BASE}followups/README.md`
const FCOST = `${BASE}followups/study/cost_summary.csv`
const T1 = `${BASE}results/hidalgo_three_way_v1/test1_REPORT.md`
const T2B = `${BASE}results/hidalgo_three_way_v1/test2b_REPORT.md`
const V3 = `${BASE}results/three_way_juvenility_v3/REPORT.md`
const CHAINS = `${BASE}empirical/directed_chains_REPORT.md`
const MSV2 = `${BASE}manuscript/unified/manuscript_v2.md`

const src = (path: string, locator: string): Source => ({ repo: 'pinnacle-point-models', commit: COMMIT, path, locator })
const num = (value: number, display: string, path: string, locator: string, unit?: string): Num => ({ value, display, unit, source: src(path, locator) })
const blob = (path: string) => `https://github.com/TreyModels/pinnacle-point-models/blob/${COMMIT}/${path}`

// Exact verbatim lines from pinned reports/CSVs for check:numbers verification.
const F_N40_0 = 'check,40,-1,0,0.9873600,0.9873600,0.1500000,0.1500000,0.4000000,0.4000000,2.5524100,3.8286150,200'
const F_N40_10 = 'check,40,-1,10,0.9994800,0.9951100,0.8700000,0.3000000,0.9350000,0.5750000,3.7315100,5.5972650,200'
const F_N25_SPEC_0 = 'check,25,-1,0,0.8268700,0.8268700,0.0000000,0.0000000,0.0000000,0.0000000,1.1821600,1.7732400,200'
const F_N25_SPEC_10 = 'check,25,-1,10,0.9731200,0.9132200,0.0250000,0.0000000,0.1150000,0.0050000,1.9508500,2.9262750,200'
const F_N25_SEQ_0 = 'check,25,0,0,0.8796800,0.8796800,0.0350000,0.0350000,0.1250000,0.1250000,0.4282087,0.4282087,200'
const F_N25_SEQ_10 = 'check,25,0,10,0.9144400,0.9144200,0.0400000,0.0400000,0.1550000,0.1550000,0.4951308,0.4951308,200'
const F_N25_FLEX_10 = 'check,25,6,10,1.0000000,0.9999600,1.0000000,0.9950000,1.0000000,0.9950000,2.2993475,2.3406967,200'
const F_CROSSOVER = 'The change was 11.15 points (95% paired bootstrap interval 9.05 to 13.27). Restricting production to adults left a difference of −0.12 points with support'
const F_BACKUP = 'moving from one flexible skill to two raised continuity from 32% to 97% with 1% annual loss plus upkeep and switching costs. In an exploratory scenario where keeping two skills exceeded ordinary practice time, continuity fell from 91% to 75%.'
const F_SCALE6 = 'For six four-step specialties, 42 people reached 92.5% continuity with support and 33% without.'
const F_LATEST = 'The latest study contains 47,920 simulated histories.'
const T1_HYST = 'Mean difference: **`+0.0004`**, range **`[-0.0045, +0.0070]`**'
const V3_MOBILE = 'With informative fast-renewing traces, the strict-support youth change was +.1311 (.1278 to .1345).'
const T2B_SHARED_N25 = '| `shared − disjoint` | 25 | 350 | +0.2697 [+0.2671, +0.2723] | +0.8242 [+0.8168, +0.8315] |'
const BOW_DISJOINT = '| MSA bow-and-arrow set | 64 | `disjoint` | 19 | **19** | 0.0% | 0.00 | 25 | **25** | 38.0 [32.0, 44.0] |'
const BOW_LITHIC = '| MSA bow-and-arrow set | 64 | `lithic_fire_only` | 19 | **14** | 26.3% | 3.49 | 25 | **18** | 28.0 [23.0, 33.0] |'
const BOW_FULL = '| MSA bow-and-arrow set | 64 | `full_hidalgo` | 19 | **3** | 84.2% | 11.18 | 25 | **5** | 6.0 [5.0, 8.0] |'
const BOW_MED = 'yields a **median bow-and-arrow bottleneck of 5 phases**'
const BOW_MED_LINE = 'an exhaustive ablation across all **512** subsets of organic intermediates (holding stone and fire fixed) gives a **median bow-and-arrow bottleneck of 5 phases**'

const numbers = {
  // Follow-up scale & headline continuity at N=40.
  latestRuns: num(47920, '47,920', FREAD, F_LATEST, 'runs'),
  runsPerCond: num(200, '200', FREAD, 'Each point has 200 runs.', 'runs'),
  band40: num(40, '40', FCOST, F_N40_0, 'people'),
  availN40NoSup: num(98.7, '98.7%', FCOST, F_N40_0, '%'),
  contN40NoSup: num(15, '15%', FCOST, F_N40_0, '%'),
  contN40SupAll: num(87, '87%', FCOST, F_N40_10, '%'),
  contN40SupAdult: num(30, '30%', FCOST, F_N40_10, '%'),
  // Fair pooling crossover at N=25.
  band25: num(25, '25', FCOST, F_N25_SPEC_0, 'people'),
  specN25NoSup: num(82.7, '82.7%', FCOST, F_N25_SPEC_0, '%'),
  seqN25NoSup: num(88.0, '88.0%', FCOST, F_N25_SEQ_0, '%'),
  specN25Sup: num(97.3, '97.3%', FCOST, F_N25_SPEC_10, '%'),
  seqN25Sup: num(91.4, '91.4%', FCOST, F_N25_SEQ_10, '%'),
  flexN25Sup: num(100, '100%', FCOST, F_N25_FLEX_10, '%'),
  shiftN25: num(11.15, '+11.15 percentage points', FREAD, F_CROSSOVER, 'pp'),
  adultDiffN25: num(-0.12, '−0.12 percentage points', FREAD, F_CROSSOVER, 'pp'),
  // Population scaling & backup-skill trade-off.
  scale42Cont: num(92.5, '92.5%', FREAD, F_SCALE6, '%'),
  scale42NoSup: num(33, '33%', FREAD, F_SCALE6, '%'),
  backupLow: num(32, '32%', FREAD, F_BACKUP, '%'),
  backupHigh: num(97, '97%', FREAD, F_BACKUP, '%'),
  overloadHigh: num(91, '91%', FREAD, F_BACKUP, '%'),
  overloadLow: num(75, '75%', FREAD, F_BACKUP, '%'),
  // Original prospective suites & craft repertoires.
  modelYears: num(1000, '1,000', T1, 'Horizon:** 1,000 years', 'model years'),
  hysteresis: num(0.0004, '+0.04 percentage points', T1, T1_HYST, 'pp'),
  mobileStrictLift: num(13.1, '+13.1 percentage points', V3, V3_MOBILE, 'pp'),
  surplusN25: num(27.0, '+27.0 percentage points', T2B, T2B_SHARED_N25, 'pp'),
  bowTotal: num(19, '19', CHAINS, BOW_DISJOINT, 'phases'),
  bowLithic: num(14, '14', CHAINS, BOW_LITHIC, 'phases'),
  bowFull: num(3, '3', CHAINS, BOW_FULL, 'phases'),
  bowMedian: num(5, '5', MSV2, BOW_MED_LINE, 'phases'),
  bowSubsets: num(512, '512', MSV2, BOW_MED_LINE, 'subsets'),
} satisfies Record<string, Num>
const n = numbers
void BOW_MED

const project: Project = {
  slug: 'cumulative-knowledge',
  shelf: 'featured',
  order: 3,
  question: { en: 'How can a small community preserve a complex technology when no one person knows the entire recipe?' },
  answer: { en: `A group can make a tool almost every year and still lose the ability to make it several times in a millennium. In simulated bands of ${n.band40.display} people assigned to six specialties, the band could make the complete kit in ${n.availN40NoSup.display} of late years without extra early practice—yet only ${n.contN40NoSup.display} of runs kept it continuously for all ${n.modelYears.display} model years. Ten years of supported early practice raised uninterrupted continuity to ${n.contN40SupAll.display} when skilled young people could contribute, and to ${n.contN40SupAdult.display} when only adults could.` },
  why: { en: 'Imagine that only one person in a foraging band knows how to prepare a compound adhesive. Adding more people helps if somebody can learn the recipe before that expert dies. Giving a young apprentice extra practice helps sooner if the group can use the apprentice’s work. Training a backup maker buys insurance, but keeping two demanding crafts current takes time. Rather than picking a single winning theory—demography, shared craft repertoires, or a long childhood—we put all of them into a many-model suite to see where they substitute for each other and where they fail together.' },
  literature: [
    { who: 'Henrich', year: '2004', claim: { en: 'Larger, better-connected populations have more skilled models to copy, protecting complex skills from drift and loss.' } },
    { who: 'Hidalgo & Stojkoski', year: '2025', claim: { en: 'Technological complexity travels along networks of shared capabilities; knowledge is non-fungible and concentrated in specialists ("personbytes") who must coordinate.' } },
    { who: 'Kaplan et al.', year: '2000', claim: { en: 'Human brain expansion and skill-intensive foraging co-evolved with a long, adult-provisioned juvenile period.' } },
    { who: 'Page', year: '2018', claim: { en: 'Using multiple simplified models reveals where the same question changes meaning across scales and which assumptions drive disagreement.' } },
    { who: 'Lombard & Haidle', year: '2012', claim: { en: 'Middle Stone Age bow-and-arrow sets are modular, multi-component systems combining stone, wood, cordage, and compound adhesives.' } },
    { who: 'Zollikofer et al.', year: '2024', claim: { en: 'Dental evidence from early Homo at Dmanisi shows extended growth evolved in mosaic fashion rather than appearing abruptly with modern humans.' } },
  ],
  howItWorks: {
    anim: 'schematic',
    steps: [
      { en: `Bands of 6 to 260 simulated foragers live for ${n.modelYears.display} model years (not calibrated to real dates) with constant expected lifespan so extra early practice does not smuggle in extra lifetime.` },
      { en: 'Each technology is built from hidden recipe steps. Difficulty is governed not by total step count, but by the minimum-bottleneck jump: the hardest single leap of unlearned steps along the best stepping-stone path.' },
      { en: 'We separate four outcomes: all-age vs. adult prevalence, late availability (share of final 500 years the group can produce the complete kit, allowing gaps and relearning), and uninterrupted 1,000-year continuity (zero missing years).' },
      { en: `Across original prospective suites (mobile workshops, traps, surplus financing, solo vs. specialist mastery) and a ${n.latestRuns.display}-run follow-up study (${n.runsPerCond.display} runs per condition), we test fair team pooling, adult-only production, population scaling across 2–20 specialties, and backup-skill maintenance costs.` },
      { en: `An exact set-accessibility solver then evaluates six reconstructed Paleolithic craft sets—including a ${n.bowSubsets.display}-subset ablation of perishable organic intermediates.` },
    ],
  },
  scenarios: {
    mode: 'mechanism-only',
    outcome: { en: `Uninterrupted 1,000-year continuity at ${n.band40.display} people (assigned specialists, 6 four-step specialties, ${n.runsPerCond.display} runs each) and backup-skill trade-offs under supported early practice.` },
    worlds: [
      { id: 'n40-no-sup', assumption: { en: '40 assigned specialists, no extra early practice' }, result: n.contN40NoSup, tag: 'sim',
        note: { en: `Even though the group can make the tool in ${n.availN40NoSup.display} of late years, 85% of runs suffer at least one gap where a specialty disappears.` } },
      { id: 'n40-sup-all', assumption: { en: '40 assigned specialists, 10-year supported practice (all skilled ages contribute)' }, result: n.contN40SupAll, tag: 'sim',
        note: { en: 'Supported early practice raises uninterrupted 1,000-year continuity by +72 percentage points when skilled adolescents can contribute to production.' } },
      { id: 'n40-sup-adult', assumption: { en: '40 assigned specialists, 10-year supported practice (adults-only production)' }, result: n.contN40SupAdult, tag: 'sim',
        note: { en: 'If only adults (age 10+) can contribute to production, continuity falls back to 30%—showing how strongly the payoff depends on adolescent participation.' } },
      { id: 'backup-mid', assumption: { en: '40 flexible learners with 2 backup skills (modest upkeep + 1% annual loss)' }, result: n.backupHigh, tag: 'sim',
        note: { en: `Adding a backup craft lifts continuity from ${n.backupLow.display} to ${n.backupHigh.display} when upkeep is affordable—but drops it from ${n.overloadHigh.display} to ${n.overloadLow.display} when keeping two skills exceeds ordinary practice time.` } },
    ],
    caveat: { en: `At ${n.band25.display} people with fair team pooling, slot-costed early practice flips assigned specialists from trailing fixed-sequence teams (${n.specN25NoSup.display} vs. ${n.seqN25NoSup.display}) to leading them (${n.specN25Sup.display} vs. ${n.seqN25Sup.display}; shift ${n.shiftN25.display}), yet adult-only production eliminates the gap (${n.adultDiffN25.display}) and flexible learners targeting scarce skills reach ${n.flexN25Sup.display} under both schedules. Across 2 to 20 specialties, the first tested band size reaching 90% continuity scales smoothly with complexity (for 6 specialties: 42 people reaches ${n.scale42Cont.display} with support vs. ${n.scale42NoSup.display} without)—there is no universal prehistoric population cutoff.` },
  },
  matters: { en: `Separating how often a group can make a tool from whether it ever loses a specialty resolves why demography, shared craft repertoires, and early practice look decisive in different models. Shared crafts keep a technology on the learnable side of the cliff (with zero starting-state hysteresis, ${n.hysteresis.display}) and generate the surplus that pays for youth support (+${n.surplusN25.display.slice(1)} funded youth-years in ${n.band25.display}-person bands). Mobile workshop traces reinforce early practice (${n.mobileStrictLift.display} strict-support lift). And on reconstructed Paleolithic craft repertoires, omitting perishable organic crafts leaves a ${n.bowTotal.display}-phase bow-and-arrow set at ${n.bowLithic.display} phases under stone and fire alone, versus a median of ${n.bowMedian.display} phases across ${n.bowSubsets.display} organic-intermediate subsets (${n.bowFull.display} for the full repertoire).` },
  unsure: [
    { en: 'Model years, attempt budgets, and skill-forgetting rates are hypothetical and not calibrated to calendar dates or ethnographic calories; never read 42 people as an empirical prehistoric minimum.' },
    { en: 'In the code, supported early practice adds 12 extra annual attempts (24/yr vs. 12/yr) while the baseline 12 remain charged to the personal budget, and holding expected lifespan fixed slightly raises adult mortality hazard. The models do not isolate a biological learning advantage or explain why childhood evolved.' },
    { en: 'Flexible scarce-skill targeting outperforms rigid specialization only when learners have free, accurate information about which skills the group currently lacks.' },
    { en: 'The craft-repertoire solver tracks changes in mastered component sets and does not enforce prerequisite ordering within a craft; operational phases are not directly commensurable with simulated five-option search steps.' },
    { en: 'All simulated groups are closed; seasonal aggregation and restoration of missing crafts from neighboring bands remain open tests.' },
  ],
  explore: [
    { label: { en: 'Companion page: Pinnacle Point—why were early skills so easy to lose?' }, href: 'pinnacle-point/' },
    { label: { en: 'Download the revised working paper (PDF, 19 pages, 7 figures, appendices)' }, href: 'research/cumulative-knowledge/Ecology_of_Cumulative_Technological_Knowledge.pdf' },
    { label: { en: 'Download the revised working paper (Word DOCX)' }, href: 'research/cumulative-knowledge/Ecology_of_Cumulative_Technological_Knowledge.docx' },
  ],
  readMore: [
    { label: { en: 'December 23 experiments on learning, founding skills and transfer' }, href: 'https://github.com/TreyModels/pinnacle-point-models/tree/9f631d3c1a8e91f08befe07d5e6072048245cad8/publication/theory/followups/dec23' },
    { label: { en: 'Follow-up study overview: availability, continuity, band sizes, and backup costs' }, href: blob(FREAD) },
    { label: { en: 'Cross-model synthesis: what survives across the simulation suites' }, href: blob(`${BASE}followups/study/synthesis.md`) },
    { label: { en: 'Test 1 report: capability cliffs, zero hysteresis, and mentor-slot crowding' }, href: blob(T1) },
    { label: { en: 'Test 2b report: endogenous surplus financing of early practice' }, href: blob(T2B) },
    { label: { en: 'Mobile workshop traces and life-history controls (v3 validation)' }, href: blob(V3) },
    { label: { en: 'Reconstructed Paleolithic craft repertoire summary' }, href: blob(CHAINS) },
  ],
  changelog: [
    { date: '2026-12-20', text: { en: 'Revised the working paper and page to lead with availability vs. uninterrupted continuity (15% → 87% at 40 people, 30% adults-only), fair 25-person team pooling, 2–20 specialty population curves, backup-skill upkeep vs. overload, and the 512-subset Paleolithic repertoire ablation.' } },
  ],
  numbers,
}
export default project
