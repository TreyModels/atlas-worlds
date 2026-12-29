"""Render the two-page results note, using only the archived summary tables."""
import csv
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from collections import Counter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont

base = Path(__file__).resolve().parent
def read(name):
    with (base/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def pct(r):
    val = Decimal(r['tail'])*100
    return str(val.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))+'%'


summary = {(r['scenario'],r['sample'],r['stat']):r for r in read('summary')}
freq = Counter()
for row in read('joint'):
    if row['scenario']=='half' and row['sample']=='MICS':
        freq[int(row['reversal_low'])+int(row['reversal_high'])] += int(row['frequency'])
assert sum(freq.values()) == 40000
assert sum(freq[k] for k in freq if k>=8) == 3496
assert summary['half','MICS','difference']['hits'] == '1453'
scores = {r['iso']:r for r in read('magnitude_cases') if r['survey']=='MICS' and r['reversal']=='True'}
mag = {(r['sample'],r['statistic'],int(r['divisor'])):r for r in read('magnitude')}
assert mag['MICS','at_least_1pp',2]['ge']=='171'
assert mag['MICS','mean_excess_pp',4]['ge']=='16'
assert any(r['sample']=='MICS' and r['divisor']=='2' and r['ge']=='0' for r in read('posthoc'))
names = dict(STP='São Tomé and Príncipe',TKM='Turkmenistan',BEN='Benin',COD='DR Congo',
             GNB='Guinea-Bissau',MLI='Mali',AFG='Afghanistan',TCD='Chad')
assert scores.keys()==names.keys()
fontdir = Path('/System/Library/Fonts/Supplemental')
S,B,T,Hd = 'Helvetica','Helvetica-Bold','Times-Roman','Times-Bold'
if all((fontdir/(f+'.ttf')).is_file() for f in ['Arial','Arial Bold','Georgia','Georgia Bold']):
    S,B,T,Hd='Arial','Arial Bold','Georgia','Georgia Bold'
    for name in (S,B,T,Hd):
        fm.registerFont(TTFont(name,str(fontdir/(name+'.ttf'))))
navy,ink,green,grey,rust,pale,rule=('#18364A','#233D4B','#09675E','#486070','#953E24','#EBF4F3','#C6D4D9')
W,H=A4
L,R=43,W-43
git='https://github.com/TreyModels/atlas-worlds/tree/'
folder='/research/MASSMECH/constant-odds-01'
link=git+'research/massmech-four-tests-dec29'+folder
freeze=git+'1f2bdeb0d279579db97f9220381258dae2365e83'+folder
wide='https://www.datocms-assets.com/41369/1779962350-wide_2026_apr_v2.csv'
c=canvas.Canvas(str(base/'Constant-odds-01.pdf'),pagesize=A4,invariant=1)
c.setTitle('Could survey error explain the reversals? | MASSMECH 01')
c.setAuthor('Dr. Trey Menefee')
def txt(x,y,t,f=S,z=10,co=ink,align='left',uri=None):
    t=str(t)
    w=fm.stringWidth(t,f,z)
    left=x-{'left':0,'right':w,'center':w/2}[align]
    assert left>=25 and left+w<=W-25, (left,w,t)
    c.setFillColor(HexColor(co));c.setFont(f,z);c.drawString(left,H-y,t)
    if uri:
        c.linkURL(uri,(left,H-y-2,left+w,H-y+z),relative=0)


def line(x,y,xx,yy,col=rule,w=.55):
    c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,H-y,xx,H-yy)


def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)


def dot(x,y,col,solid=True):
    c.setStrokeColor(HexColor(col));c.setLineWidth(1.5)
    c.setFillColor(HexColor(col if solid else '#FFFFFF'));c.circle(x,H-y,3.6,stroke=1,fill=1)


def para(y,t,limit,f=T,z=10.8,leading=15.4,co=ink,x=L,r=R):
    p=Paragraph(t,ParagraphStyle('p',fontName=f,fontSize=z,leading=leading,textColor=HexColor(co)))
    w,h=p.wrap(r-x,H)
    print(y, 'ends',round(y+h,1),'limit',limit)
    p.drawOn(c,x,H-y-h)
    assert y+h<=limit+.1, (y, h, limit)


def header(p,tag,title):
    txt(L,35,'MASSIFICATION AND ITS MECHANISMS     /     01',B,8.3,green)
    txt(R,35,tag,B,8.3,grey,'right')
    line(L,47,R,47,green,1.15)
    txt(L,82,title,Hd,20,navy)
    line(L,787,R,787)
    txt(L,805,'UNESCO WIDE',B,8.5,green,uri=wide)
    txt(L+86,805,'Frozen plans',B,8.5,green,uri=freeze)
    txt(L+161,805,'Data and code',B,8.5,green,uri=link)
    txt(R,805,'Dr. Trey Menefee     /     29 December 2026     /     '+str(p)+' of 2',S,8.6,grey,'right')


header(1,'THE ARITHMETIC OF EDUCATIONAL INEQUALITY','Could survey error explain the reversals?')
para(97,'From 2014 to 2019 the share of poorer young adults in São Tomé and Príncipe who finished upper secondary school rose from 1.46% to 14%. Among richer young adults the share rose from 16.2% to 40%. The gap widened from 15 to 26 percentage points. Yet the richer group’s odds of finishing went from thirteen times the poorer group’s odds to four times. I call this combination a reversal.',176)
para(185,'I found eight reversals in 28 comparisons in the Multiple Indicator Cluster Surveys (MICS). How often would this happen if each country’s odds ratio stayed constant? I held each survey’s average across four wealth groups fixed in the model and simulated the sampling error in each group. For the main test I assumed an effective sample half the reported size.',261)
txt(L,283,'How many reversals turned up in 40,000 repeats?',Hd,13.7,navy)
txt(L,301,'Share of simulated sets of 29 systems',S,9.4,grey)
start,step=95,38
for tick in (0,10,20):
    yy=413-tick*4
    line(76,yy,R,yy)
    txt(69,yy+3,str(tick)+'%',S,8.8,grey,'right')
for k,v in sorted(freq.items()):
    x=start+k*step
    h=v/40000*400
    rect(x-12,413-h,24,h,rust if k>=8 else green)
    txt(x,428,k,B if k==8 else S,9.1,rust if k>=8 else ink,'center')
txt(393,330,'8 or more in 8.74%',B,10.4,rust)
txt(393,345,'3,496 repeats',S,9.3,rust)
line(399,351,399,382,rust,1.1)
txt((R+L)/2,446,'Number of systems with a reversal',S,9.5,grey,'center')
txt(L,478,'Where did the reversals occur?',Hd,14,navy)
para(490,'In seven of eleven systems where fewer than 5% of poorer young adults had finished at the first survey, the gap widened as the odds ratio fell. That happened in only one of seventeen systems starting higher. The two reversal rates differed by 57.75 percentage points. It averaged 30.31 points in the simulations, which classified countries anew each time.',556)
for x,t in [(L,'Effective sample size'),(347,'At least 8 reversals'),(R,'At least as concentrated')]:
    txt(x,578,t,B,9.5,grey,'left' if x==L else 'right')
line(L,586,R,586)
for i,(k,label) in enumerate([('full','Full reported sample'),('half','Half  ·  main test'),('quarter','One quarter')]):
    y=604+i*22
    if i==1: rect(L-4,y-15,R-L+8,21,pale)
    for x,t in [(L,label),(347,pct(summary[k,'MICS','reversal'])),(R,pct(summary[k,'MICS','difference']))]:
        txt(x,y,t,B if i==1 else S,10.3,green if i==1 else ink,'left' if x==L else 'right')
line(L,656,R,656)
para(668,'The main test matched or exceeded the observed difference in 1,453 of 40,000 repeats (3.63%, with a 95% interval for Monte Carlo error of 3.45% to 3.82%). For the 23 systems outside the original Demographic and Health Surveys sample, 5.56% of repeats reached their observed difference of 65.18 points.',732)
para(737,'Source and measure. UNESCO WIDE, April 2026. I compared 20–29-year-olds in the two poorest and two richest asset quintiles, giving each quintile equal weight. Nepal’s 2025 survey reports four zeros, leaving 28 systems with measurable odds at both dates. The simulated count varies with the number of usable pairs.',782,S,9.1,12.3,grey)
c.showPage()
header(2,'SECONDARY CHECK     /     SIZE OF THE REVERSALS','How large were the reversals?')
para(97,'Take São Tomé and Príncipe again. Given the average completion rate in 2019, how many poorer young adults would have finished if the odds ratio had stayed at its 2014 value? About 6.5 in every hundred. Fourteen in every hundred actually finished. The difference of 7.5 percentage points was the largest I found among the eight MICS reversals.',167)
txt(L,189,'Upper-secondary completion in the poorer group at the second survey',B,11.5,navy)
dot(L+4,208,grey,False);txt(L+14,211,'Implied by the initial odds ratio',S,9.6,grey)
dot(252,208,green);txt(262,211,'Observed',B,9.6,green)
txt(R,211,'Difference in points',B,9.3,grey,'right')
def pos(t):
    return 182+t*13.8
for tick in range(0,21,5):
    line(pos(tick),224,pos(tick),403)
    txt(pos(tick),419,str(tick)+'%',S,9.2,grey,'center')
for i,iso in enumerate(sorted(scores,key=lambda iso:-float(scores[iso]['score_pp']))):
    row=scores[iso]
    y=234+22.9*i
    txt(L,y+3,names[iso],S,9.8)
    a,b=pos(100*float(row['implied_poor1'])),pos(100*float(row['poor1']))
    line(a,y,b,y,green,1.65)
    dot(a,y,grey,False);dot(b,y,green)
    txt(R-4,y+3,'+%.2f'%float(row['score_pp']),B,10,green,'right')
para(435,'For each country I used the midpoint of the two groups’ final completion rates and the richer group’s initial odds advantage. The open circle gives the poorer group’s rate consistent with both. The last three countries had differences of less than one percentage point.',479,S,9.4,12.6,grey)
txt(L,504,'Five reversals exceeded one percentage point',Hd,14,navy)
para(516,'I repeated this calculation in 50,000 sets of surveys. In 171 sets (0.34%) I found five or more reversals of at least one point. When I cut the effective sample from half to one quarter of the reported size, the share rose to 2.18%. This separate check gives the two quintiles within each group the same underlying rate.',585)
para(588,'I added the eight differences above and divided by all 29 systems, counting the other 21 as zero. The result was 0.705 points against a simulated mean of 0.146. None of the 50,000 repeats reached the observed value at half the sample size, and 16 did at one quarter. After seeing the contribution of São Tomé and Príncipe, I removed the largest difference from each set, including the original. The observed average fell to 0.462 points and the simulated average at half the sample size to 0.079.',673)
txt(L,694,'What the comparison can establish',Hd,13.7,navy)
para(705,'Where few poorer young adults finished school, small sampling errors could change their estimated odds considerably. The model often produced reversals there but seldom changes this large. The published tables cannot reproduce the survey design. They also leave open how much of the change reflects which families entered each wealth group.',783)
c.showPage()
c.save()
