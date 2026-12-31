"""Run from MASSMECH. Stage corrections in a temporary directory and save the aggregate audit beside this script."""
from pathlib import Path
import tempfile,shutil,subprocess,sys,os
import numpy as np,pandas as pd
from scipy.stats import false_discovery_control
R=Path.cwd()
out=Path(__file__).resolve().parent
m=R/'matrix-dec31'
ref=R/'did-review'
screen=R/'did-screen'
u=pd.read_csv(m/'uis.csv').pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE').sort_index()
u.index.names=['country','year']
p=pd.read_csv(m/'panel.csv.gz').set_index(['country','year'],verify_integrity=True).sort_index()
assert p.groupby(level=0).size().eq(27).all()
old=p.copy()
audit=[]
for j,stage,k1,k2 in [(1,'primary','21500','21502'),(2,'lower_general','41933','41934')]:
    r1=u[f'REPR.{j}.G1.CP']
    r2=u[f'REPR.{j}.G2.CP']
    def ahead(x):
        key=pd.MultiIndex.from_arrays([x.index.get_level_values(0),x.index.get_level_values(1)+1])
        return x.reindex(key).set_axis(x.index)
    g1=100*ahead(u[k1])/r1.where(r1>=.1)
    g2=100*ahead(u[k2])/r2.where(r2>=.1)
    promoted=ahead(g2-u[k2])
    loss=100-r1-100*promoted/g1
    new={'grade1_size':100*np.log(g1.where(g1>0)),'grade1_loss':loss.where(loss.between(0,100)&(g1>=100))}
    for k,x in new.items():
        col=stage+'_'+k
        a=p[col]
        v=x.reindex(p.index)
        p[col]=v
        both=a.notna()&v.notna()
        audit.append(dict(series=col,old=a.count(),corrected=v.count(),common=both.sum(),mean_change=(v-a).mean(),median_absolute_change=(v-a).abs().median(),changed=(both&(abs(v-a)>1e-6)).sum()))
pd.DataFrame(audit).to_csv(out/'coverage.csv',index=False)
fields=[x for x in p.columns if x.endswith(('grade1_size','grade1_loss'))]
assert p.drop(columns=fields).equals(old.drop(columns=fields))
p[fields].reset_index().to_csv(out/'grade-series.csv.gz',index=False,compression={'method':'gzip','mtime':0})
def run(script,folder):
    subprocess.run([sys.executable,script],cwd=folder,check=True)
def affected(d):
    text=d['contrast'] if 'contrast' in d else d['outcome']
    if 'exposure' in d:text=text+' '+d['exposure']
    return text.str.contains('grade1_(?:loss|size)|log_grade1|first grade size',na=False)
def adjust(d,keys):
    for _,f in d.groupby(keys,dropna=False):
        v=f.p.fillna(1).to_numpy()
        idx=np.argsort(v)
        d.loc[f.index,'holm']=np.minimum(1,np.maximum.accumulate(v[idx]*np.arange(len(idx),0,-1)))[np.argsort(idx)]
    return d
def global_adjust(d):
    x=d.p.fillna(1).to_numpy()
    idx=np.argsort(x)
    d['holm_all']=np.minimum(1,np.maximum.accumulate(x[idx]*np.arange(len(idx),0,-1)))[np.argsort(idx)]
    for k,method in [('by_all','by'),('bh_all','bh')]:d[k]=false_discovery_control(x,method=method)
    return d
def compare(previous,current,keys,output,metric='did',adj='holm'):
    orig=previous.set_index(keys)
    upd=current.set_index(keys)
    assert orig.index.is_unique and upd.index.is_unique
    joined=orig[[metric,adj]].join(upd[[metric,adj]],lsuffix='_old',rsuffix='_new',how='outer')
    joined['old_reject']=joined[adj+'_old']<.05
    joined['new_reject']=joined[adj+'_new']<.05
    joined['sign_change']=joined[metric+'_old']*joined[metric+'_new']<0
    joined['difference']=joined[metric+'_new']-joined[metric+'_old']
    joined.reset_index().to_csv(out/output,index=False,compression={'method':'gzip','mtime':0} if output.endswith('gz') else None)
    return joined
with tempfile.TemporaryDirectory() as name:
    work=Path(name)
    for f in ['matrix.py','units.csv','income.csv','structure.csv','aligned.py','events.py','changes.py','policy.csv','primary_aid.csv']:
        shutil.copyfile(m/f,work/f)
    p.reset_index().to_csv(work/'panel.csv.gz',index=False)
    if '--resume' in sys.argv:shutil.copyfile(out/'matrix.csv.gz',work/'matrix.csv.gz')
    else:run('matrix.py',work)
    old_matrix=pd.read_csv(m/'matrix.csv.gz')
    new_matrix=pd.read_csv(work/'matrix.csv.gz')
    keys=['exposure','outcome','design','scope']
    for f in [old_matrix,new_matrix]:assert not f.duplicated(keys).any()
    def unaffected(f):return f[~affected(f)].set_index(keys).sort_index()
    common=unaffected(old_matrix)
    new=unaffected(new_matrix)
    assert common.index.equals(new.index)
    assert np.allclose(common.did,new.did,atol=1e-7)
    assert np.allclose(common.p,new.p,equal_nan=True,atol=1e-7)
    shutil.copyfile(work/'matrix.csv.gz',out/'matrix.csv.gz')
    if '--resume' not in sys.argv:shutil.copyfile(work/'coverage.csv',out/'matrix-coverage.csv')
    compare(old_matrix[affected(old_matrix)],new_matrix[affected(new_matrix)],keys,'matrix-changes.csv.gz')
    compare(old_matrix[old_matrix.holm<.05],new_matrix[new_matrix.holm<.05],keys,'matrix-rejections.csv')
    for script,filename in [('aligned.py','trajectories'),('events.py','events')]:
        if '--resume' in sys.argv:continue
        run(script,work)
        original=pd.read_csv(m/(filename+'.csv'))
        changed=pd.read_csv(work/(filename+'.csv'))
        keys=['study','stage','outcome','group','mode']
        compare(original[affected(original)],changed[affected(changed)],keys,filename+'-changes.csv','change_gap')
        shutil.copyfile(work/(filename+'.csv'),out/(filename+'.csv'))
        shutil.copyfile(work/(filename+'_cases.csv.gz'),out/(filename+'_cases.csv.gz'))
    for f in ['run268.py','extras.py']:
        text=(ref/f).read_text()
        if f=='run268.py':
            import re
            text=re.sub(r"^R=Path\(.*\)$","R=Path("+repr(str(R))+")",text,flags=re.M)
        (work/f).write_text(text)
    (work/'follow.py').write_text((screen/'follow.py').read_text().replace("source=pd.read_csv('screen/trends.csv')",''))
    (work/'screen.py').write_text('def adjust(f):\n    return f\n')
    sys.path.insert(0,str(work))
    os.chdir(work)
    import run268 as rt, extras as ex, follow
    rt.run(1,'primary first grade size first sustained rise',['primary_gross','primary_nonrepeat','primary_completion'],rule=rt.first('primary_grade1_size',5),note='Grade 1 stock proxy, includes repeaters')
    rt.run(53,'primary_teachers_per_child',['primary_grade1_loss'],extra=True)
    ex.birth()
    rows=pd.DataFrame(rt.results)
    rows=rows[affected(rows)].copy()
    rows.loc[rows.ID=='M053','ID']='M051'
    rows['table']=np.where(rows.contrast.str.contains('log_grade1'),'extra','panel')
    keys=['ID','contrast','unit','sample','kind','method']
    def replace_rows(table,rows):
        subset=table[~affected(table)]
        merged=pd.concat([subset,rows],ignore_index=True)
        assert not merged.dropna(subset=['ID']).duplicated(keys).any()
        return merged
    old_review=pd.read_csv(ref/'estimates.csv')
    new_review=replace_rows(old_review,rows)
    for _,g in new_review.groupby('ID'):
        ix=g.p.dropna().sort_values().index
        new_review.loc[ix,'q_bh']=false_discovery_control(new_review.loc[ix,'p'])
        new_review.loc[ix,'holm']=np.minimum(1,np.maximum.accumulate(new_review.loc[ix,'p'].to_numpy()*np.arange(len(ix),0,-1)))
    new_review.to_csv(out/'review.csv',index=False)
    original=pd.read_csv(screen/'corrected.csv')
    corrected=global_adjust(replace_rows(original,rows))
    corrected.to_csv(out/'screen.csv',index=False)
    compare(original[affected(original)],corrected[affected(corrected)],keys,'screen-changes.csv','did','holm_all')
    renew=[]
    for cat,x,t0,y,comment in follow.jobs:
        if any(('grade1_size' in k or 'grade1_loss' in k) for k in [x,y]):
            z=follow.calc(cat,x,t0,y,'full')
            if z is not None:renew.append(z)
    newtests=pd.DataFrame(renew)
    newtests['p']=newtests.effect_p
    oldtests=pd.read_csv(screen/'new_tests.csv')
    current=global_adjust(pd.concat([oldtests[~affected(oldtests)],newtests],ignore_index=True))
    current.to_csv(out/'follow-up.csv',index=False)
    compare(oldtests[affected(oldtests)],current[affected(current)],['category','exposure','outcome','mode'],'follow-changes.csv','effect','holm_all')
    prev=pd.read_csv(screen/'all_tests.csv')
    alt=prev[~prev.family.isin(['corrected','new_tests'])].copy()
    combined=global_adjust(pd.concat([corrected.assign(family='corrected'),current.assign(family='new_tests'),alt],ignore_index=True))
    combined.to_csv(out/'all-tests.csv',index=False)
    print('matrix',len(old_matrix),len(new_matrix),int((old_matrix.holm<.05).sum()),int((new_matrix.holm<.05).sum()))
    for label,x,y in [('review',old_review,new_review),('screen',original,corrected),('follow',oldtests,current),('combined',prev,combined)]:
        print(label,len(x),len(y),'changed measures',affected(x).sum(),affected(y).sum())
        if 'holm_all' in x:print('rejections',sum(x.holm_all<.05),sum(y.holm_all<.05))
    print('complete')
