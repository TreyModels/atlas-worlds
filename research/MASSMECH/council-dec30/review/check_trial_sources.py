"""Check aggregate cells in published Ghana and Colombia reports. Use original PDFs only."""
from pathlib import Path
from decimal import Decimal as D
import csv,hashlib,sys,re
import pymupdf

directory=Path(__file__).resolve().parents[1]/'offers_trials'
def table(name):
    with (directory/name).open(encoding='utf8') as f:
        return {row['id']:row for row in csv.DictReader(f)}
sources=table('sources.csv')
records=table('evidence.csv')
def source(path,key):
    p=Path(path)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==sources[key]['sha256_local_copy']
    return pymupdf.open(p)
def page(doc,k):
    return ' '.join(doc[k-1].get_text().split())

with source(sys.argv[1],'GH16') as gh:
    annual=page(gh,17)
    a=records['GH_YEAR']
    for arm in ('offered_mean','comparison_mean'):
        v=int(D(a[arm])*100)
        assert re.search(str(v)+r' per cent (?:enrolled in SHS|in the 2008/2009)',annual)
    assert not any(a[col] for col in ['offered_n','comparison_n','total_n','standard_error'])
    t=page(gh,47)
    assert 'Panel B. Educational outcomes' in t
    cells=re.findall(r'0\.\d+',t.split('Ever enrolled in SHS ')[1].split('Completed SHS')[0])
    assert len(cells)==8
    counts=t.split('Observations ')[-1].split(' Note:')[0].split()
    for i,arm in enumerate(['GH_F','GH_M']):
        record=records[arm]
        for j,field in enumerate(['offered_mean','comparison_mean','coefficient']):
            assert D(cells[3*i+j])==D(record[field])
        assert D(cells[6+i])==D(record['standard_error'])
        assert counts[2*i:2*i+2]==[record['offered_n'],record['comparison_n']]

with source(sys.argv[2],'CO02') as co:
    # In the supplied PDF the negative coefficients use character 0x02.
    t=page(co,8).replace(chr(2),'-').replace('−','-')
    n=t.split('Sample size ')[1].split(' Notes:')[0].replace(',','').split()
    assert n==['562','1147','1577']
    for key,title in [('START','Started 6th grade in private'),('ANY','Currently in school'),
                      ('PRIVATE','Currently in private school')]:
        cells=t.split(title+' ')[1].split()[:12]
        assert len(cells)==12
        for col,group in [(3,'BOG'),(5,'COMB')]:
            record=records['CO_'+group+'_'+key]
            assert int(record['total_n'])==int(n[1 if col==3 else 2])
            if col==3: assert record['comparison_n']==n[0] and D(cells[0])==D(record['comparison_mean'])
            assert D(cells[2*(col-1)])==D(record['coefficient'])
            assert D(cells[2*col-1].strip('()'))==D(record['standard_error'])
print('Verified two Ghana annual percentages, Table F2 enrolment and Table 3 columns 1, 3 and 5.')
