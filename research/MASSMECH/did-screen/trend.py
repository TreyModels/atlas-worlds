from run268 import *
from scipy.stats import t as student
import run268
import extras
from pathlib import Path
folder=Path('screen')
d=pd.read_csv(folder/'corrected.csv').query('holm_all<.05').copy()
key=['ID','contrast','kind','method','sample']
wanted=set(map(tuple,d[key].values))
base={}
# Recover original records with their calendar and matching weights.
s=Path('run268.py').read_text()
s=s[s.index('def test('):s.index('def arm(')]
s=s.replace('    z=frame.dropna',"""    tag=(f'M{i:03}',label,kind,method,sample)
    if tag not in wanted and i==51:tag=('M052',label,kind,method,sample)
    if tag not in wanted:return
    z=frame.dropna""")
s=s.replace('    results.append(rec)',"""    base[tag]=(pd.concat([a0,b0]),keys)
    results.append(rec)""")
exec(s)
run268.test=test
extras.test=test
run268.panel()
extras.cohort()
for filename,table in [('further_cases.csv.gz','further'),('extra_cases.csv.gz','extra')]:
    f=pd.read_csv('review/'+filename)
    for _,row in d[d.table==table].iterrows():
        tag=tuple(row[key])
        if tag in base:continue
        z=f[(f.ID==row.ID)&(f.contrast==row.contrast)&(f.kind==row.kind)].copy()
        if not z.empty:base[tag]=(z,['year'])
for _,row in d[d.table=='checks'].iterrows():
    y=row.contrast.split(' → ')[-1]
    st=y.split('_')[0]
    exposure=arm(col(st+'_teachers'),100*np.log(1.05))
    z=base_frame(exposure)
    for k in ['teachers','pupils','pupils_per_teacher','age']:
        for idx,arr in enumerate([before,delta,after]):
            z[k+str(idx)]=col(st+'_'+k,arr)
    z=z.dropna()
    z['pre']=col(y)[z.index]
    z['post']=col(y,after)[z.index]
    test(60,row.contrast,z,'log',kind='during to after')
def change(z,keys,x,y):
    a=z[z.arm==1].copy()
    b=z[z.arm==0].copy()
    aa=a.code.nunique()
    bb=b.code.nunique()
    if min(aa,bb)<5:return {}
    a['wt']=1/aa/a.groupby('code').code.transform('size')
    b['wt']=b.set_index(keys).index.map(a.groupby(keys).wt.sum())/b.groupby(keys).code.transform('size')
    def gap(v):return np.dot(a.wt,a[v])-np.dot(b.wt,b[v])
    r=dict(treated=aa,controls=bb,events=len(a),start=gap(x),end=gap(y))
    r['change']=r['end']-r['start']
    ref=b.assign(d=b[y]-b[x]).groupby(keys).d.mean()
    a['s']=a.wt*(a[y]-a[x]-a.set_index(keys).index.map(ref)-r['change'])
    b['s']=-b.wt*(b[y]-b[x]-b.set_index(keys).index.map(ref))
    score=pd.concat([a,b]).groupby('code').s.sum()
    se=np.sqrt((score**2).sum()*len(score)/(len(score)-1))
    if min(aa,bb)>=8 and se>1e-10:
        r['p']=2*student.sf(abs(r['change']/se),min(aa,bb)-1)
        q=student.ppf(.975,min(aa,bb)-1)
        r['lo']=r['change']-q*se
        r['hi']=r['change']+q*se
    return r
coh=pd.read_csv('feedback_cohorts.csv').set_index(['code','year'])
ann=p.set_index(['country','year'])
def lookup(z,df,y,lag):
    return df[y].reindex(pd.MultiIndex.from_arrays([z.code,z.year+lag])).to_numpy()
rows=[]
for _,row in d.iterrows():
    tag=tuple(row[key])
    if tag not in base:print('missing',tag);continue
    z,keys=base[tag]
    z=z.copy()
    assert abs(np.dot(z.weight*(2*z.arm-1),z.post-z.pre)-row.did)<1e-6,tag
    y=row.contrast.split(' → ')[-1].split()[0]
    if row.table=='extra' or row.ID=='M041':
        r=[lookup(z,coh,y,n) for n in [-15,-10,-5,0]]
        z['earliest']=r[0]
        z['early']=r[1]
        z['prior']=r[2]
        z['earlier_growth']=r[1]-r[0]
        z['previous_growth']=r[2]-r[1]
        if row.kind=='growth':z['early']=z.earlier_growth;z['prior']=z.previous_growth
    else:
        if y not in ann:print('unmapped',tag);continue
        r=[lookup(z,ann,y,n) for n in [-9,-6,-3,0]]
        z['earliest']=r[0]
        z['early']=r[2]
        z['prior']=r[3]
        z['earlier_growth']=r[1]-r[0]
        z['previous_growth']=r[2]-r[1]
        if row.kind in ['growth','horizon','nonoverlapping']:
            z['early']=r[1]-r[0]
            z['prior']=r[2]-r[1]
        if row.kind=='during to after':z['early']=r[1];z['prior']=r[2]
    z=z.dropna(subset=['early','prior','pre','post'])
    z=z[z.groupby(keys).arm.transform('nunique')==2]
    pre=change(z,keys,'early','prior')
    post=change(z,keys,'pre','post')
    item=dict(**{k:row[k] for k in key},original=row.did,holm=row.holm_all,unit=row.unit)
    item.update({'lead_'+k:v for k,v in pre.items()})
    item.update({'same_'+k:v for k,v in post.items()})
    if row.kind in ['growth','nonoverlapping','horizon']:
        z['zero']=0
        gap=change(z,keys,'zero','pre')
        item.update({'baseline_'+k:v for k,v in gap.items()})
    rows.append(item)
f=pd.DataFrame(rows)
f.to_csv(folder/'trends.csv',index=False)
print('audited',len(f),'with intervals',f.lead_p.count(),'lead p<.05',sum(f.lead_p<.05))
print(f.query("kind=='growth' or kind=='levels'")[['ID','contrast','lead_change','lead_lo','lead_hi','same_change','same_lo','same_hi']].round(3).to_string(index=False))
