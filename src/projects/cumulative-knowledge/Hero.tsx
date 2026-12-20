// 40-person bands assigned to 6 four-step specialties over 1,000 model years (200 runs per condition, slot-costed).
// Left: without extra early practice (15% of runs maintain uninterrupted continuity, even though late availability is 98.7%).
// Right: with 10-year supported early practice, all skilled ages contributing (87% uninterrupted continuity; 30% adults-only).
import { AgentFlow } from '../../components/anim/AgentFlow'
import { AnimFrame } from '../../components/anim/AnimFrame'
import { SyncedWorlds } from '../../components/anim/SyncedWorlds'
import type { Project } from '../types'

export default function Hero({ project }: { project: Project; language: string }) {
  const { contN40NoSup, contN40SupAll, contN40SupAdult, availN40NoSup, band40, modelYears } = project.numbers
  const gap = (kept: number) => `${100 - kept}%`
  const worlds = [
    { id: 'no-sup', label: `No extra early practice (late availability: ${availN40NoSup.display})`, kept: contN40NoSup, tone: 'muted' as const, seed: 11 },
    { id: 'sup-10', label: `10-year supported practice (adults-only: ${contN40SupAdult.display})`, kept: contN40SupAll, tone: 'world' as const, seed: 29 },
  ]
  return <AnimFrame kind="stored-endpoint-reveal" aspect={3.4} durationMs={7000}
    caption={`Share of 200 simulated ${band40.display}-person bands (6 four-step specialties) that never lose a single required specialty across all ${modelYears.display} model years. Without early practice, only ${contN40NoSup.display} run uninterrupted despite ${availN40NoSup.display} late availability. Ten years of supported practice lifts continuity to ${contN40SupAll.display} when skilled young people contribute (${contN40SupAdult.display} if only adults contribute).`}
    textEquivalent={<ul>
      {worlds.map(world => <li key={world.id}>{world.label}: {world.kept.display} uninterrupted continuity; {gap(world.kept.value)} experience at least one gap.</li>)}
    </ul>}>
    <SyncedWorlds worlds={worlds} render={world => <AgentFlow label={world.label} particles={100} seed={world.seed} tone={world.tone}
      gates={[
        { label: 'Uninterrupted (0 gaps)', share: world.kept.value, display: world.kept.display },
        { label: 'At least one gap', share: 100 - world.kept.value, display: gap(world.kept.value) },
      ]} />} />
  </AnimFrame>
}
