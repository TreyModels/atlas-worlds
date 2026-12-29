"""Check denominator alignment from published national wealth-quintile counts only."""
from pathlib import Path
import csv, hashlib, sys
from collections import defaultdict

def check_counts(wide):
    assert hashlib.sha256(wide.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
    pairs=defaultdict(dict)
    with wide.open(encoding='latin1',newline='') as f:
        for r in csv.DictReader(f):
            if r['category']!='Wealth' or r['survey']!='DHS' or r['iso_code']=='PHL':continue
            q=int(r['wealth'][-1])
            if q==3: continue
            cell=r['iso_code'],int(float(r['year']))
            assert q not in pairs[cell]
            try:
                a,b=(float(r['comp_'+k+'_1524_no']) for k in ('prim','lowsec'))
                if min(a,b)>=50:pairs[cell][q]=(a,b)
            except ValueError:pass
    all4={k:s for k,s in pairs.items() if len(s)==4}
    fail=[key for key,s in all4.items() if any(a!=b for a,b in s.values())]
    print('Published denominator checks at ages 15-24:',len(all4),'eligible country-years,',len(fail),'mismatches.')
    return {key for key in all4 if key not in fail}
if __name__=='__main__':
    check_counts(Path(sys.argv[1]).expanduser())
