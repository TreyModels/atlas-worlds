"""Secondary precision check, with the same eligible three-year pairs."""
import csv
from collections import Counter

def side(v, margin):
    if not v:
        return 'flat'
    if abs(v) <= margin:
        return 'near'
    return 'up' if v > 0 else 'down'

def reverse(x,y):
    return (x,y) in (('up','down'),('down','up'))

matrix=Counter()
loss=Counter()
with open('pairs.csv',newline='') as f, open('precision_cases.csv','w',newline='') as g:
    w=csv.writer(g,lineterminator='\n')
    w.writerow(['code','start','end','dT','dB','T_wider','B_wider','lost_reversal'])
    for r in csv.DictReader(f):
        if r['reason']!='ok' or int(r['end'])-int(r['start'])!=3:
            continue
        t,b=side(int(r['dT']),1000),side(int(r['dB']),3000)
        matrix[t,b]+=1
        lost=reverse(r['total'],r['balance']) and not reverse(t,b)
        loss[r['total']]+=int(lost)
        if 'near' in (t,b) or 'flat' in (t,b):
            w.writerow([r[k] for k in ('code','start','end','dT','dB')]+[t,b,int(lost)])
with open('precision_matrix.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['total','balance','periods'])
    for a in ['up','flat','near','down']:
        for b in ['up','flat','near','down']:
            w.writerow([a,b,matrix[a,b]])
print('Periods', sum(matrix.values()), 'lost by total direction',dict(loss))
