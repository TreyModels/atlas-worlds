"""Optional source audit. Download official public annual reports in memory.
Print grade table rows and checksums. No report files are redistributed."""
import re,hashlib,subprocess,concurrent.futures,sys
from urllib.parse import urljoin
from pathlib import Path
import pymupdf
BASE = 'https://tea.texas.gov/data-reports/school-performance/accountability-research/enrollment-trends'
def get(url):
    assert url.startswith('https://tea.texas.gov/')
    return subprocess.check_output(['curl','-fsSL','--retry','0','--max-time','90',url])
def verify(entry):
    link, y, date = entry
    url = urljoin(BASE,link)
    buf = get(url)
    doc = pymupdf.open(stream=buf,filetype='pdf')
    rows=[]
    for i,page in enumerate(doc):
        text = page.get_text()
        txt=re.sub(r'\s+',' ',text)
        for m in re.finditer(r'\b6\s+\d{3},\d{3}\s+',txt):
            j=m.start()
            rows.append((i+1,txt[j:j+200]))
    return (y,date,url,hashlib.sha256(buf).hexdigest(),rows)
def extract(records):
    import csv
    rows=[]
    last=None
    for y,date,url,checksum,texts in sorted(records):
        text=next(s for page,s in texts if page==16 and 'Grade 9' in s)
        values=[re.search(r'\b'+str(i)+r' (\d{3},\d{3}) (\d{3},\d{3})',text).groups() for i in range(6,10)]
        previous,current=zip(*values)
        if last is not None: assert last==previous
        last=current
        rows.append([y,date,*[int(v.replace(',','')) for v in current],16,url,checksum])
    assert len(rows)==15
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('year month g6 g7 g8 g9 pdf_page source sha256'.split())
    w.writerows(rows)

if __name__=='__main__':
    items=re.findall(r'<a href="([^"]+\.pdf)"[^>]*>Enrollment in Texas Public Schools, (20[12]\d)-\d\d</a>(?:&nbsp;| )*\((\w+ 20\d\d)\)',get(BASE).decode())
    with concurrent.futures.ThreadPoolExecutor(3) as p:
        extract(p.map(verify,[item for item in items if 2010<=int(item[1])<=2024]))
