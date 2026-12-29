"""Regenerate factual vacancy tables in this directory, from a separate local feed cache."""
import datetime as dt, re, json, csv, collections, sys, unicodedata as ud, hashlib
from pathlib import Path
from lxml import html
def norm(s):
    s=ud.normalize('NFKC',s).upper().replace('&',' AND ')
    s=re.sub(r'\(\s*\d+\s*\)',' ',s)
    return ' '.join(re.sub('[^A-Z0-9]+',' ',s).split())
def firm(s):
    t=norm(s)
    for a,b in [('INCORPORATED','INC'),('CORPORATION','CORP'),('COMPANY','CO'),('LIMITED','LTD')]:
        t=re.sub(r'\b'+a+r'\b',b,t)
    return t
def read(path):
    for e in json.loads(path.read_bytes())['feed'].get('entry',[]):
        date=dt.datetime.fromisoformat(e['published']['$t']).astimezone(dt.timezone(dt.timedelta(hours=8))).date().isoformat()
        url=next(x['href'] for x in e['link'] if x['rel']=='alternate')
        raw=e['content']['$t']
        r=html.fragment_fromstring(raw,create_parent=True)
        for el in r.xpath(".//style|.//script|.//noscript"): el.drop_tree()
        lines=[]
        for n in r.xpath(".//p[not(descendant::p)]|.//div[not(descendant::div or descendant::p)]|.//li[not(descendant::p)]"):
            t=' '.join(n.text_content().split())
            if re.match(r'(?i)^NOTES?\s*:',t): continue
            if t:lines.append(t)
        yield date,url,lines
def extract(lines):
    company=None
    titles=[]
    desc=[]
    skip=0
    for i,t in enumerate(lines+['END']):
        if i<skip: continue
        m=t.strip(' *\t')
        nextline=lines[i+1] if i+1<len(lines) else ''
        if re.match(r'(?i)^(closing date|examination|interview|deadline)',m): continue
        if not m:continue
        isrole=t.startswith('*') and not t.startswith('**') and len(m)<250 and '@' not in m and ('*' in t[1:] or (len(m)<100 and ';' not in m and ':' not in m))
        # Some publishers use asterisks for benefits and duties within a vacancy.
        if not t.endswith('*') and re.match(
            r'(?i)^(?:Uniform Benefit|Hepa B Vaccine|GPA/Accident Insurance|HMO \(|'
            r'Anti-Tetanus Vaccine|Meal Subsidy|Transportation Allowance|Monthly Perfect Attendance|'
            r'Wedding Gift|Training & Skills|Medical Expense|Position Allowance|Technical Training abroad|'
            r'Planning event|Remaining under|Managing events|Planning for potential|Maintaining a working|'
            r'Identify the client|Manage all event|Assess an event|Sweep and mop|Handle kitchen|'
            r'Wash and dry|Wash and iron|Cook food|Legal Research)',m):
            isrole=False
        isfirm=(t.startswith('**') or (m.isupper() and nextline.startswith('*') and not nextline.startswith('**')) or t=='END') and len(m)<165
        if isfirm or isrole:
            if isfirm or desc:
                if company:
                    for title in titles: yield company,title,' '.join(desc)
                titles=[]
                desc=[]
            if isfirm: company=m
            else:
                if t.endswith('*:'): m=m.rstrip(':* ')
                if not t.endswith('*') and nextline.endswith('*') and not nextline.startswith('*'):
                    m+=' '+nextline.strip(' *')
                    skip=i+2
                titles.extend(a.strip() for a in re.split(r'\*+[\s*]*',m) if a.strip())
        elif titles: desc.append(m)
def read_all(root):
    posts={}
    jobs=[]
    for p in sorted(root.glob('20??-??*.json')):
        for date,url,lines in read(p):
            assert url not in posts
            ads=list(extract(lines))
            posts[url]=(date,len(ads))
            for c,t,d in ads:
                jobs.append((date,url,c,t,d))
    return posts,jobs

# Search wording in descriptions. A mention can identify an alternative or preference.
HS = re.compile(r'(?i)high[ -]*school|\bh\.?\s*s\.?\b|secondary|elementary|\bHSG\b')
JH = re.compile(r'(?i)\b(?:(?:junior|jr\.?)\s*[- ]?\s*high|j\.?\s*h\.?\s*s|gr(?:ade)?\.?\s*10)\b')
SH = re.compile(r'(?i)\b(?:(?:senior|sr\.?)\s*[- ]?\s*high|s\.?\s*h\.?\s*s|gr(?:ade)?\.?\s*12)\b')
K12 = re.compile(r'(?i)\bk\s*(?:[-–]|to)?\s*12\b')
AMOUNT = re.compile(r'(?i)(?<![A-Z])(?:PHP|₱|P)[. ]*[0-9]|[0-9]{3,}|[0-9]{1,3},[0-9]{3}|[0-9]+\s*k\b|\b(?:salary|wages?|pesos?|daily rate|monthly rate|compensation|salaries|allowance|remuneration|pay)\b')
# Human adjudication of the 2015 high school screen. Re-read these cases when changing data.
CONFLICTS = {
    ('01 PROPERTY VENTURES CORP','SERVICE CREW'),
    ('ROCKOIL CENTRAL TRADING CORP','CASHIER'),
    ('ROCKOIL CENTRAL TRADING CORP','SERVICE CREW'),
    ('SUBIC DRYDOCK CORP','MECHANICAL SUPERVISOR'),
    ('PETRON FREEPORT CORP','CASHIER'),
}
WAIVER = {('VISTA MARINA HOTEL AND RESORT','KITCHEN HELPER')}
CONDITIONAL = {('01 PROPERTY VENTURES CORP','COOK')}
BASE=Path(__file__).resolve().parent

def save(name,rows):
    with (BASE/(name+'.csv')).open('w',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def mark(d):
    return dict(hs_term=int(bool(HS.search(d))),junior_term=int(bool(JH.search(d))),
                senior_term=int(bool(SH.search(d))),k12_term=int(bool(K12.search(d))),
                review_pay=int(bool(AMOUNT.search(d))))

def baseline(k,rows):
    if not any(row['hs_term'] for row in rows): return 'no_HS_term'
    if k in CONFLICTS: return 'conflicting_minima'
    if k in WAIVER: return 'experience_waiver'
    if k in CONDITIONAL: return 'eligible_conditional'
    return 'eligible'

def route(row):
    if row['junior_term']: return 'junior_mentioned'
    if row['senior_term'] or row['k12_term']: return 'senior_or_K12_mentioned'
    if row['hs_term']: return 'unspecified_HS'
    if row['employer']=='SUBIC DRYDOCK CORP' and row['title'] in ('CRANE OPERATOR','QA QC INSPECTOR','MECHANICAL FITTER'):
        return 'vocational_or_college'
    return 'no_general_floor'

def interpretation(routes):
    known=routes-{'no_general_floor'}
    if not known: return 'no_general_floor'
    if len(known)>1: return 'conflicting_post_minima'
    return next(iter(known))

def analyse(name,yrs,by):
    comparisons=[]
    for k,rows in sorted(by.items()):
        pre=[a for a in rows if a['date'][:4]=='2015']
        post=[a for a in rows if a['date'][:4] in yrs]
        if not pre or not post: continue
        status=baseline(k,pre)
        routes=set(map(route,post)) if status.startswith('eligible') else set()
        comparisons.append(dict(employer=k[0],title=k[1],n_2015=len(pre),n_later=len(post),
            years_later='|'.join(sorted({a['date'][:4] for a in post})),
            baseline=status,post_class=interpretation(routes) if routes else 'outside_screen',
            all_post_routes='|'.join(sorted(routes)),junior_term_later=sum(a['junior_term'] for a in post),
            senior_term_later=sum(a['senior_term'] for a in post),k12_term_later=sum(a['k12_term'] for a in post),
            review_pay_2015=sum(a['review_pay'] for a in pre),review_pay_later=sum(a['review_pay'] for a in post)))
    save(name+'_pairs',comparisons)
    counts=collections.Counter(a['post_class'] for a in comparisons)
    print(name, len(comparisons), len({a['employer'] for a in comparisons}),counts)
    return dict(comparison=name,pairs=len(comparisons),employers=len({a['employer'] for a in comparisons}),
        hs_term_2015=sum(a['baseline']!='no_HS_term' for a in comparisons),
        conflict_2015=sum(a['baseline']=='conflicting_minima' for a in comparisons),
        waiver_2015=sum(a['baseline']=='experience_waiver' for a in comparisons),
        eligible=len(comparisons)-counts['outside_screen'],
        eligible_employers=len({a['employer'] for a in comparisons if a['baseline'].startswith('eligible')}),
        eligible_conditional=sum(a['baseline']=='eligible_conditional' for a in comparisons),
        **{c:counts[c] for c in ['unspecified_HS','vocational_or_college','no_general_floor',
                              'conflicting_post_minima','junior_mentioned','senior_or_K12_mentioned']},
        pay_candidates_both_sides=sum(bool(a['review_pay_2015'] and a['review_pay_later']) for a in comparisons))

def main(cache,ext):
    posts,jobs=read_all(cache)
    aux,extra=read_all(ext)
    assert not posts.keys() & aux.keys()
    posts.update(aux)
    jobs.extend(extra)
    # One observation per employer and title in a dated post. Preserve all wording in memory.
    units=collections.defaultdict(list)
    for day,u,c,t,d in jobs:
        units[(day,u,firm(c),norm(t))].append(d)
    by=collections.defaultdict(list)
    ads=[]
    for (day,u,c,t),strings in sorted(units.items()):
        desc=' '.join(strings).strip()
        row=dict(date=day,employer=c,title=t,url=u,has_text=int(bool(desc)),**mark(desc))
        by[(c,t)].append(row)
        ads.append(row)
    postcounts=collections.Counter(a['url'] for a in ads)
    save('posts', [dict(date=date,url=u,raw_titles=n,unique_titles=postcounts[u])
                   for u,(date,n) in sorted(posts.items(),key=lambda x:(x[1][0],x[0]))])
    coverage=[]
    for tag,years in [('2015',['2015']),('2022',['2022']),('2023',['2023']),('2024',['2024']),('2025',['2025']),
                      ('2022-24',['2022','2023','2024']),('2022-25',['2022','2023','2024','2025'])]:
        units_period=[a for a in ads if a['date'][:4] in years]
        valid=[a for a in units_period if a['has_text']]
        coverage.append(dict(period=tag,posts=sum(day[:4] in years for day,n in posts.values()),
            zero_title_posts=sum(day[:4] in years and not n for day,n in posts.values()),
            raw_titles=sum(n for day,n in posts.values() if day[:4] in years),unique_titles=len(units_period),
            nonempty=len(valid),employer_titles=len({(a['employer'],a['title']) for a in units_period}),
            generic_or_specific_HS_terms=sum(a['hs_term'] for a in valid),
            junior_terms=sum(a['junior_term'] for a in valid),senior_terms=sum(a['senior_term'] for a in valid),
            junior_or_senior=sum(bool(a['junior_term'] or a['senior_term']) for a in valid),
            junior_or_senior_or_k12=sum(bool(a['junior_term'] or a['senior_term'] or a['k12_term']) for a in valid)))
    save('coverage',coverage)
    matches={k for k,v in by.items() if any(a['date'][:4]=='2015' for a in v) and any(a['date'][:4]!='2015' for a in v)}
    save('matched_occurrences',[a for a in ads if (a['employer'],a['title']) in matches])
    save('grade_mentions',[a for a in ads if a['junior_term'] or a['senior_term'] or a['k12_term']])
    save('comparison_totals',[analyse('primary',['2025'],by),analyse('extension',['2022','2023','2024'],by),
                              analyse('combined',['2022','2023','2024','2025'],by)])
    if len(matches)!=187: print('Archive changed. Repeat the manual review before interpreting the new output.')

if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
