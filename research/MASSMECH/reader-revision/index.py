"""Build the paper-to-source index, checking that each referenced input exists in Git."""
import csv
import re
import subprocess
from argparse import ArgumentParser
from pathlib import Path
from docx import Document

p=ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('docx',type=Path);args=p.parse_args()
root=args.repo.resolve()
here=Path(__file__).resolve().parent
h='../../overnight-research-2026-12-23/'
f=h+'mass-schooling-figures/'
groups=[]
def section(topic,links):
    formatted=[]
    for label,target in links:
        if target.startswith('https:'):
            formatted.append(f'[{label}]({target})')
            continue
        # Resolve paths against the eventual release directory regardless of the staging location.
        physical=root/'research/MASSMECH/reader-revision'/target if target.startswith('..') else here/target
        if target.startswith('..'):
            relative=physical.resolve().relative_to(root)
            subprocess.run(['git','-C',str(root),'cat-file','-e','HEAD:'+str(relative)],check=True)
        else:
            assert physical.is_file(),physical
        formatted.append(f'[{label}]({target})')
    groups.append((topic,' · '.join(formatted)))

section('Historical series, income thirds, Figure 1 and Table A1',[
('Historic cells and source labels',h+'global-history-dec26/historical_cells.csv'),('income thirds',h+'global-history-dec26/income_growth.csv'),('construction and source URLs',h+'global-history-dec26/inputs.json'),('construction code',h+'global-history-dec26/history.py'),('figure code','../review-revision/analysis.py')])
section('First spells, order, sources, earlier versus later search and fertility timing',[
('original rule',h+'education-onset/history/history.py'),('parent spell ledger',h+'education-onset/history/episodes.csv'),('new source and sensitivity code','history.py'),('female source labels','female-source-labels.csv.gz'),('every date and disposition','historical-starts.csv'),('sensitivity counts','historical-sensitivity.csv'),('source chart','https://barrolee.github.io/BarroLeeDataSet/LeeLee/LeeLee_enroll_source.pdf')])
section('Global targets, income growth at long lags and source comparisons',[
('country selection and timing code',h+'global-goals-dec26/analysis.py'),('goal dates',h+'global-goals-dec26/goal_timing.csv'),('alternative dates',h+'global-goals-dec26/neighbor_dates.csv'),('economic series and windows',h+'global-goals-dec26/economy.py'),('directional estimates',h+'global-goals-dec26/economic_directions.csv'),('reproduction instructions',h+'global-goals-dec26/REPRODUCE.md')])
section('State funding, source bounds, early wages and firms, Table A5',[
('policy dates and code',h+'surplus-actors-dec26/historical_state.py'),('dated crossings',h+'surplus-actors-dec26/state_crossings.csv'),('matched comparisons',h+'surplus-actors-dec26/funding_controls.py'),('coverage calculation',h+'surplus-actors-dec26/timing_coverage.py'),('coverage results',h+'surplus-actors-dec26/origin_coverage.csv'),('named-source rows',f+'funding_provenance.csv'),('checks',f+'final_checks.py')])
section('Matched 50% crossings, Figure 2 and Table A2',[
('case and comparator construction',f+'analyze.py'),('all cases',f+'threshold_cases.csv'),('common cases',f+'threshold_common_cases.csv'),('source robustness','../review-revision/threshold_sensitivity.py'),('country sensitivities','../review-revision/threshold-jumps.csv'),('figure code','../review-revision/analysis.py')])
section('Overlap of the two 160-system samples, staffing dates and forecast error', [
('code', 'sample_checks.py'), ('joint membership by country','sample-membership.csv'), ('computed counts and error change','sample-checks.csv')])
section('Table 1, age adjustment, staffing and reverse primary-completion checks',[
('annual input',h+'cross-level-dec26/annual_panel.csv.gz'),('construction, units and provider files',h+'cross-level-dec26/methods.json'),('model code',h+'cross-level-dec26/analyze.py'),('estimates',h+'cross-level-dec26/estimates.csv'),('weight and staffing checks',f+'flow_weights_staff.csv'),('timing data and draws',f+'direction-111'),('reverse tests',f+'direction-111/estimates.csv')])
section('Figure 3, fixed samples, both imputation models and reported-only comparison',[
('reanalysis','intake.py'),('all estimates','intake-estimates.csv'),('system/year records','intake-windows.csv.gz'),('plot','figures.py'),('archived intake model',f+'observed-audit/intake_mi.py'),('draws without secondary rolls',f+'direction-111/prepare.py')])
section('Forecast of final-primary intake and lower-secondary rolls',[
('scoring rule','../empirical-tests/mechanism-rule.md'),('fit and scoring code','../empirical-tests/test_mechanisms.py'),('every prediction and loss','../empirical-tests/mechanism_cases.csv'),('loss contrasts','../empirical-tests/mechanism_scores.csv')])
section('Upper secondary to tertiary, graduate and actual entrant records',[
('linked flows',f+'upper-tertiary-direction'),('OECD national intake and offer results',f+'oecd-admissions/system-results.csv'),('OECD computation',f+'oecd-admissions/analyze.py')])
section('17 paired systems, staffing, headcounts, Table A8 and country histories',[
('selection script',h+'astra-review/bundle/compare.py'),('matched systems',h+'astra-review/bundle/pairs_school_year.csv'),('denominator calculation',h+'secondary-followup-dec26/headcounts.py'),('all comparisons',h+'secondary-followup-dec26/paired_headcounts.csv'),('actor code',h+'pair-origins-dec26/analyze.py'),('exact-date comparisons',h+'pair-origins-dec26/pair_differences.csv'),('common-offset comparisons',h+'pair-origins-dec26/common_offset_pairs.csv'),('Botswana and Namibia source links',h+'pair-origins-dec26/source_events.csv')])
section('Flat or shrinking cohorts and the upper-secondary entry rule',[
('original 29 and country changes',f+'shrinking-cohorts'),('frozen rule and scoring',f+'entry-validation/PROTOCOL.md'),('score script',f+'entry-validation/score.py'),('all 160',f+'entry-validation/systems.csv'),('register checks',f+'entry-validation/matched_registers.csv')])
section('Near universality and Figure 4',[
('earlier versus near-threshold windows',h+'pair-origins-dec26/universal_windows.csv'),('selection',h+'pair-origins-dec26/analyze.py'),('common 160-system panel',h+'seven-systems-dec26/matched_stage_systems.csv'),('plot',f+'figures.py')])
section('Fee abolition and Figure 5',[
('WDI panel','inputs/e8_primary_ger_panel.csv'),('fee dates','inputs/fee_dates.csv'),('region codes','inputs/wdi_region_map.csv'),('original curve and intervals','inputs/e8_event_SE.PRM.ENRR_verified8.csv'),('new analysis','fees.py'),('individual donors','fee-country-donors.csv'),('all baselines and intervals','fee-estimates.csv'),('annual contrasts','fee-event-times.csv'),('plot','figures.py'),('original event study','https://github.com/TreyModels/atlas-worlds/tree/fb8b67e7/research/records/2026-11-25-e6e8-sequencing'),('placebo scripts, assignments and assumptions','https://github.com/TreyModels/atlas-worlds/tree/fb8b67e7/research/records/2026-11-25-e8-fisher-ri')])
section('Households, employers, state, Table 2 and sensitivity checks',[
('original source retrieval',h+'surplus-actors-dec26/fetch.py'),('actor specifications',h+'surplus-actors-dec26/modern.py'),('actor estimates',h+'surplus-actors-dec26/modern_estimates.csv'),('spending and earnings calculation',f+'family_budget.py'),('spending contrasts',f+'family_budget_estimates.csv'),('repeated firms',f+'overnight-matrices/employer_repeat.R'),('16 firm results',f+'overnight-matrices/employer_repeat.csv'),('pay comparisons',f+'markets_premium_checks.csv'),('contemporaneous pay ratios',h+'surplus-actors-dec26/family_wages.csv')])
section('Credential floors and education of people already employed',[
('occupational measurement and construction',f+'relational_floor.py'),('rank comparisons',f+'overnight-matrices/floor_timing.R'),('eight systems and dates',f+'overnight-matrices/floor_timing_systems.csv'),('results',f+'overnight-matrices/floor_timing.csv')])
section('Women’s education, births and completion in younger cohorts',[
('source hashes and access paths',f+'feedback_inputs.json'),('cohort construction and models',f+'feedback.py'),('national observations',f+'feedback_pairs.csv'),('estimates',f+'feedback_estimates.csv'),('child population check',f+'youth_count_changes.csv')])
section('ILOSTAT, 66 signals, data coverage and farming',[
('source catalogue and results','../ilo-matrix/README.md'),('screen code','../ilo-matrix/matrix.py'),('all fitted cells','../ilo-matrix/matrix.csv.gz'),('66-hit fixed-family audit','../ilo-matrix/observed-hits'),('masked values','../ilo-matrix/imputation_validation.csv.gz'),('farming code','../ilo-matrix/farming.py'),('counts and shares','../ilo-matrix/farming_latest_pairs.csv')])
section('Figure 6, Tables A3, A6 and A7, growth, wages, tax and complexity',[
('data construction and units',h+'global-goals-dec26/economy.py'),('baseline comparisons, moments and intervals',f+'dynamics.py'),('all specifications',f+'dynamics_results.csv'),('16-test families',f+'dynamics_family.csv'),('textbook sensitivity audit',f+'textbook_audit.py'),('main corrected family',f+'textbook_macro_family.csv'),('figure input','../review-revision/figure6-estimates.csv'),('figure code','../review-revision/analysis.py'),('tax common sample',f+'fiscal_common_windows.csv'),('fiscal and timing checks',f+'final_checks.py')])
section('ECI reporting coverage, long lag, and missing-calendar simulation',[
('sample decomposition',f+'outcome-matrix/eci-support/compare.py'),('windows',f+'outcome-matrix/eci-support/windows.csv'),('mask simulation',f+'outcome-matrix/eci-support/mask_test.py'),('mask estimates',f+'outcome-matrix/eci-support/mask_results.csv')])
section('Adult productivity ranks and growth forecasts',[
('GDP per employed person and attainment rank code',f+'outcome-matrix/productivity/test_productivity.py'),('attainment inputs',f+'outcome-matrix/rank-entry/stocks.csv'),('productivity inputs',f+'outcome-matrix/productivity/productivity.csv.gz'),('paired direction test','../empirical-tests/test_paired_ranks.py'),('paired results','../empirical-tests/paired_ranks.csv'),('forecast code','../empirical-tests/forecast_productivity.py'),('forecast results','../empirical-tests/forecast_summary.csv')])
section('Eleven budget pairs, Figure A1 and Table A4',[
('source files and variables',h+'spending-growth-dec26/methods.json'),('matching code',h+'spending-growth-dec26/compare.py'),('pairs',h+'spending-growth-dec26/pairs.csv'),('period and deletion diagnostics',f+'budget_periods.csv'),('deletion results',f+'budget_influence.csv'),('plot',f+'figures.py')])
section('Household and local reform evidence quoted from authors',[
('Uganda reform and primary series',h+'comparative-transitions-dec26/fee_inputs.json'),('Colombia source contrast',h+'comparative-transitions-dec26/colombia_contrast.py'),('Colombia values',h+'comparative-transitions-dec26/colombia_contrast.json'),('local studies and original sources',h+'surplus-actors-dec26/external_cases.csv')])
section('Exploratory fits, selection, unresolved leads and historical versions',[
('first original ledger','https://github.com/TreyModels/atlas-worlds/tree/9363079cb4d89b073de708ee520ef3b1c3affb22/research/records/2026-11-23-corr-battery'),('second original ledger','https://github.com/TreyModels/atlas-worlds/tree/1152cec669e9de6db03d2b326fc95e8e2fda05de/research/records/2026-11-23-grouping-multiverse-400'),('corrected search scripts and results',h+'historical/grouping_full'),('28-lead audit','../empirical-tests/audit-28.md'),('observed and imputed archive',f+'observed-audit/REPRODUCE.md'),('previous review and plots','../review-revision/README.md')])

doc=Document(args.docx)
with (here/'reported-tables.csv').open('w') as handle:
    writer=csv.writer(handle);writer.writerow(['table_in_document_order','row','column','printed_value'])
    for i,table in enumerate(doc.tables,1):
        for j,row in enumerate(table.rows,1):
            for k,cell in enumerate(row.cells,1):writer.writerow([i,j,k,cell.text])
with (here/'reported-passages.csv').open('w') as handle:
    writer=csv.writer(handle);writer.writerow(['section','paragraph_in_document','printed_text'])
    heading='Title'
    for i,para in enumerate(doc.paragraphs):
        if para.style.name.startswith('Heading'):heading=para.text
        if heading=='References':break
        if re.search(r'[0-9]',para.text):writer.writerow([heading,i,para.text])
table='\n'.join(f'| {k} | {v} |' for k,v in groups)
(here/'RESULTS.md').write_text('# Results, code and sources by manuscript section\n\nThe two exports record what appears in print: [table cells](reported-tables.csv) and [passages containing numerals](reported-passages.csv). Use the source rows below to check an estimate or repeat the analysis. Values taken from other authors are attributed in the paper and its references.\n\n| Result | Inputs, method and outputs |\n|---|---|\n'+table+'\n')
