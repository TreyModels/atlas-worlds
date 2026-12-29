"""MASSMECH temporary expansions. Offline, synthetic, no records of people."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key] = '1'
from pathlib import Path
import csv, gzip, hashlib, io, itertools, json, platform, sys
import numpy as np

HERE=Path(__file__).resolve().parent
N=1024
ROOT=29122026
T=29
# Start share (centre, low, high), graduation delay in years.
LEVELS={'primary':((.80,.62,.98),6),'upper_secondary':((.515,.25,.78),3),
        'tertiary':((.24,.06,.42),4)}
STARTS=['centre','low','high']
STRENGTH=[1.,.5,1.5]
# Affordability margin, maximum incremental public investment per year, spare places.
CONSTRAINTS={'reference':(.12,.04,0.), 'tight_affordability':(.005,.04,0.),
             'tight_investment':(.12,.004,0.), 'spare_places':(.12,.04,.08)}
PULSES=['government','household','employer']
MODES=['full','no_productivity','no_position','no_floor','no_government','no_employer','none']
OUTCOMES=['enrolment','desired','affordable','effective_demand','investment','capacity',
          'credential_stock','jobs_requiring','new_credentials']
KEYS=['level','start','initial','strength','environment','pulse','mode','outcome']
METRICS=['G4','G5','G14','G29','late','A','late_minus_first_five','treated_growth',
         'untreated_growth','vs_none_A','full_minus_mode_A']
CENTRAL=lambda s,g,c: s==0 and g==1 and c=='reference'
SHOCK_SDS=np.array([.006,.006,.0015,.004,.002])
MASK=np.ones((5,len(MODES),1,1))
MASK[np.arange(5),np.arange(1,6),0,0]=0
MASK[:,-1]=0

def settings():
    return itertools.product(LEVELS,range(3),STRENGTH,CONSTRAINTS)

def disturbances(idx,n=N):
    # Separate stream per setting and source. Rows are independent histories.
    return np.array([np.random.Generator(np.random.PCG64(
        np.random.SeedSequence([ROOT,idx,j]))).standard_normal((n,T)).T * sd
        for j,sd in enumerate(SHOCK_SDS)]).transpose(1,0,2)

def pulses(scale=1.):
    # year x initiating channel x mode (broadcast) x arm x replicate (broadcast).
    p=np.zeros((T,3,1,4,1))
    p[:4,:,0,1:,0]=scale*np.eye(3)
    assert not p[4:].any() and not p[:,:,:,0].any()
    return p

def simulate(setting, z, intensity=1.):
    level,start,g,environment=setting
    choices,lag=LEVELS[level]
    e0=choices[start]
    margin,cap,spare=CONSTRAINTS[environment]
    a0,k0=min(1.,e0+margin),min(1.,e0+spare)
    q0=.8*e0
    r0=.5*q0
    dep=.10
    i0=dep*k0
    p=pulses(intensity)
    shape=(len(MODES),4,z.shape[-1])
    x=np.empty((len(OUTCOMES),T,*shape))
    e=d=w=e0
    k=k0
    q=q0
    r=r0
    wage=0.
    for t,errors in enumerate(z):
        zd,za,zi,zv,zr=errors
        sg,hh,em=p[t]
        prod,pos,floor,gov,firm=MASK if t>=4 else (1.,)*5
        # Graduates of cohorts that first entered lag years ago.
        entrants=.8*(x[0,t-lag] if t>=lag else e0)
        q=.88*q+.12*entrants
        y=prod*.80*(q-q0)
        # Technical complementarity and a scarcity discount on pay.
        # The eligibility rule is separate and can change with no gain in output.
        wage=.65*wage+.35*(firm*g*(.55*y-.12*(q-q0))+zv)
        r=np.clip(.70*r+.30*(r0+firm*floor*g*.55*(q-q0)+zr),0.,1.)
        # Demand, then investment and provision. The previous year's shortage
        # is measured relative to its starting value, including any spare places.
        shortage=(w-e0)-(k-k0)
        desire=e0+.030*sg+.055*hh+.055*em+zd
        desire=desire+g*(.40*pos*(e-e0)+.48*y+.16*gov*(k-k0))
        desire=desire+firm*(.90*wage+.85*floor*(r-r0))
        d=np.clip(.35*d+.65*desire,0.,1.)
        a=np.clip(a0+.055*sg+.075*hh+g*(.45*y+.15*gov*(k-k0))+za,0.,1.)
        w=np.minimum(d,a)
        # A temporary grant can exceed the ordinary budget ceiling. The same
        # ceiling applies again immediately when the grant ends.
        commitment=gov*g*(.18*shortage+.125*y)+zi
        inv=np.clip(i0+commitment,0.,i0+cap)+.022*sg
        k=np.clip((1-dep)*k+inv,0.,1.)
        e=np.minimum(k,w)
        for j,val in enumerate((e,d,a,w,inv,k,q,r,entrants)):
            x[j,t]=val
    assert x.min()>=0 and x.max()<=1
    assert (x[:,:4]==x[:,:4,:1]).all()
    assert (x[0]==np.minimum(x[5],x[3])).all()
    assert (x[3]==np.minimum(x[1],x[2])).all()
    # With no responsive public investment there can be no new paired spending
    # gap after withdrawal, although the inherited seats can still differ.
    assert (x[4,4:,-1]==x[4,4:,-1,:1]).all()
    return x*100  # percentage points of the relevant denominator

def contrasts(x):
    # outcome x mode x initiating actor x replicate, in points.
    def diff(a):
        return a[:,:,1:]-a[:,:,:1]
    initial=x[:,3]
    late=x[:,-5:].mean(axis=1)
    delta=late-initial
    A=diff(delta)
    return [diff(initial),diff(x[:,4]),diff(x[:,13]),diff(x[:,28]),diff(late),
            A,diff(late-x[:,4:9].mean(axis=1)),delta[:,:,1:],
            np.broadcast_to(delta[:,:,:1],A.shape),A-A[:,-1:],A[:,:1]-A]

def stats(y):
    return y.mean(axis=-1),y.std(axis=-1,ddof=1)/np.sqrt(y.shape[-1])

def describe(x):
    diffs=contrasts(x)
    avg,se=stats(np.stack(diffs,axis=-2))
    low=avg-2*se
    passed=[(low[...,0]>0)&(low[...,5]>t)&(low[...,7]>0)&(low[...,9]>t) for t in (0,1,2)]
    # Pairing diagnostic compares variances of paired and hypothetical
    # independent-arm estimates of A for the same replication count.
    v_t=np.var(diffs[7],axis=-1,ddof=1)
    v_c=np.var(diffs[8],axis=-1,ddof=1)
    sd=diffs[5].std(axis=-1,ddof=1)
    ratio=np.divide(sd**2,v_t+v_c,out=np.full_like(sd,np.nan),where=v_t+v_c>0)
    q05,q95=np.quantile(diffs[5],[.05,.95],axis=-1)
    return avg,se,passed,sd,q05,q95,ratio

def encode(row):
    return [format(v,'.10g') if isinstance(v,(float,np.floating)) else v for v in row]

def write_table(name,headers,rows):
    target=HERE/name
    with target.open('wb') as f:
        stream=gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) if target.suffix=='.gz' else f
        with io.TextIOWrapper(stream,encoding='utf8',newline='') as out:
            c=csv.writer(out,lineterminator='\n')
            c.writerow(headers)
            c.writerows(encode(row) for row in rows)

def check_digest(filename):
    for line in (HERE/filename).read_text().splitlines():
        h,f=line.split('  ')
        if hashlib.sha256((HERE/f).read_bytes()).hexdigest()!=h:
            raise ValueError(f+' does not match freeze')

def checks():
    # Baselines with no shocks or intervention must remain fixed.
    for s in settings():
        x=simulate(s,np.zeros((T,5,1)),0)
        assert np.max(abs(x-x[:,:1]))<1e-10
        assert abs(x[0,0,0,0,0]-100*LEVELS[s[0]][0][s[1]])<1e-10
    sample=next(settings())
    z=disturbances(200,8)
    assert np.array_equal(z,disturbances(200,8))
    x=simulate(sample,z,0)
    assert (x==x[:,:,:,:1]).all()
    x=simulate(sample,np.zeros_like(z))
    # First-year enrolment after the government transfer in the reference system.
    assert abs(x[0,0,0,1,0]-(80+.65*3))<1e-10
    assert abs(x[5,0,0,1,0]-82.2)<1e-10
    assert abs(x[0,0,0,2,0]-80)<1e-10
    # No additional primary graduates until year 7. No new feedback in the
    # removed arm should keep the household willingness premium from decaying.
    assert np.max(abs(x[8,:6]-64))<1e-10
    assert np.allclose(x[1,4,-1]-80,.35*(x[1,3,-1]-80))
    print('Initial conditions, arithmetic, ablations, withdrawal and placebo checked.',flush=True)

def run():
    check_digest('PROTOCOL.sha256')
    check_digest('CODE.sha256')
    checks()
    rows,central,tracks=[],[],[]
    headers=KEYS+[k for metric in METRICS for k in (metric,metric+'_mcse')]
    headers+=['A_sd','A_p05','A_p95','paired_variance_ratio','pass0','pass1','pass2']
    for idx,setting in enumerate(settings()):
        level,s,g,c=setting
        central_run=CENTRAL(s,g,c)
        x=simulate(setting,disturbances(idx))
        avg,se,passes,sd,q05,q95,ratio=describe(x)
        for j,m,p in itertools.product(range(len(OUTCOMES)), range(len(MODES)),range(3)):
            ii=(j,m,p)
            key=[level,STARTS[s],LEVELS[level][0][s],g,c,PULSES[p],MODES[m],OUTCOMES[j]]
            row=key+[v for pair in zip(avg[ii],se[ii]) for v in pair]
            row.extend([sd[ii],q05[ii],q95[ii],ratio[ii]])
            row.extend([int(test[ii]) if j==0 else '' for test in passes])
            rows.append(row)
            if central_run:
                central.append(row)
                yt=x[j,:,m,p+1]
                yc=x[j,:,m,0]
                vals=[v for a in (yt,yc,yt-yc) for v in stats(a)]
                for t,vs in enumerate(zip(*vals),start=1):
                    tracks.append(key+[t]+list(vs))
        if idx%18==0:
            print('Completed setting',idx+1,flush=True)
        del x
    assert len(rows)==108*len(OUTCOMES)*7*3 and len(central)==3*len(OUTCOMES)*7*3
    write_table('all_settings.csv.gz',headers,rows)
    write_table('central.csv',headers,central)
    write_table('annual.csv.gz',KEYS+['year','treated','treated_mcse','control','control_mcse',
                                   'gap','gap_mcse'],tracks)
    selected=[dict(zip(headers,r)) for r in central if r[6]=='full' and r[7]=='enrolment']
    flags=[r['level']+'/'+r['pulse'] for r in selected if max(r['A_mcse'],r['vs_none_A_mcse'])>.2]
    meta=dict(python=sys.version.split()[0],numpy=np.__version__,platform=platform.system(),
              architecture=platform.machine(),root=ROOT,n=N,settings=108,independent_histories=108*N,
              arm_paths=108*N*7*4,annual_steps=T,precision_misses=flags,excluded=0,
              bridge_protocol='e4e8ca0c-e119-46cf-b42b-f507609cf25a')
    (HERE/'run.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta)

if __name__=='__main__':
    run()
