"""Compute contrasts of reported means, with conservative rounding bounds."""
from decimal import Decimal as D
import csv

def classify(d, c):
    if d < D('-.1'):
        return 'bachelor_already_ahead'
    if d <= D('.1'):
        return 'degree_unresolved'
    if c > D('.2'):
        return 'reversal'
    if c < D('-.2'):
        return 'master_still_ahead'
    return 'contrast_unresolved'

# Closed intervals: touching zero is not a sign.
assert classify(D('0.1'),D('1'))=='degree_unresolved'
assert classify(D('-0.1'),D('-1'))=='degree_unresolved'
assert classify(D('1'),D('0.2'))=='contrast_unresolved'
assert classify(D('1'),D('-0.2'))=='contrast_unresolved'
assert classify(D('-1'),D('2'))=='bachelor_already_ahead'
with open('labels.csv',newline='') as f:
    header,*data=csv.reader(f)
assert header==['code','bachelor','master','top','average']
assert [r[0] for r in data]=='CZ FR DE IT NL PL ES SE UK'.split()
with open('contrasts.csv','w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['code','D','D_lo','D_hi','P','P_lo','P_hi','C','C_lo','C_hi','margin_to_tie','classification'])
    for code,*values in data:
        b,m,t,a=map(D,values)
        assert all(v.as_tuple().exponent==-1 for v in (b,m,t,a))
        d,p=m-b,t-a
        c=p-d
        assert c==(b+t)-(m+a)
        out.writerow([code,d,d-D('.1'),d+D('.1'),p,p-D('.1'),p+D('.1'),
                      c,c-D('.2'),c+D('.2'),max(D('0.0'),abs(c)-D('.2')),classify(d,c)])
