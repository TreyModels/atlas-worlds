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
