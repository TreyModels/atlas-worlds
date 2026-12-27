// Guangzhou sorting model. Every number points at the circulation papers (audit-corrected, 14 Dec 2026)
// or their stored results, on branch claude/guangzhou-v2 at the commit below. Decomposition follows the
// papers' Table F1 (mean Shapley shares at the frozen settings); the F14 zero-effect run is a sensitivity.
import type { Num, Project, Source } from '../types'

const COMMIT = '7e37e2ba0fc2de817c2493dd2300515eab3133ef'
const GF = 'research/guangzhou-final/'
const PAPER = { a: `${GF}f15_papers/corrected_2026-12-14/Clean/2026a_clean.docx`, b: `${GF}f15_papers/corrected_2026-12-14/Clean/2026b_clean.docx`, c: `${GF}f15_papers/corrected_2026-12-14/Clean/2026c_clean.docx` }
const BASELINE = `${GF}f15_papers/evidence/yang/PAPER_BASELINE_NUMBERS.md`
const src = (path: string, locator: string): Source => ({ repo: 'atlas-worlds', commit: COMMIT, path, locator })
const num = (value: number, display: string, path: string, locator: string, unit?: string): Num => ({ value, display, unit, source: src(path, locator) })
const research = 'https://github.com/TreyModels/atlas-worlds'

const numbers = {
  nPupils: num(40000, '40,000', PAPER.a, 'I follow 40,000 pupils through two examinations under each of 20,480 sets of assumptions'),
  nDraws: num(20480, '20,480', PAPER.a, 'I follow 40,000 pupils through two examinations under each of 20,480 sets of assumptions'),
  nSettings: num(342, '342', `${GF}final_numbers.json`, '"n_settings": 342'),
  poor10Top: num(44.35, '44%', `${GF}decile_destinations/README.md`, 'poorest tenth 44.35% top tenth'),
  rich10Top: num(89.67, '90%', `${GF}decile_destinations/README.md`, 'richest tenth 89.67%'),
  poor10Low: num(27.8, '27.8%', PAPER.a, 'is 44.3% for those from the poorest tenth of local families (5th to 95th percentile range: 27.8%–62.7%)'),
  poor10High: num(62.7, '62.7%', PAPER.a, 'is 44.3% for those from the poorest tenth of local families (5th to 95th percentile range: 27.8%–62.7%)'),
  poor10Std: num(47.7, '47.7%', PAPER.a, 'Ability-standardised medians shift modestly from 44.3% and 89.7% to 47.7% and 88.9%', '%'),
  rich10Std: num(88.9, '88.9%', PAPER.a, 'Ability-standardised medians shift modestly from 44.3% and 89.7% to 47.7% and 88.9%', '%'),
  poor10Next: num(35.08, '35%', `${GF}decile_destinations/README.md`, '35.08% next tenth (t10_20_poor10)'),
  pop40: num(40, '40%', PAPER.a, 'The six mechanisms together account for 23.71 points of the mean 25.73-point gap between the two 40% groups', '%'),
  gap40: num(25.72, '25.7 points', `${GF}final_numbers.json`, '"median": 25.720190934530656', 'points'),
  gap40Low: num(12.54, '12.5', `${GF}final_numbers.json`, '"p05": 12.53691885222633', 'points'),
  gap40High: num(38.19, '38.2', `${GF}final_numbers.json`, '"p95": 38.18743961352657', 'points'),
  gap40Explained: num(23.71, '23.7 points', PAPER.a, '60.5% of the 23.71-point gap explained by the six mechanisms', 'points'),
  shareHome: num(60.5, '60.5%', PAPER.a, '60.5% of the 23.71-point gap explained by the six mechanisms', '%'),
  shareTeachers: num(20.3, '20.3%', BASELINE, '"neighbourhood junior-school teachers for 20.3%"', '%'),
  shareTutoring: num(9.1, 'about a tenth', PAPER.c, 'Commercial tutoring explains about a tenth of the placement gap attributed to six mechanisms', '%'),
  shareTutoringExact: num(9.1, '9.1%', BASELINE, '"all private tutoring combined for 9.1%"', '%'),
  shareTutoringLow: num(5, '5%', PAPER.b, 'Within the frozen range of 0–0.15 SD, tutoring’s median share is 5–12%', '%'),
  shareTutoringHigh: num(12, '12%', PAPER.b, 'Within the frozen range of 0–0.15 SD, tutoring’s median share is 5–12%', '%'),
  shareTutoring03: num(17, '17%', PAPER.c, 'rises from 5% with no effect to 17% at 0.3 SD and 36% at 1.5 SD', '%'),
  effect03: num(0.3, '0.3', PAPER.c, 'rises from 5% with no effect to 17% at 0.3 SD and 36% at 1.5 SD', 'SD'),
  nickow: num(0.29, '0.29', PAPER.b, '0.29 SD in 89 structured-tutoring RCTs', 'SD'),
  noHomeNarrow: num(13.64, '13.6 points', `${GF}final_numbers.json`, '"median": 13.636364559294972', 'points'),
  noTutorNarrow: num(1.59, '1.6 points', `${GF}final_numbers.json`, '"median": 1.5889254504930346', 'points'),
  teachersFirst: num(36.6, '36.6%', PAPER.a, 'neighbourhood junior-school teachers overtake the home, accounting for 36.6% of the explained gap against 32.8% for the home', '%'),
  homeSecond: num(32.8, '32.8%', PAPER.a, 'neighbourhood junior-school teachers overtake the home, accounting for 36.6% of the explained gap against 32.8% for the home', '%'),
  weakHomeSettings: num(91, '91', PAPER.a, 'All 91 settings pass the exact same empirical benchmarks as the rest of the ensemble.'),
  ableDefLow: num(25.3, '25.3', PAPER.a, 'the median gap between the extreme wealth tenths ranges from 25.3 to 57.6 percentage points', 'points'),
  ableDefHigh: num(57.6, '57.6 points', PAPER.a, 'the median gap between the extreme wealth tenths ranges from 25.3 to 57.6 percentage points', 'points'),
  gzCandidates: num(149479, '149,479', PAPER.a, 'Guangzhou\'s 2026 zhongkao cohort comprised 149,479 candidates'),
  quotaShare: num(50, 'at least half', PAPER.a, 'Guangzhou allocates at least half of demonstration-school seats through junior-school quotas (zhibiao)', '%'),
  litSES: num(0.243, 'r = 0.24', PAPER.a, 'Liu, Peng and Luo (2020) report a mean SES-achievement correlation of r = 0.243'),
  trackGapRatio: num(3.5, 'about 3.5 times', PAPER.b, 'That is about 3.5 times the 2022 figure in the median setting and 2.8 to 4.1 times across the middle 90% of settings.'),
  q4q1Model: num(3.92, '3.9', `${GF}f14/RESULTS_F14.md`, '| Q4/Q1 take-up ratio, with ban | 3.92 [2.69, 5.82] | 2.16 (SE 0.51) | 24% |'),
  q4q1CFPS: num(2.16, '2.2', `${GF}f14/RESULTS_F14.md`, '| Q4/Q1 take-up ratio, with ban | 3.92 [2.69, 5.82] | 2.16 (SE 0.51) | 24% |'),
  banSign: num(0, 'undetermined', PAPER.c, 'net equity sign remains undetermined'),
  // Scenario card: tutoring take-up among the weakest pupils in each class.
  observedBottom: num(12.2, '12.2%', `${GF}f14/RESULTS_F14.md`, '0.225 / 0.226 / 0.122', 'points'),
  wTutorDrives: num(7.3, '7.3%', `${GF}f14/f14_summary.json`, '"median": 0.0728', 'points'),
  wTutorDrivesLow: num(2.7, '2.7%', `${GF}f14/f14_summary.json`, '"p05": 0.0269', 'points'),
  wTutorDrivesHigh: num(15.0, '15.0%', `${GF}f14/f14_summary.json`, '"p95": 0.1499', 'points'),
  wHome: num(19.6, '19.6%', `${GF}f14/f14_summary.json`, '"median": 0.1962', 'points'),
  wHomeLow: num(13.9, '13.9%', `${GF}f14/f14_summary.json`, '"p05": 0.1387', 'points'),
  wHomeHigh: num(25.2, '25.2%', `${GF}f14/f14_summary.json`, '"p95": 0.2518', 'points'),
  wWeakBuyLess: num(14.9, '14.9%', `${GF}f14r/f14r_summary.json`, '"median": 0.1493', 'points'),
  wWeakBuyLessLow: num(7.2, '7.2%', `${GF}f14r/f14r_summary.json`, '"p05": 0.0722', 'points'),
  wWeakBuyLessHigh: num(19.5, '19.5%', `${GF}f14r/f14r_summary.json`, '"p95": 0.195', 'points'),
  lossTutorDrives: num(38.9, '38.9', `${GF}f14/RESULTS_F14.md`, '| 1.00 | 32.4 | +5.5 | 0.333 / 0.073 | 38.9 | 6.3% |'),
  lossHome: num(2.5, '2.5', `${GF}f14/RESULTS_F14.md`, '| 0 | 25.1 | −0.6 | 0.245 / 0.196 | 2.5 | 0.6% |'),
  lossWeakBuyLess: num(0.68, '0.68', `${GF}f14r/f14r_summary.json`, '"median": 0.6794'),
  // F14r remedial buying: best linear purchase rule at a 0.6 SD pre-exam effect (medians over the 342 settings).
  remedialEffect: num(0.6, '0.6', `${GF}f14r/RESULTS_F14R.md`, '| 0.60 | 3.1 (rule −0.75) | 3.1 | 19.3 | 27.8 | −0.43 |', 'SD'),
  lossRemedial: num(3.1, '3.1', `${GF}f14r/RESULTS_F14R.md`, '| 0.60 | 3.1 (rule −0.75) | 3.1 | 19.3 | 27.8 | −0.43 |'),
  wRemedial: num(20.1, '20.1%', `${GF}f14r/f14r_summary.json`, '"median": 0.2006', 'points'),
  wRemedialLow: num(12.2, '12.2%', `${GF}f14r/f14r_summary.json`, '"p05": 0.1215', 'points'),
  wRemedialHigh: num(27.3, '27.3%', `${GF}f14r/f14r_summary.json`, '"p95": 0.2728', 'points'),
} satisfies Record<string, Num>
const n = numbers

const project: Project = {
  slug: 'guangzhou',
  shelf: 'featured',
  order: 1,
  question: { en: 'Why do able pupils from poor families in Guangzhou miss out on top universities?' },
  answer: { en: `Among local pupils who start in the strongest tenth citywide, those from the poorest tenth of families finish in the model’s selective tier ${n.poor10Top.display} of the time, against ${n.rich10Top.display} for the richest tenth. Between able pupils from the richest and poorest ${n.pop40.display} of families, paid tutoring explains ${n.shareTutoring.display} (${n.shareTutoringExact.display}) of the gap allocated to six mechanisms.` },
  why: { en: `Guangzhou sorts pupils with two big exams: the zhongkao at about 15, which decides senior high school, and the gaokao at 18, which decides university. In 2026, ${n.gzCandidates.display} pupils sat the zhongkao. Scripts are anonymous and centrally marked, so the exams look fair. But money can shape a child long before exam day, and in 2021 China banned for-profit academic tutoring during compulsory schooling, partly blaming it for inequality. If the exams are fair, where does the rich–poor gap come from?` },
  literature: [
    { who: 'Cunha & Heckman', year: '2007', claim: { en: 'Skills build on earlier skills, so early family advantages can compound over time.' } },
    { who: 'Liu, Peng & Luo', year: '2020', claim: { en: `Across 78 Chinese samples, family status and school achievement correlate at about ${n.litSES.display}.` } },
    { who: 'Zhang & Xie', year: '2016', claim: { en: 'In Chinese survey data, tutoring shows small or mixed links with pupils’ results.' } },
    { who: 'Bray', year: '2014', claim: { en: 'Studies of whether private tutoring raises achievement are inconclusive, partly because the families who buy it differ.' } },
    { who: 'Nickow, Oreopoulos & Quan', year: '2024', claim: { en: `In randomized experiments, structured tutoring programs (many sessions over a period, not a single lesson) raise scores by about ${n.nickow.display} standard deviations.` } },
  ],
  howItWorks: {
    anim: 'schematic',
    steps: [
      { en: `Build a city of ${n.nPupils.display} simulated pupils in 300 neighborhoods, with family incomes matched to Guangzhou statistics.` },
      { en: 'Before 15, home life, neighborhood junior-school teachers, kindergarten and tutoring programs each add to what a pupil brings.' },
      { en: `The zhongkao ranks pupils into elite senior highs (${n.quotaShare.display} of seats shared out among junior schools), other academic senior highs or vocational school.` },
      { en: 'From 15 to 18, boarding, further learning, tutoring and exam-day luck affect attainment. Selective places go to pupils who finish in the top tenth of the cohort after alternative admission routes are taken into account.' },
      { en: `Repeat under ${n.nDraws.display} different sets of assumptions, keep the ${n.nSettings.display} that meet four empirical benchmarks and the local school-seat constraint, and compare outcomes across those settings.` },
    ],
  },
  scenarios: {
    mode: 'observed-target',
    outcome: { en: 'How many of the weakest pupils in each class buy tutoring (ages 12–15, under the ban). The national survey (CFPS 2022) gives the real figure.' },
    observed: n.observedBottom,
    worlds: [
      { id: 'tutoring-drives', assumption: { en: 'Tutoring is the main driver: tutoring before the zhongkao raises a pupil’s score by a full standard deviation, and families buy by wealth' }, result: n.wTutorDrives, spread: { low: n.wTutorDrivesLow, high: n.wTutorDrivesHigh }, tag: 'sim',
        note: { en: `Tutored pupils climb out of the bottom of the class, so too few are left there. Across the whole class-rank pattern this world fits worst (misfit ${n.lossTutorDrives.display}, against ${n.lossHome.display} with no tutoring effect).` } },
      { id: 'home-dominates', assumption: { en: 'Tutoring before the zhongkao adds nothing, and families buy by wealth' }, result: n.wHome, spread: { low: n.wHomeLow, high: n.wHomeHigh }, tag: 'sim',
        note: { en: 'Too many weak pupils buy tutoring, but the rest of the class-rank pattern fits well.' } },
      { id: 'weak-buy-less', assumption: { en: 'Tutoring adds nothing, and the weakest pupils buy less (fitted to the observed pattern)' }, result: n.wWeakBuyLess, spread: { low: n.wWeakBuyLessLow, high: n.wWeakBuyLessHigh }, tag: 'sim',
        note: { en: `Fitted: in each setting, its buying rule was chosen as the best fit to the national class-rank pattern, a pattern first noticed in the survey before this rule was built. That is why it fits best (misfit ${n.lossWeakBuyLess.display}). Fitting the pattern it was built for is not evidence about tutoring’s effect.` } },
      { id: 'remedial', assumption: { en: `Tutoring before the zhongkao adds ${n.remedialEffect.display} standard deviations, and weaker pupils buy more (also fitted)` }, result: n.wRemedial, spread: { low: n.wRemedialLow, high: n.wRemedialHigh }, tag: 'sim',
        note: { en: `With its buying rule fitted the same way, a real tutoring effect fits the class-rank pattern nearly as well as no effect with buying by wealth (misfit ${n.lossRemedial.display} against ${n.lossHome.display}). The survey pattern cannot rule out an effect this size.` } },
    ],
    caveat: { en: `One number cannot settle this: the first world looks closer than the second here, but fits the full pattern far worse. The last two worlds were fitted to the observed pattern, so their fit says nothing about how much tutoring helps. And the model misses one national pattern clearly: the family-resource difference in entry to academic senior high is ${n.trackGapRatio.display} the national 2022 income-ranked survey estimate. The urban household-wealth estimates lie closer to the simulation and have wider sampling uncertainty.` },
  },
  matters: { en: `If most of the gap forms at home before 15, a tutoring ban cannot close much of it. Between able pupils from the richest and poorest ${n.pop40.display} of families, the model finds a ${n.gap40.display} gap in top-university places and allocates a mean of ${n.gap40Explained.display} to six mechanisms. Early and continuing home support together account for ${n.shareHome.display} of that contrast, neighborhood junior-school teachers ${n.shareTeachers.display} and ordinary private tutoring ${n.shareTutoringExact.display}. Removing ordinary private tutoring narrows that gap by ${n.noTutorNarrow.display}; removing home advantage narrows it by ${n.noHomeNarrow.display}. Help that reaches earlier, at home and in junior schools, has more room to matter.` },
  unsure: [
    { en: 'This is a simulated city built from published rules and studies, not records of real Guangzhou pupils.' },
    { en: `Tutoring’s share of that explained gap depends on how much tutoring before the zhongkao helps: ${n.shareTutoringLow.display} to ${n.shareTutoringHigh.display} across the model’s own range, and ${n.shareTutoring03.display} if a tutoring program adds ${n.effect03.display} standard deviations, close to the ${n.nickow.display} average of structured-tutoring trials.` },
    { en: `Under the ban, the model has the richest quarter of families buying tutoring ${n.q4q1Model.display} times as often as the poorest quarter; national data say ${n.q4q1CFPS.display}.` },
    { en: `Who counts as “able” changes the answer: across seven definitions, the gap between able pupils from the richest and poorest tenths of families runs from ${n.ableDefLow.display} to ${n.ableDefHigh.display}.` },
    { en: `Home ahead of teachers depends on assumptions the data cannot pin down. In ${n.weakHomeSettings.display} settings with weak home effects, teachers come first, with ${n.teachersFirst.display} of the explained gap against ${n.homeSecond.display} for home.` },
    { en: `Whether the 2021 ban on for-profit academic tutoring narrowed or widened the gap depends on which families complied. Without that evidence, its direction is ${n.banSign.display}.` },
  ],
  explore: [
    { label: { en: 'Guangzhou Education Explorer · pupil placement by family resources', zh: '广州教育机会研究 · 不同家庭背景的升学结果' }, href: 'guangzhou-explorer/' },
  ],
  readMore: [
    { label: { en: 'Does the Sorting Machine Find Talent? (PDF)', zh: '选拔机制能发现人才吗？（PDF）' }, href: 'guangzhou-explorer/papers/Menefee-2026a-Sorting-Machine-Inequality.pdf' },
    { label: { en: 'Does the Sorting Machine Find Talent? (Word)', zh: '选拔机制能发现人才吗？（Word）' }, href: 'guangzhou-explorer/papers/Menefee-2026a-Sorting-Machine-Inequality.docx' },
    { label: { en: 'Modeling Educational Inequality in Guangzhou · technical companion (PDF)', zh: '广州教育不平等的建模方法（PDF）' }, href: 'guangzhou-explorer/papers/Menefee-2026b-Technical-Companion.pdf' },
    { label: { en: 'Modeling Educational Inequality in Guangzhou · technical companion (Word)', zh: '广州教育不平等的建模方法（Word）' }, href: 'guangzhou-explorer/papers/Menefee-2026b-Technical-Companion.docx' },
    { label: { en: 'Shadow Education Inside the Sorting Machine (PDF)', zh: '选拔机制中的影子教育（PDF）' }, href: 'guangzhou-explorer/papers/Menefee-2026c-Shadow-Education.pdf' },
    { label: { en: 'Shadow Education Inside the Sorting Machine (Word)', zh: '选拔机制中的影子教育（Word）' }, href: 'guangzhou-explorer/papers/Menefee-2026c-Shadow-Education.docx' },
    { label: { en: 'LaTeX manuscripts, Python charts and figure data (ZIP)', zh: 'LaTeX 论文源文件、Python 绘图脚本与图表数据（ZIP）' }, href: 'guangzhou-explorer/papers/Guangzhou-LaTeX-and-Python.zip' },
    { label: { en: 'Replication scripts, saved runs and instructions' }, href: `${research}/tree/main/research/guangzhou-dec26-revision` },
    { label: { en: 'Placement by family resources (CSV)' }, href: `${research}/blob/main/research/guangzhou-dec26-revision/placement.csv` },
    { label: { en: 'Full experimental change log and earlier builds' }, href: `${research}/blob/main/research/guangzhou-dec26-revision/EXPERIMENTAL-HISTORY.md` },
  ],
  changelog: [],
  numbers,
}
export default project
