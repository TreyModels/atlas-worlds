from pathlib import Path
import numpy as np,pandas as pd
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
from scipy.stats import false_discovery_control
out=Path('review')
files=['panel','extra','wealth','donors','further','checks','coverage']
d=pd.concat([pd.read_csv(out/(file+'.csv')).assign(table=file) for file in files],ignore_index=True)
d.loc[(d.ID=='M053')&d.contrast.str.contains('loss|survival|repeat'),'ID']='M051'
d.loc[(d.ID=='M052')&d.contrast.str.contains('eduout|attend|survey'),'ID']='M053'
d.loc[(d.ID=='M051')&d.contrast.str.contains('gross rise'),'ID']='M052'
d=d.drop_duplicates(['ID','contrast','unit','sample','kind','method']).copy()
assert np.allclose(d.did.dropna().loc[d.pre_gap.notna()],(d.post_gap-d.pre_gap).dropna())
q=pd.concat([pd.read_csv(out/(file+'_support.csv')).assign(table=file) for file in ['extra','wealth','donors','further','checks','coverage']],ignore_index=True)
q=pd.concat([q,pd.read_csv(out/'support.csv').assign(table='panel')],ignore_index=True)
q.loc[(q.ID=='M053')&q.contrast.str.contains('loss|survival|repeat'),'ID']='M051'
q.loc[(q.ID=='M052')&q.contrast.str.contains('eduout|attend|survey'),'ID']='M053'
q.loc[(q.ID=='M051')&q.contrast.str.contains('gross rise'),'ID']='M052'
d['q_bh']=np.nan
d['holm']=np.nan
for _,g in d.dropna(subset=['p']).groupby('ID'):
    d.loc[g.index,'q_bh']=false_discovery_control(g.p)
    ix=g.p.sort_values()
    d.loc[ix.index,'holm']=(ix*np.arange(len(ix),0,-1)).cummax().clip(upper=1)
d.to_csv(out/'estimates.csv',index=False,float_format='%.9g')
q.to_csv(out/'small_groups.csv',index=False)
notes={}
for line in Path('review_notes.txt').read_text().splitlines():
    ids,source,detail=line.split('|')
    for i in ids.split():notes[int(i)]=(source,detail)
a=pd.read_csv('checklist/checklist.csv')
more={
1:'First-grade stock includes repeaters. No direct national first-time intake measure.',
2:'First sustained observed rise is a recent panel event, not historical onset.',
3:'Lower gross enrolment is a stock. Check adjacent-level entry separately.',
4:'Tertiary enrolment and gross participation, without direct graduation data.',
5:'Female cohort attainment comparisons have only six controls. No historical onset contrast.',
11:'The growth comparison starts during the prior rise. Use pause_did for a separate baseline before that rise.',
12:'Recovery in pupil levels and rates, not a measure of return to the old peak.',
13:'Staff per child is a capacity measure. No causal claim for recruitment.',
14:'90% gross enrolment is a comparison threshold. Age-specific universality is unobserved.',
15:'The available measure is the total stock, without first-time entrants.',
16:'Population direction is measured before the pause. Compare the separate subsequent population split.',
17:'Three-year checks. Longer-horizon evidence is incomplete.',
18:'Gross rates include overage pupils. Counts are available without age-specific attendance.',
19:'Relative pay measured from employee earnings. No direct household investment measure.',
20:'Growth at the preceding stage is a completion measure. It is not a measure of pressure.',
21:'Changing public expenditure is compared among rising systems. Budget decisions can respond to demand.',
22:'Birth counts aligned to the official age band, grade-one stock and repeaters. New entrants not observed.',
23:'Age cohort changes do not measure the number of classrooms.',
24:'Staff and budget counts are available. Funding per child is only partly covered.',
25:'First observed sustained fertility decline. No 20-year comparison clears the minimum support rule.',
26:'Grade-one stock as proxy. Age at entry is unavailable.',
27:'Completion and staffing outcomes. No direct measure of spare places.',
28:'No individual teacher transfer records.',
29:'Primary-age population share is a proxy for dependency. Full dependency ratio unavailable.',
30:'Resident minus birth count changes include mortality and source differences. Migration is not isolated.',
31:'Direct structure changes in further.csv. The earlier compulsory-years proxy is separate. Constant-cycle reconstruction requires grade counts.',
33:'Attainment crossing at age 20–24. The early birth measure includes years before schooling was measured.',
34:'Age-group births distinguish postponement from lifetime births. No individual birth histories.',
35:'Female and male changes overlap. The contrast takes the larger gain as exposure.',
36:'National policy changes without sex-specific eligible cohort assignment.',
37:'Total fertility only. No adolescent or age-specific fertility in the annual panel.',
38:'Total fertility only. No observation of postponement or subsequent catch-up.',
39:'Later completion growth and pupil growth use identical histories within each outcome.',
40:'Births at ages 25–39 and later school completion measured in different generations. The timing is approximate.',
41:'Under-five mortality is a proxy. The infant-specific series is missing.',
45:'WIDE transition comparison has only three controls. Pupil stock and gross enrolment results are proxies.',
46:'WIDE transition comparison has only two controls. See grade_accounting for three country cases.',
47:'Tertiary stock and estimated pool only. No application or admission counts.',
48:'Gross enrolment is a proxy for access. Expansion may itself follow earlier completion.',
49:'Total pupils only. Grade-specific accounting is available for three countries.',
50:'Nonrepeaters include pupils in all primary grades. No individual advancement histories.',
51:'Grade-one loss and non-survival are proxies. Direct dropout histories unavailable.',
52:'Completion proxies only. No age-at-entry or overage series.',
53:'WIDE out-of-school shares and higher attendance are available. No days or exam participation.',
54:'The national stock test uses the same dated age changes. Grade-level flows are separate accounting evidence.',
60:'Use staffing.csv for identical histories across staff, pupils, age and pupil–teacher ratios.',
61:'Pupils per teacher measure staffing intensity, not class size.',
62:'The exposure includes pupil changes, so the contemporaneous ratio is partly mechanical.',
63:'Stage counts cannot distinguish individual transfers.',
64:'Qualified shares and completion, without common learning tests.',
71:'Secondary expenditure combines both secondary levels.',
72:'Spending per official-age child in coverage.csv. Secondary spending uses both secondary age bands. The budget_pc series uses all residents.',
73:'Public accounts record education priority. No payroll or capital breakdown.',
74:'Domestic education budget is a proxy for fiscal capacity. No fixed-share revenue shock.',
75:'Tax share and compulsory duration only. Free years in the separate policy table.',
76:'Tax shares and income move together. Compare matched starting levels before interpreting.',
77:'Counts and completion only. Fees and direct dropout are missing.',
78:'Growth after the cut, not return to the earlier peak.',
79:'Tax per person proxy. No 25-year follow-up with a baseline.',
80:'Tax share, income and productivity. No direct taxable earnings or 25-year result.',
81:'Administrative jobs are not the public wage bill. Long horizons have few systems.',
86:'Explicit zeros in government accounts, not zero donor flows.',
87:'Only observed transitions from zero to positive funding count.',
88:'Only observed transitions from positive to zero funding count.',
89:'The audited annual primary aid comparison is separate from the three-year donor series.',
90:'Stage-specific disbursements. No lower-secondary matched series with sufficient coverage. Outcomes are stocks.',
91:'Donor money can bypass recipient budgets.',
92:'Net aid requires reporting of both scholarship categories. Missing amounts are not zero.',
93:'Stable domestic budget proxy instead of stable total revenue.',
100:'Use household and combined spending on identical dates. Small samples limit precision.',
101:'No primary versus secondary switching sample in the reversal file. Available primary versus tertiary comparison has four countries.',
102:'Four within-country reversals. A descriptive contrast without a population interval.',
103:'Recovery after cuts has few comparable periods.',
104:'Household expenditure covers all stages. School crowding is measured indirectly.',
105:'Gross participation and private share. Consumption is national.',
106:'Household share of GDP rather than direct purchases, and private share instead of private gross enrolment.',
115:'Jobs are the employment share in agriculture. A decline can also reflect growth elsewhere.',
116:'Nonfarm share available in historical sector data. No occupational entry records.',
117:'Five exposed countries with nonfarm output growth and no corresponding job growth.',
118:'Urbanisation is a national share, not a school catchment measure.',
119:'Wage employment is a share of total employment.',
120:'Administrative jobs proxy state reach. No direct public recruitment records.',
121:'Productivity and budget changes can respond to schooling.',
122:'GDP per person, staffing and enrolment are observed together.',
123:'Consumption growth relative to GDP. Household effort is an all-level measure.',
124:'Occupational change is a national share, not a transition by the same workers.',
125:'Employment and tax shares. No full industry breakdown.',
126:'Skilled work among upper-secondary holders, pay premium and productivity. No complete wage distribution.',
130:'Employee work by educational level. No employer rule changes observed.',
131:'Same-source employee wages for higher attainment. Sparse samples, no direct link to pupil cohorts.',
132:'Expected employee earnings assign zero employee pay outside paid work. Self-employment income excluded.',
133:'Old-level pay and access only. Adjacent-level wage premiums are separate measures.',
134:'Occupations are measured for employed workers. Prime-age occupation measures are bounds.',
135:'Nonemployee work includes other categories besides self-employment.',
136:'Employment outcomes do not all separate unemployment from labour-force exit.',
137:'All ages and prime ages available. Young entrants require separate age-specific coverage.',
138:'Prime-age occupational bounds are not directly observed occupation by age and education.',
139:'Pay premiums and subsequent investment. No observation of individual motives.',
146:'Threshold crossings are exploratory. Some wealth-level pairs lack sufficient countries.',
147:'Wealth gains do not identify household responses. Starting levels differ.',
148:'Catch-up is defined using annual change in the bottom three quintiles relative to Q5.',
149:'Both scales use repeated cross-sections. Same-group overlap and starting levels matter.',
150:'Richest-minus-poorest changes compare quintile positions rather than the same families.',
151:'Observed persistence in survey panels. No direct measurement of losses among the same children.',
152:'Baseline split at 5%. The gap-reversal analysis in Paper 01 is a separate comparison.',
153:'High baseline completion is a ceiling check. Simulated counterfactuals are separate.',
154:'Programme changes are confounded with country and date. Use within-programme checks.',
155:'The non-overlap and shared-date samples differ. Do not interpret their difference as a programme effect.',
156:'Only four controls in the combined first-rise comparison, three in DHS and none in MICS. No estimate.',
173:'Legal extension compared with unchanged years. Implementation is not observed.',
174:'Free years are formal guarantees. Costs actually paid are not measured.',
175:'Joint extension versus compulsory only. Household GDP share is a broad measure.',
176:'Coverage is assessed using the prior free guarantee.',
177:'Reported eight-to-nine transitions with stable comparison laws.',
178:'Compare crossing rates at nine years with neighbouring thresholds. The 2015 recommendation was common to all systems.',
185:'National electricity access does not identify electrification of schools.',
186:'DPT coverage and completion only. No linked individual attendance.',
187:'National schooling and state-service changes can share development drivers.',
188:'Prior national electricity coverage is a reach proxy. Direct registration evidence is separate.'}
design=[
'Primary staffing placebo before recruitment was +0.99 log points, interval −0.96 to +2.93. Prior pupil growth already differed.',
'Country sign resampling under the null used 9,999 draws. Exposure histories were not randomized.',
'Same-region-year comparison for primary pupils was −3.95 log points, versus −4.22 by year alone.',
'Matching on starting levels, previous growth and log income gave −2.95 log points for primary pupils.',
'First eligible interval only gave −2.43 log points, interval −6.58 to +1.72.',
'Repeated changes are reversible. Policy controls are locally stable, with no guarantee of never-treated status.',
'One-, five- and ten-year windows were tested. The three-year estimate is the reference.',
'Same-history staffing results require all four dates. Reported support varies by endpoint.',
'Staff and pupil series exclude flagged endpoints. Compare the broader prior matrix with caution.',
'Indonesia grade accounting changes with the source vintage. Preserve both reported histories.',
'Equal-country estimate −4.22. Weighting exposed systems by population gives +2.91. Controls still match calendar years.',
'Separate income-group estimates require both groups. Low-income support is often sparse.',
'Independent-history comparison exists in Study 06. These new panels share global shocks.',
'Primary pupil estimate ranged from −4.58 to −3.96 dropping one country at a time. Region exclusions are in further.csv.',
'Compare population and other levels alongside staffing. Demographic change is an important competing explanation.',
'Intervals use country scores and the smaller arm for degrees of freedom. No intervals below eight countries per arm.',
'Holm and BH adjusted values are calculated within checklist IDs. The search remains exploratory.',
'Survey programme and calendar splits are sensitivity checks. Previously inspected histories are not independent validation.',
'Prior competition simulations address ceilings and shared dates. The current non-overlap sample is smaller.',
'Staffing identity verified on identical dates. Grade accounting separately reconstructs expected later grades.']
for i,s in enumerate(design,221):notes[i]=('sensitivity.csv, further.csv, estimates.csv',s)
for i,rec in a.iterrows():
    n=int(rec.ID[1:])
    m=d[d.ID==rec.ID]
    h=q[q.ID==rec.ID]
    source,why=notes.get(n,('estimates.csv',more.get(n,'')))
    assert why,rec.ID
    if n in [101,156]:status='Insufficient support'
    elif 221<=n<=240:status='Design review'
    elif n in [55,56,57,58,140,160,161,162,201,202,203]:status='Related evidence'
    elif len(m):status='Exploratory comparison'
    else:status='Missing records'
    a.loc[i,'Status']=status
    a.loc[i,'Evidence']=source
    a.loc[i,'Assessment']=why
    a.loc[i,'Estimates']=len(m)
    a.loc[i,'Intervals']=m.lo.notna().sum()
    a.loc[i,'Small groups']=len(h)
assert len(a)==268 and a.ID.is_unique
a.to_csv(out/'review.csv',index=False)
print(a.Status.value_counts().to_dict(),len(d),len(q),d.p.count())
print('Panel',a[a['First step']=='Panel first'].Status.value_counts().to_dict())
book=Workbook()
book.remove(book.active)
def sheet(name,f,widths,freeze='C2'):
    w=book.create_sheet(name)
    w.append(list(f.columns))
    for row in f.itertuples(index=False,name=None):
        w.append([None if pd.isna(x) else x for x in row])
    w.freeze_panes=freeze
    w.auto_filter.ref=w.dimensions
    w.sheet_view.showGridLines=False
    for i,width in enumerate(widths,1):w.column_dimensions[get_column_letter(i)].width=width
    for cell in w[1]:
        cell.fill=PatternFill('solid',fgColor='164453')
        cell.font=Font(bold=True,color='FFFFFF')
        cell.alignment=Alignment(vertical='center',wrap_text=True)
    w.row_dimensions[1].height=36
    if name=='Checklist':
        for j,row in enumerate(w.iter_rows(min_row=2),2):
            w.row_dimensions[j].height=76
            for cell in row:
                cell.alignment=Alignment(wrap_text=True,vertical='center')
                if j%2==0:cell.fill=PatternFill('solid',fgColor='E9F3F0')
    else:
        for row in w.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value,float):cell.number_format='0.0000'
    return w
sheet('Checklist',a[['ID','Status','Question','Assessment','Estimates','Intervals','Small groups','Compare','Measure before and after','Evidence','Research lead']],[10,26,32,65,13,13,13,51,51,36,36])
sheet('Estimates',d[['ID','contrast','sample','kind','method','unit','treated','controls','pre_gap','mid_gap','post_gap','did','lo','hi','p','q_bh','holm','events','comparisons','note','table']],[10,76,23,22,18,18,13,13,13,13,13,13,13,13,13,13,13,13,15,70,15])
sheet('Small groups',q[['ID','contrast','sample','kind','method','treated','controls','events','comparisons','note']],[10,78,24,22,20,13,13,13,14,70])
sheet('Staffing',pd.read_csv(out/'staffing.csv')[['contrast','sample','treated','controls','pre_gap','mid_gap','post_gap','did','lo','hi']],[60,15,15,15,15,15,15,15,15,15])
sheet('Donors',pd.read_csv(out/'donor_summary.csv'),[16,16,12,15,15,15,15,15,20,20])
sheet('Grade accounting',pd.read_csv(out/'grade_accounting.csv'),[18,38,12,15,15,15,15])
path=out/'MASSMECH-review.xlsx'
book.save(path)
assert load_workbook(path,read_only=True)['Checklist'].max_row==269
