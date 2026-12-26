// The beginner-first template every project page uses. Section order is fixed:
// question, why it's a question, what others found, how it works, scenarios, why it matters,
// what we're unsure about, run it yourself, explore, read more, what changed.
import type { ComponentType, ReactNode } from 'react'
import type { Language } from '../types'
import { RunItYourself } from './blocks/RunItYourself'
import { ScenarioCompare } from './blocks/ScenarioCompare'
import { chromeText, pick } from './text'
import type { Link, Project, Text } from './types'
import './project.css'

export type HeroComponent = ComponentType<{ project: Project; language: string }>

export function ProjectPage({ project, Hero, language }: { project: Project; Hero: HeroComponent | null; language: Language }) {
  let fallback = false
  const p = (text: Text) => { const picked = pick(text, language); fallback ||= picked.fallback; return picked.value }
  const c = (value: string) => chromeText(value, language)
  const section = (title: string, body: ReactNode, className = '') => <section className={className}><h2>{c(title)}</h2>{body}</section>
  const links = (items: Link[]) => <ul className="project-links">{items.map(item => <li key={item.href}><a href={item.href}>{p(item.label)}</a></li>)}</ul>

  const body = <>
    {section('Why is this a question?', <p>{p(project.why)}</p>)}
    {section('What others found', <ul className="literature">{project.literature.map(item =>
      <li key={item.who + item.year}><span className="lit-who">{item.href ? <a href={item.href}>{item.who} ({item.year})</a> : `${item.who} (${item.year})`}</span> {p(item.claim)}</li>)}</ul>)}
    {section('How the model works', <>
      <ol className="steps">{project.howItWorks.steps.map((step, i) => <li key={i}>{p(step)}</li>)}</ol>
    </>)}
    {project.scenarios && section('If you assume…', <ScenarioCompare scenarios={project.scenarios} language={language} />, 'wide')}
    {section('Why it matters', <p className="matters">{p(project.matters)}</p>)}
    {section('What we’re unsure about', <ul className="unsure">{project.unsure.map((item, i) => <li key={i}>{p(item)}</li>)}</ul>)}
    {project.kit && section('Run it yourself', <RunItYourself kit={project.kit} language={language} />)}
    {project.explore.length > 0 && section('Explore', links(project.explore))}
    {project.readMore.length > 0 && section('Read more', links(project.readMore))}
    {(project.changelog.length > 0 || Boolean(project.corrections?.length)) && section('What changed', <>
      {project.corrections && project.corrections.length > 0 && <div className="corrections"><h3>{c('What we got wrong before')}</h3><ul>{project.corrections.map((item, i) =>
        <li key={i}>{p(item.what)}: <s>{item.old.display}</s> → <strong>{item.new.display}</strong> <time>{item.date}</time></li>)}</ul></div>}
      <ul className="changelog">{project.changelog.map((item, i) => <li key={i}><time>{item.date}</time> {p(item.text)}</li>)}</ul>
    </>, 'quiet')}
  </>
  const question = p(project.question)
  const answer = p(project.answer)

  return <article className="project-page" lang={language}>
    <header className="project-intro">
      <h1>{question}</h1>
      {fallback && <p className="fallback-note" lang="zh-Hans">本页暂只有英文版。 <span lang="en">This page is in English for now.</span></p>}
      <p className="project-answer">{answer}</p>
    </header>
    {Hero && <div className="project-hero"><Hero project={project} language={language} /></div>}
    {body}
  </article>
}
