import csv
from pathlib import Path
import pandas as pd
root=Path.home()/'code/atlas-wt-massmech-dec30/research'
d=pd.read_csv('studies.csv').fillna('')
routes={
'policy reports':'guarantees implementation law stage-mechanisms',
'exposure and school operations':'joint_counts trajectories qualified_support stage_staff repeaters return_paths grade_support tracks pattern-comparison',
'funding or consumption':'primary_aid different_cuts consumption spending-offsets external_spending stage_aid budget_share growth',
'wealth and survey comparisons':'competition-dec30 constant-odds-01 dhs-advantage dhs-positional-competition dhs-saturation dhs-wealth-transitions wealth-definition-audit-dec26',
'labour and hiring':'ilo-matrix philippines-jobs philippines subic-occupations vacancy-history applicant_competition applicants degree_signals employer_module hiring_reasons job_reports dual_training paid_time teacher_authority',
'published studies and institutions':'oecd-admissions thresholds offers_trials apprenticeships conditions earnings_information admissions objectives policy_rank school_choice paid_lessons registration_costs legibility households first-round',
'cohorts, entry and attainment':'birth_clock graduates mobility_support entrant-coverage district-cohorts-dec26 entry-duration entry-validation entrant-forecast frozen-canada nine-systems shrinking-cohorts comparative-transitions-dec26 cross-level-dec26 upper-tertiary-direction upper-secondary-mechanisms-dec26 secondary-followup-dec26 survey-attendance',
'structural trends':'electricity sector_dates education-onset education-sequence global-history-dec26 health-chain infrastructure-trajectories mortality-rivals pair-origins-dec26 road-coverage rural-reach state-coherence state-coherence-three global-goals-dec26 outcome-matrix household historical spending-growth-dec26 surplus-actors-dec26 development-bundle development-stress dyads-triads empirical-tests',
'forecast, simulation or verification':'audit feasibility pilot regional-alternatives diagnostics-dec29 injection-dec29 demand-recovery recovery-four sustained-expansion persistence-hysteresis motor-test simulation countries history modernization-pilot modernization-simulation public-health-simulation sequence-robustness masseng-standup astra-review observed-audit overnight-matrices seven-systems-dec26 backcast-followup independent-anchors direction-111',
'paper or index':'eight-studies four-tests global-drafts latex reader-revision review-revision review surplus-motor council-dec30 MASSMECH overnight-research-2026-12-23 mass-schooling-figures checks'}
mapping={k:v for v,keys in routes.items() for k in keys.split()}
new={'joint_counts':'pauses.csv','trajectories':'estimates.csv; extensions.csv; pauses.csv','guarantees':'estimates.csv; focused.csv; cross.csv; survey_did.csv','primary_aid':'extensions.csv','different_cuts':'funding_reversals.csv','spending-offsets':'funding_gaps.csv','consumption':'cross.csv','repeaters':'primary.csv','stage-mechanisms':'estimates.csv; cross.csv','competition-dec30':'survey_did.csv','progression-dec30':'cross.csv','electricity':'extensions.csv (population access only)','qualified_support':'extensions.csv (teacher density only)'}
notes={'policy reports':'Check effective dates and affected grades against local law. Reported duration alone provides a comparison date.',
'exposure and school operations':'Use changes as descriptive comparisons. A pause or staffing change is an outcome of the system.',
'funding or consumption':'Compare recorded changes by level or year. A cut or payment change may respond to previous expansion.',
'wealth and survey comparisons':'Check programme consistency, age range, initial gaps and exposure dates. Repeated surveys do not follow the same children.',
'labour and hiring':'Check actual application or hiring records, qualifications and dates. Vacancies and aggregated employment do not identify the same individuals.',
'published studies and institutions':'Preserve the original assignment and comparison. Do not recast trial, cutoff or single-year records as panel interventions.',
'cohorts, entry and attainment':'Check cohort timing, grade definitions and repeaters. Dated counts alone provide no untreated group.',
'structural trends':'Check coverage and trends before interpreting a dated change. Many exposures are outcomes or share common drivers.',
'forecast, simulation or verification':'Use as a benchmark, diagnostic or simulation, not an independent observed policy change.',
'paper or index':'Trace to source study and avoid counting manuscript versions as replications.'}
rows=[]
for item in d.itertuples():
    path=Path(item.study)
    name=path.name
    area=mapping.get(name,'source review')
    if name.isdigit():area='paper or index'
    if 'progression-dec30' in item.study:area='cohorts, entry and attainment' if name in ['cohorts','feedback'] else 'labour and hiring'
    if name=='history' and 'education-onset' in item.study:area='structural trends'
    note=notes.get(area,'Check the source for a dated intervention, an untreated comparison and pre-period records.')
    result=new.get(name,'')
    if 'progression-dec30' in item.study:result='cross.csv' if name=='labour' else ''
    if name=='competition-dec30':result='survey_did.csv (new WIDE extraction)'
    if name=='electricity':note='National electricity access is a different measure from school connections. The earlier school data lack regular pre-periods.'
    if name=='stage_aid':note='Four-stage staffing coverage is sparse. Use the audited primary payments instead.'
    if name=='return_paths':note='The peak versus trough comparison needs two complete, distinct histories. The pause comparison has a different estimand.'
    if name=='guarantees':note='Use only agreeing UIS releases, persistent changes and stable comparators. The report year may differ from implementation.'
    if name=='law':note='Tuvalu illustrates why a report change can be a coding change rather than a new law.'
    if name=='different_cuts':note='A change in the household growth gap can accompany a reversal without covering the public cut.'
    if name=='primary_aid':note='Check staffing growth before payment changes and after them. Aid increases and declines are not randomized.'
    rows.append([item.study,area,result,note])
pd.DataFrame(rows,columns=['study','area','new_result','interpretation']).to_csv('design_audit.csv',index=False)
print(pd.Series([r[1] for r in rows]).value_counts())
print([r[0] for r in rows if r[1]=='source review'])
