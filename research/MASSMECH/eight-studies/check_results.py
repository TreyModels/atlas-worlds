"""Check headline estimates separately against national aggregates and archived scores.
Run from Source with Python 3.10+, pandas and numpy. This is a consistency check,
not independent validation on another sample. Does not need household records.
"""
from pathlib import Path
import pandas as pd, numpy as np
import json
here=Path(__file__).resolve().parent
results={}
def read(f): return pd.read_csv(here/f)
def verify(key,x,target,atol=0.00001):
    raw=np.asarray(x)
    if not np.allclose(raw,target,rtol=0,atol=atol): raise ValueError((key,raw,target))
    results[key]=raw.tolist()
def top():
    a=read('01/inputs/changes.csv').query('stage=="secondary"')
    raw=a[['bottom0','bottom1','top0','top1']]
    a=a[(raw.gt(0)&raw.lt(100)).all(axis=1)]
    def odds(p):return p/(100-p)
    lower=(odds(a.top1)/odds(a.bottom1))<(odds(a.top0)/odds(a.bottom0))
    wider=(a.top1-a.bottom1)>(a.top0-a.bottom0)
    verify('01 finite, falling odds ratio, falling while gap widened, starting below 5 among the latter',[len(a),lower.sum(),(lower&wider).sum(),(lower&wider&(a.bottom0<5)).sum()],[32,24,19,19])
    a=read('01/inputs/predictions.csv')
    verify('01 correct classifications for fixed, majority and calibrated midpoint rules',a.groupby('model').hit.sum().loc[['fixed','majority','logit']],[86,81,91])
    a=read('01/inputs/cases.csv').query('route=="conditional" and arm=="main"')
    verify('01 conditional comparison n and richer minus poorer slope',[len(a),np.polyfit(a.x,a.rich-a.poor,1)[0]],[23,.17922314])
    a=read('02/balanced_accounts.csv').query('measure=="oecd" and sample=="panel"')
    verify('02 levels per country and interval',a.groupby(['code','start','end']).stage.nunique().to_numpy(),np.full(73,3))
    for stage,expected in zip(['primary','secondary','tertiary'],[[15,9,1,3],[30,15,1,5],[30,19,9,15]]):
        cut=a[(a.stage==stage)&(a.dg<0)]
        verify(f'02 {stage} cuts, household increases, full offsets, all-source increases',[len(cut),(cut.dh>0).sum(),(cut.dh+cut.dg>=0).sum(),(cut.dtotal>0).sum()],expected)
    a=read('checks/origin-losses.csv')
    for route,key,h,ref in [('primary_intake','forward','0_to_1',[116,917,66,-10.817367]),('primary_intake','forward','1_to_6',[84,368,39,5.504924]),('lower_roll','reverse','1_to_6',[80,344,38,.447766])]:
        d=a[a.direction.str.startswith(route)&a.horizon.eq(h)].copy()
        for c in ['added','base']:d[c]=(d[c+'_forecast']-d.target)**2
        m=d.groupby('code')[['added','base']].mean()
        verify('03 '+key+' '+h+' systems, origins, wins, percent change in MSE',[len(m),len(d),(m.added<m.base).sum(),100*(m.added.mean()/m.base.mean()-1)],ref)
    a=read('04/data/enrolment.csv').query("stage=='primary' and f1<f0")
    grows=a.p1>a.p0
    share_fell=a.p1*a['pop0']<a.p0*a['pop1']
    verify('04 falling fertility, growing primary-age population, shrinking share among growing',[len(a),grows.sum(),(grows&share_fell).sum()],[97,57,47])
    a=read('05/splits.csv')
    b=a.query('series=="tax_CR.MOD.2_es" and moderator=="income"').iloc[0]
    verify('05 systems in either bracket, both, difference and Holm p',[b.low_systems+b.high_systems-b.overlap,b.overlap,b.high_r-b.low_r,min(1,b.p_diff*136)],[92,15,-.368832458,.00817453])
    verify('05 differences passing Holm',(a.holm_diff<.05).sum(),1)
    p=np.load(here/'checks/paired-check.npz')['more']
    verify('06 simulated null, 10 percent gain, opposing regions, repetitions',[(abs(p[0,0])>1).sum(),(p[0,3]>1).sum(),(abs(p[0,5])>1).sum(),p.shape[-1]],[567,10000,8,10000])
    b=read('checks/matched.csv')
    u=b.post_degree-b.pre_degree
    verify('08 job matches, firms, higher, lower, same, average pre and post shares',[len(b),b.firm_id.nunique(),(u>0).sum(),(u<0).sum(),(u==0).sum(),b.pre_degree.mean(),b.post_degree.mean()],[299,109,42,45,212,.313561,.310936])
    hs=b[b.pre_high==1]
    verify('08 matched jobs with a generic high school floor, employers, retained in some or all later ads',[len(hs),hs.firm_id.nunique(),(hs.post_high>0).sum(),(hs.post_high==1).sum()],[40,24,35,26])
    anchors=None
    for h,v in [(1,-16.109141),(2,-15.269791),(5,-10.714725)]:
        z=read('03/matched-'+str(h)+'.csv')
        keys=set(zip(z.code,z.year))
        if anchors is not None:assert keys==anchors
        anchors=keys
        m=z.groupby('code')[['base','added']].mean()
        verify(f'03 {h} year count, matched histories, origins, MSE percent change',[len(m),len(keys),100*(m.added.mean()/m.base.mean()-1)],[85,435,v])
    q=read('04/pairs.csv')
    assert len(set(q.growing)|set(q.shrinking))==68 and q.difference.abs().max()<=.1
    staff=read('04/data/annual.csv').pivot(index='code',columns='year',values='20162')
    y=100*(staff[2019]/staff[2000]-1)
    p=pd.DataFrame({'g':q.growing.map(y),'s':q.shrinking.map(y)}).dropna()
    verify('04 pairs with teacher counts and percent increases, more and fewer children',[len(p),p.g.mean(),p.s.mean()],[20,91.964,26.263],.001)
    a=read('06/performance.csv').query("shape=='regional' and dose==2").set_index('method')
    verify('06 regional assignment at two percent, simulated detections per 5000 trials for specified contrast, learned groups and variance',a.loc[['contrast','prediction','variance'],'n'],[3640,2366,314])
    a=read('07/campaign.csv').set_index('measure').number
    verify('07 ICR page 42 issued less delivered', a.certificates_issued-a.certificates_delivered,192031)
    assert a.recipients==a.certificates_delivered and a.under5_narrative+a.over5_narrative==a.certificates_issued_narrative
    verify('08 vacancy totals',read('08/inputs/annual_main.csv').n.sum(),32559)
if __name__=='__main__':
    top()
    print(json.dumps(results,indent=2))
