"""Explore all Subic years after the first senior high graduating class.
Keep the 2019-21 search for explicit words apart from the original comparison.
The labels below mean text found. They do not assign eligibility.
"""
from pathlib import Path
import sys,csv,re
from collections import defaultdict
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'subic'))
from match import read_all,firm,norm,HS,JH,SH,K12,AMOUNT
SH2=re.compile(r'(?i)\b(?:(?:senior|sr\.?)\s*[- ]?\s*high(?:\s*school)?|s\.?\s*h\.?\s*s|gr(?:ade)?\.?\s*(?:12|XII))\b')
JH2=re.compile(r'(?i)\b(?:(?:junior|jr\.?)\s*[- ]?\s*high(?:\s*school)?|j\.?\s*h\.?\s*s|gr(?:ade)?\.?\s*(?:10|X))\b')
HS2=re.compile(r'(?i)high[ -]*school|\bh\.?\s*s\.?\b|secondary|elementary|\bHSG\b|\bhigh\s*sch\b')
def collect(roots):
    jobs=defaultdict(list)
    posts={}
    for root in roots:
        pages,ads=read_all(Path(root))
        assert not pages.keys() & posts.keys()
        posts.update(pages)
        for day,u,c,t,d in ads:
            jobs[day,u,firm(c),norm(t)].append(d)
    groups=defaultdict(list)
    for (day,u,c,t),ds in sorted(jobs.items()):
        desc=' '.join(ds)
        groups[c,t].append((dict(day=day,url=u,employer=c,title=t,has_text=int(bool(desc.strip())),
            school=int(bool(HS2.search(desc))),junior=int(bool(JH2.search(desc))),senior=int(bool(SH2.search(desc))),
            k12=int(bool(K12.search(desc))),pay_screen=int(bool(AMOUNT.search(desc)))),desc))
    return groups,posts
def save(n,rows):
    with (here/(n+'.csv')).open('w') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def main():
    groups,pages=collect(sys.argv[1:])
    years=['2019','2020','2021','2022','2023','2024','2025']
    assert {v[0][:4] for v in pages.values()}==set(years+['2015'])
    totals=[]
    periods=[(y,[y]) for y in years]+[('2019-21',years[:3]),('2019-25',years)]
    allpairs=[]
    for tag,period in periods:
        pairs=[]
        for (c,t),v in sorted(groups.items()):
            pre=[a for a,d in v if a['day'][:4]=='2015']
            post=[a for a,d in v if a['day'][:4] in period]
            if not (pre and post):continue
            def found(r,key):return int(any(a[key] for a in r))
            flag=found(post,'junior') or found(post,'senior') or found(post,'k12')
            both=found(pre,'pay_screen')*found(post,'pay_screen')
            pairs.append(dict(employer=c,title=t,n2015=len(pre),nlater=len(post),
                old_school_word=found(pre,'school'),junior=found(post,'junior'),
                senior=found(post,'senior'),k12=found(post,'k12'),grade_flag=flag,both_pay_screen=both))
            if tag=='2019-25':
                allpairs.extend(pre+post)
        ad=[a for v in groups.values() for a,d in v if a['day'][:4] in period and a['has_text']]
        totals.append(dict(period=tag,posts=sum(d[:4] in period for d,_ in pages.values()),nonempty=len(ad),
           junior_or_senior=sum(a['junior'] or a['senior'] for a in ad),pairs=len(pairs),firms=len(set(a['employer'] for a in pairs)),
           any_school_word_2015=sum(a['old_school_word'] for a in pairs),later_grade_word=sum(a['grade_flag'] for a in pairs),
           both_word_screens=sum(a['grade_flag']*a['old_school_word'] for a in pairs),both_pay_screen=sum(a['both_pay_screen'] for a in pairs)))
    save('scope',totals)
    save('all_pairs',pairs)
    save('occurrences',allpairs)
if __name__=='__main__':main()
