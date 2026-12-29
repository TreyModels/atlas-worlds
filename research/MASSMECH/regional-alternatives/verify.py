"""Reconstruct the network exposures and cross-check within regressions using explicit dummies."""
from models import *
import hashlib
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import lsqr
for l in (D/'INPUTS.sha256').read_text().splitlines():
    h,f=l.split('  ')
    assert hashlib.sha256((D/f).read_bytes()).hexdigest()==h
def read(k):return pd.read_csv(R/(k+'.csv'))
q=read('old_audit')
assert len(q)==95
delta=q.diffusion_pass.astype(int)-q.development_pass.astype(int)
assert (delta==1).sum()==4 and (delta==-1).sum()==1
assert ((q.loc[delta==1,'diffusion']>0)&(q.loc[delta==1,'observed']<0)).all()
assert q.flat_pass.sum()==94
peers=read('peer_roster')
a=panel().query("stage=='primary'").set_index(['code','year'])
fold=a.fold.groupby('code').first()
regions=a.region.groupby('code').first()
for r in peers.itertuples():
    for grp,home in [(r.rcodes,True),(r.ocodes,False)]:
        ids=set(grp.split())
        assert r.code not in ids and len(ids)==r.n and 3<=len(ids)<=5
        assert all(fold[i]<3 and (regions[i]==r.region)==home for i in ids)
p=read('forecast_cases')
p['gain_r']=abs(p.outE-p.rich)-abs(p.outE-p.rich_plus)
for r in read('gain').query("omit=='none'").itertuples():
    s=p[(p['sample']==r.sample)&(p.stage==r.stage)]
    assert len(s)==r.windows and s.code.nunique()==r.systems
    d=((s[r.reference]-s.outE).abs()-(s[r.challenger]-s.outE).abs()).groupby(s.code).mean()
    assert abs(d.mean()-r.gain)<1.e-7
cases=read('policy_cases')
link=pd.read_csv(D/'data/links.csv')
dur=pd.read_csv(D/'data/duration.csv').set_index(['code','year']).years
def jump(i,t):return int(dur[i,t]-dur[i,t-1]>=1 and dur[i,t+1]>=dur[i,t])
for rec in read('policy').itertuples():
    dat=cases[cases.network==rec.network].copy()
    ids=set(dat.code)
    edge=link[link.contig==1] if rec.network=='border' else link[(link.contig==0)&(link.comlang_off==1)]
    sets={i:set() for i in ids}
    for i,j in edge.values[:,:2]:
        if i in ids and j in ids:sets[i].add(j);sets[j].add(i)
    assert sum(map(len,sets.values()))==rec.links*2
    def prior(i,t):return int(any(jump(i,h) for h in range(t-4,t-1)))
    bits={(i,t):prior(i,t) for i in ids for t in range(2003,2025)}
    for r in dat.itertuples():
        assert jump(r.code,r.year)==r.extended
        expected=sum(bits[j,r.year] for j in sets[r.code])/len(sets[r.code])
        assert abs(expected-r.earlier_peer_fraction)<1e-9
    F=pd.DataFrame({'unit':dat.code,'period':dat.code.map(regions)+dat.year.astype(str),'duration':dat.previous.astype(str)})
    controls=pd.get_dummies(F,dtype=float).values
    lag=np.array([bits[i,t] for i,t in zip(dat.code,dat.year)])
    k1=pd.MultiIndex.from_arrays([dat.code,dat.year-1])
    k4=pd.MultiIndex.from_arrays([dat.code,dat.year-4])
    X=a.loc[k1,['inc','urban','fertility','wage_emp']].reset_index(drop=True)
    X['change']=X.inc-a.loc[k4,'inc'].values
    X.index=dat.index
    filled=X.fillna(X.groupby(dat.year).transform('median'))
    z=np.c_[dat.earlier_peer_fraction,controls,lag,filled,X.isna()]
    norm=np.maximum(np.linalg.norm(z,axis=0),1)
    effect=lsqr(csr_matrix(z/norm),dat.extended.values,atol=1.e-12,btol=1.e-12,iter_lim=5000)[0][0]/norm[0]
    assert abs(10*effect-rec.points_per_10pp)<1.e-6
    dist=read('policy_random').query("network==@rec.network").points_per_10pp
    ref=2*(1+min(sum(dist>=10*effect),sum(dist<=10*effect)))/2000
    assert abs(ref-rec.p_reference)<1.e-7
    print(rec.network,rec.systems,rec.extensions,round(effect*10,5),ref)
b=read('border_sequences')
assert len(b)==31 and b.same.sum()==8
print('Input integrity, margins, peer sets, forecast scores, law changes, exposure shares, explicit fixed effects and randomisation scores verified.')
