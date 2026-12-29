"""New synthetic test worlds for the separate, post-pilot MIX_PLAN.md. No tuning."""
from pathlib import Path
import sys
import hashlib
import json
from collections import defaultdict

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent/'pilot'))
import pilot as p
from pair_core import summary
import pandas as pd
import numpy as np

def simulate():
    ri,region,y,mask=p.load_design()
    data=defaultdict(list)
    for idx,n in enumerate([p.NT,p.NE]):
        for b in range(n):
            u=p.shocks(310+idx,b,region.shape[1])
            for k in p.BOUNDS:
                for scheme,mix in ([('test',.75)] if idx else [('distinct',0.),('matched',.75)]):
                    raw,_=p.histories(k,u,ri,region,y,blend=mix)
                    for phase in [0,1]:
                        sl=slice(phase*13,phase*13+13)
                        observed=mask[k][:,sl,:]
                        for report,m in [('historical',observed),('complete',np.ones_like(observed))]:
                            f,_=p.features(raw[:,:,sl,:],m,ri,region)
                            data[scheme,k,phase,report].append(f)
    true=np.tile(p.PAIRS,(p.NE,1))
    tr=np.tile(p.PAIRS,(p.NT,1))
    out=[]
    for k in p.BOUNDS:
        for report in ('historical','complete'):
            for ph,period in enumerate(p.PERIOD):
                evalx=np.concatenate(data['test',k,ph,report])
                rec=pd.DataFrame(dict(stage=k,report=report,period=period,world=np.arange(len(evalx)),
                                      initial=true[:,0],later=true[:,1]))
                for tag in ['distinct','matched']:
                    train=np.concatenate(data[tag,k,ph,report])
                    dist=p.score(train,tr[:,ph],evalx)
                    assert np.isfinite(dist).all()
                    rec[tag]=dist.argmax(1)
                    rec[tag+'_margin']=dist[:,0]-dist[:,1]
                out.append(rec)
    pd.concat(out).to_csv(BASE/'mixed_predictions.csv.gz',index=False,float_format='%.13g',
                          compression={'method':'gzip','mtime':0})

def tabulate():
    d=pd.read_csv(BASE/'mixed_predictions.csv.gz')
    ordered=np.tile(p.PAIRS,(p.NE,1))
    rows=[]
    grids=[]
    assert len(d)==3*2*2*3136
    for (stage,report),group in d.groupby(['stage','report']):
        keep={}
        for phase in ['initial','later']:
            sub=group[group.period==phase].sort_values('world')
            np.testing.assert_array_equal(sub.world,np.arange(3136))
            np.testing.assert_array_equal(sub[['initial','later']].values,ordered)
            target=sub[phase].to_numpy()
            for tag in ['distinct','matched']:
                guess=sub[tag].to_numpy()
                margin=sub[tag+'_margin'].to_numpy()
                hits=(guess==target).astype(float)
                keep[phase,'seven',tag]=hits.reshape(64,49).T
                for name,take in [('family',target==0),('state',target==1),('two',target<2)]:
                    v=.5+.5*np.sign(margin[take])*np.where(target[take]==0,1,-1)
                    keep[phase,name,tag]=v.reshape(64,-1).T
                cm=np.bincount(7*target+guess,minlength=49).reshape(7,7)
                assert (cm.sum(1)==448).all()
                for index,a in enumerate(p.LABEL):
                    grids.append(dict(stage=stage,report=report,period=phase,training=tag,
                                      actual=a,**dict(zip(p.LABEL,cm[index])),recall=cm[index,index]/448))
        for tag in ['distinct','matched']:
            keep['both','seven',tag]=keep['initial','seven',tag]*keep['later','seven',tag]
        for phase,method in sorted({(ph,met) for ph,met,_ in keep}):
            orig=keep[phase,method,'distinct']
            match=keep[phase,method,'matched']
            n,acc0,se0=summary(orig)
            _,acc1,se1=summary(match)
            _,change,se=summary(match-orig)
            rows.append(dict(stage=stage,report=report,period=phase,task=method,n=n,
                             distinct=acc0,se_distinct=se0,matched=acc1,se_matched=se1,
                             matched_minus_distinct=change,paired_mcse=se))
    result=pd.DataFrame(rows)
    cm=pd.DataFrame(grids)
    result.to_csv(BASE/'mixed_scores.csv',float_format='%.10g',index=False)
    cm.to_csv(BASE/'mixed_confusion.csv',float_format='%.10g',index=False)
    mins=cm.groupby(['stage','report','period','training'],as_index=False).recall.min()
    mins.to_csv(BASE/'mixed_minimum_recall.csv',index=False,float_format='%.10g')
    print(result.query('report=="historical" and task in ["seven","two"]').round(4).to_string(index=False))

if __name__=='__main__':
    assert __debug__
    p.check('CODE.sha256')
    receipt=json.loads((BASE/'mix_receipt.json').read_text())
    assert hashlib.sha256((BASE/'MIX_PLAN.md').read_bytes()).hexdigest()==receipt['sha256']
    if '--summary-only' not in sys.argv:
        simulate()
    tabulate()
