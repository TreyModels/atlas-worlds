"""Build the three-page research note after running the youth and China comparisons."""
from pathlib import Path
from io import BytesIO
from pypdf import PdfWriter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

root = Path(__file__).resolve().parent
fontroot = Path('/System/Library/Fonts/Supplemental')
if fontroot.exists():
    for name, filename in [('Body','Georgia'), ('Title','Georgia Bold'), ('Sans','Arial'), ('Strong','Arial Bold')]:
        pdfmetrics.registerFont(TTFont(name, str(fontroot/(filename+'.ttf'))))
    body, title, sans, strong = 'Body', 'Title', 'Sans', 'Strong'
else:
    body, title, sans, strong = 'Times-Roman', 'Times-Bold', 'Helvetica', 'Helvetica-Bold'
ink, blue, grey = map(colors.HexColor,['#152c43','#16638c','#4b5e6c'])
line = colors.HexColor('#c2d5de')
buffer = BytesIO()
pdf = canvas.Canvas(buffer,pagesize=(612,792),invariant=1)
pdf.setTitle('Youth unemployment and mass schooling')
pdf.setAuthor('MASSMECH')
repo = 'https://github.com/TreyModels/atlas-worlds/tree/research/massmech-progression-dec30/research/MASSMECH/council-dec31/'
left, width = 47, 518


def label(x,y,string,font,size,color=ink):
    pdf.setFont(font,size)
    pdf.setFillColor(color)
    pdf.drawString(x,y,string)


def rule(y):
    pdf.setStrokeColor(line)
    pdf.line(left,y,left+width,y)


def start(page,headline):
    global y
    label(left,752,'MASSMECH     /     MECHANISMS OF MASS SCHOOLING',strong,9,blue)
    pdf.setFont(sans,9)
    pdf.setFillColor(grey)
    pdf.drawRightString(left+width,752,'31 December 2026     /     '+str(page))
    rule(741)
    label(left,704,headline,title,23.5)
    y = 687


def paragraph(content,style=body,size=10.6,leading=15.4,after=10,ink=ink):
    global y
    text = Paragraph(content,ParagraphStyle('text',fontName=style,fontSize=size,leading=leading,textColor=ink))
    _,height = text.wrap(width,800)
    text.drawOn(pdf,left,y-height)
    y -= height+after


def section(text):
    paragraph(text,strong,13.4,17,6,blue)


def table(rows,columns):
    global y
    t = Table(rows,colWidths=columns, rowHeights=[24]+[22]*(len(rows)-1))
    t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,0),strong),('FONTNAME',(0,1),(-1,-1),sans),
        ('FONTSIZE',(0,0),(-1,-1),9.5),('TEXTCOLOR',(0,0),(-1,-1),ink),
        ('ALIGN',(1,0),(-1,-1),'RIGHT'),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e4eff3')),('LINEBELOW',(0,1),(-1,-1),0.45,line)]))
    if not rows[0][0]:
        t.setStyle(TableStyle([('SPAN',(1,0),(2,0)),('SPAN',(3,0),(4,0)),
                              ('ALIGN',(1,0),(-1,0),'CENTER'),('ALIGN',(1,1),(-1,1),'CENTER'),
                              ('ALIGN',(1,2),(-1,-1),'CENTER')]))
    _,h = t.wrap(width,800)
    t.drawOn(pdf,left,y-h)
    y -= h+10


def graphic(file,scale):
    global y
    image = ImageReader(str(file))
    a,b = image.getSize()
    w = width*scale
    h = w*b/a
    pdf.drawImage(image,left+(width-w)/2,y-h,w,h)
    y -= h+8


def end(links):
    assert y>63, y
    print('Page',pdf.getPageNumber(),'remaining',round(y-63))
    rule(55)
    x=left
    for text,url in links:
        label(x,34,text,strong,8.5,blue)
        length=pdfmetrics.stringWidth(text,strong,8.5)
        pdf.linkURL(url,(x,30,x+length,45),relative=0)
        x+=length+17
    assert x-17<=left+width
    pdf.showPage()


start(1,'Youth unemployment and mass schooling')
paragraph('In 80 low- and middle-income countries, upper-secondary rolls grew almost as often after youth unemployment rose as after it fell. What sustained that growth was, in part, the increasing number of children finishing lower secondary.',body,11.6,16.8,14)
section('China and the world')
table([['','Youth unemployment','','Tertiary enrolment',''],['','2019','2025','2019','2025'],
       ['World','15.25%','13.41%','38.71%','43.82%'],['China','10.68%','15.80%','56.61%','75.81%']],
      [84,108,109,109,108])
paragraph('Youth unemployment is measured among labour force participants aged 15-24. The enrolment measure is the gross ratio, which includes students of all ages. Of the 104 countries with both measures in 2019 and 2024, 40 saw both rise. China alone recorded increases of at least 4.36 points in unemployment and 20.27 points in enrolment. Only 45 countries had both measures through 2025.')
paragraph('China had 3.5 million more unemployed young people in 2023 than in 2019. At the 2019 labour-force size, the unemployment rate would still have risen 4.2 points out of the observed 4.9.')
section('How often did the number of students grow?')
table([['Level','Countries','After a rise','After a fall','Difference (95% interval)'],
       ['Upper secondary','132','67.7%','64.6%','+3.1 (-2.1 to +8.3)'],
       ['Low and middle income','80','73.2%','74.3%','-1.0 (-7.7 to +5.6)'],
       ['Tertiary','121','71.4%','78.3%','-6.9 (-12.6 to -1.3)'],
       ['Low and middle income','72','78.9%','83.3%','-4.4 (-11.4 to +2.6)']],
      [143,60,70,68,177])
paragraph('I compared three-year changes in youth unemployment with enrolment over the next three years. Each country receives equal weight. The differences are in percentage points. The tertiary difference shrinks to -1.7 points after accounting for starting levels, population and income changes, country and year. None of the four pooled comparisons of counts and ratios survived correction for multiple tests.')
section('Where schooling started low')
paragraph('Among the 57 countries in the lower half of initial upper-secondary completion, enrolment grew in 80% of periods after unemployment rose and 77% after it fell. In 41 of these countries, growth was more common than contraction in both sets of periods. The median starting rate was 37.6%.')
end([('World Bank and ILO','https://data.worldbank.org/indicator/SL.UEM.1524.ZS'),('UNESCO enrolment','https://data.worldbank.org/indicator/SE.TER.ENRR'),('China labour force',repo+'china-tertiary/population.csv'),('Country histories',repo+'youth-global/continuation.csv'),('Methods and data',repo+'youth-global')])

start(2,'When did unemployment matter?')
paragraph('A survey of secondary completion usually observes young people three to five years past the official age for finishing school. I matched the unemployment measure to the years when these cohorts would have been in school. In 122 countries, a five-point increase in youth unemployment over those years went with 1.47 percentage points more upper-secondary completion.')
graphic(root/'completion_timing.png',.70)
paragraph('The chart uses 973 survey pairs with complete histories. Each point compares unemployment in a single year with subsequent completion. The full estimate uses 1,027 pairs. Its 95% interval runs from 0.81 to 2.13 points. Keeping the same school survey programme at both dates gives 1.07 points. On the 105 countries with both secondary levels on the same dates, the estimates for lower and upper secondary were each 0.94 points.')
section('Was this particular to young workers?')
paragraph('In 45 countries with consistent school and labour surveys, the estimate fell to 0.33 points after accounting for adult unemployment on the same 348 survey pairs. The interval ran from -1.01 to +1.67. I then held adult unemployment in place and shifted the difference between the youth and adult rates. In 17% of 4,999 simulated histories the association was at least as large in absolute value. A general downturn could account for much of the pattern.')
section('How did expansion continue?')
paragraph('In 70 low- and middle-income countries, upper-secondary rolls grew by 3.26 annual log points after unemployment rose and 3.68 after it fell. At fixed progression, the increase in lower-secondary completion alone accounted for 1.97 and 2.02 points. Changes in the size of the age group accounted for a further 0.58 and 0.41. I used modelled completion and moved it back four years to approximate the end of schooling. This calculation leaves changes in time enrolled and the likelihood of continuing in the remainder.')
end([('Cohort comparisons',repo+'youth-global/cohort_sources.csv'),('Simulation',repo+'youth-global/phase.csv'),('Accounting exercise',repo+'youth-global/intake.csv'),('Survey checks',repo+'youth-dhs')])

start(3,'China’s graduate and civil service exams')
paragraph('In 2019 China announced a million additional places in higher vocational education, citing employment pressures and the shortage of skilled workers. Short-cycle admissions rose by 1.15 million that year. Three years later graduations rose by 964,000. Across the 31 provinces the correlation between these changes was 0.97. The timing of the graduation wave is clear. Its contribution to unemployment is much harder to establish.')
graphic(root.parent/'china-choices'/'choices.png',.82)
section('More students, fewer exam registrations')
paragraph('Between 2023 and 2025 universities admitted 88,400 more master’s students even as 860,000 fewer people registered for the entrance exam. Bachelor’s graduations and master’s admissions both rose 7.7%. There were 23.26 admissions per hundred bachelor’s graduates in both years. In 2025 the exam offered 19,000 more places on professional programmes and 6,000 fewer on academic ones.')
paragraph('From 2023 to 2026, 1.12 million more applicants passed the eligibility review for central government jobs, for just 1,019 more openings. Candidates could apply to both examinations. Master’s admissions also include students exempted from the exam. The counts cannot tell us how many people chose a government job over further study.')
paragraph('The revised urban rate for ages 16-24 excludes students. It rose from 17.6% in September 2024 to 18.0% in September 2026, just before the autumn application period. I keep this series separate from the international estimates. The examination years refer to entry, usually the year after application.',sans,9.5,13.4,6,grey)
end([('2019 government plan','https://app.www.gov.cn/govdata/gov/201903/06/436270/article.html'),('Graduation data',repo+'china-tertiary'),('Examination data',repo+'china-choices'),('Urban unemployment',repo+'china-youth')])
pdf.save()
buffer.seek(0)
writer = PdfWriter(clone_from=buffer)
writer.write(root/'brief.pdf')
