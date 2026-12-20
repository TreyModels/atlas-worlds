// Home: the mission in one line, the two featured projects, then the shelves.
import { useEffect, useState } from 'react'
import type { Language } from '../types'
import type { HeroComponent } from '../projects/ProjectPage'
import { loadHero, loadProject, metas } from '../projects/registry'
import { chromeText, pick } from '../projects/text'
import type { Project } from '../projects/types'
import { EntryList } from './EntryList'
import { coming, entries, shelves } from './entries'
import '../projects/project.css'

function useProject(slug: string) {
  const [state, setState] = useState<{ project: Project; Hero: HeroComponent | null } | null>(null)
  useEffect(() => {
    if (!metas.some(meta => meta.slug === slug && meta.listed)) return
    let live = true
    Promise.all([loadProject(slug), loadHero(slug)]).then(([project, Hero]) => { if (live) setState({ project, Hero }) }).catch(() => {})
    return () => { live = false }
  }, [slug])
  return state
}

function Feature({ slug, language, large }: { slug: string; language: Language; large?: boolean }) {
  const loaded = useProject(slug)
  const c = (value: string) => chromeText(value, language)
  if (!loaded) return large ? <div className="feature feature-large" aria-busy="true" /> : null
  const { project, Hero } = loaded
  const href = `${import.meta.env.BASE_URL}${slug}/`
  return <section className={`feature${large ? ' feature-large' : ''}`} aria-labelledby={`feature-${slug}`}>
    <h2 id={`feature-${slug}`}><a href={href}>{pick(project.question, language).value}</a></h2>
    <p className="feature-answer">{pick(project.answer, language).value}</p>
    {large && Hero && <div className="feature-hero"><Hero project={project} language={language} /></div>}
    <p><a className="feature-link" href={href}>{c('Read the full page')}</a></p>
  </section>
}

export function Home({ language }: { language: Language }) {
  const c = (value: string) => chromeText(value, language)
  const base = import.meta.env.BASE_URL
  const about = metas.some(meta => meta.slug === 'blue-lightning' && meta.listed) ? `${base}blue-lightning/` : `${base}#about`
  return <div className="home project-page">
    <header className="home-intro">
      <h1>Questions about schools, families and the deep past, answered with models you can run and check.</h1>
      <p className="home-byline">Dr. Trey Menefee</p>
    </header>
    <Feature slug="guangzhou" language={language} large />
    <Feature slug="pinnacle-point" language={language} />
    <Feature slug="cumulative-knowledge" language={language} />
    {shelves.map(shelf => <section key={shelf.id} className="wide home-shelf" id={`home-${shelf.id}`}>
      <h2><a href={`${base}#shelf-${shelf.id}`}>{c(shelf.label)}</a></h2>
      <p className="shelf-blurb">{shelf.blurb}</p>
      <EntryList entries={entries.filter(entry => entry.shelf === shelf.id)} language={language} />
    </section>)}
    <section className="home-coming">
      <h2>{c('Coming')}</h2>
      <ul className="coming-list">{coming.map(item => <li key={item.id}><span className="coming-question">{item.question}</span> <span className="coming-status">{item.status} Write-up in progress.</span></li>)}</ul>
    </section>
    <section className="home-run">
      <h2>{c('Run the code yourself')}</h2>
      <p>Every result here comes from code, and the code is on <a href="https://github.com/TreyModels/atlas-worlds">GitHub</a>: read it, rerun it, change an assumption. Download kits you can hand to ChatGPT, Claude, Kimi or DeepSeek are coming, page by page.</p>
    </section>
    <section className="home-about">
      <h2>{c('Why I model')}</h2>
      <p>AI tools agree with almost anything you tell them. A model that runs does not: it gives the same answer whoever asks, and it can tell you that you were wrong. <a href={about}>Blue Lightning</a> is the story of how a fish in a jar started this.</p>
    </section>
  </div>
}
