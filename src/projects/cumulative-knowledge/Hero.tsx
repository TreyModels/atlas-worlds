// 25-person bands trying to keep a 6-module technology alive through coordinated specialization
// (Test 3, M=6, k_mod=4, N=25, 50 worlds per setting).
// Left: without extended juvenility (83.4% of late years with all 6 modules held; trails generalists at 88.1%).
// Right: with 10-year extended juvenility (98.3% of late years; passes generalists at 90.9%).
import { AgentFlow } from '../../components/anim/AgentFlow'
import { AnimFrame } from '../../components/anim/AnimFrame'
import { SyncedWorlds } from '../../components/anim/SyncedWorlds'
import type { Project } from '../types'

export default function Hero({ project }: { project: Project; language: string }) {
  const { specTau0, specTau10, genTau0, genTau10, band25 } = project.numbers
  const missing = (kept: number) => `${(100 - kept).toFixed(1)}%`
  const worlds = [
    { id: 'tau-0', label: `Specialists, no extended juvenility (generalists: ${genTau0.display})`, kept: specTau0, tone: 'muted' as const, seed: 11 },
    { id: 'tau-10', label: `Specialists, 10-year extended juvenility (generalists: ${genTau10.display})`, kept: specTau10, tone: 'world' as const, seed: 29 },
  ]
  return <AnimFrame kind="stored-endpoint-reveal" aspect={3.4} durationMs={7000}
    caption={`Share of late model years in which a ${band25.display}-person band of coordinated specialists keeps all 6 modules of a complex kit alive. Without a long childhood, specialists lose to generalists (${specTau0.display} vs ${genTau0.display}). With a 10-year juvenile practice window, specialists jump to ${specTau10.display} and flip the winner.`}
    textEquivalent={<ul>
      {worlds.map(world => <li key={world.id}>{world.label}: all 6 modules kept {world.kept.display} of late years; at least one module missing {missing(world.kept.value)}.</li>)}
    </ul>}>
    <SyncedWorlds worlds={worlds} render={world => <AgentFlow label={world.label} particles={100} seed={world.seed} tone={world.tone}
      gates={[
        { label: 'All 6 modules kept', share: world.kept.value, display: world.kept.display },
        { label: 'At least one missing', share: 100 - world.kept.value, display: missing(world.kept.value) },
      ]} />} />
  </AnimFrame>
}
