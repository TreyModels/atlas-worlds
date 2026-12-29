"""Post-result diagnostics. Read DIAGNOSTIC_PLAN.md before interpreting."""
from experiment import (settings, disturbances, simulate, contrasts, stats, check_digest,
                        write_table, np, T, LEVELS, STARTS, PULSES, KEYS, N)

def components(v):
    # time x arm x history. Centre vs mismatch decomposition of min(w,k).
    centre=.5*(v[3]+v[5])
    penalty=.5*abs(v[3]-v[5])
    def growth(z):
        return z[-5:].mean(axis=0)-z[3]
    assert np.allclose(growth(centre)-growth(penalty),growth(v[0]))
    return [growth(centre).mean(axis=-1),-growth(penalty).mean(axis=-1)]

def score(x):
    diff=contrasts(x[:1])
    # Initial, net widening, change treated and untreated, net over none.
    y=np.stack([diff[i][0,0] for i in (0,5,7,8,9)])
    mu,se=stats(y) if y.shape[-1]>1 else (y[...,0],np.zeros_like(y[...,0]))
    good=(mu-2*se>np.array([0,1,0,-np.inf,1])[:,None]).all(axis=0)
    return mu,se,good,y[1]

def shift(z,h,em):
    # Same disturbances for all arms. Add offsets to the intervention on
    # desired places, exactly cancelling its original value where necessary.
    expanded=np.broadcast_to(z[:,:,None,None,:],(T,5,1,4,N)).copy()
    expanded[:4,0,0,2,:]+=h-.055
    expanded[:4,0,0,3,:]+=np.asarray(em)[:,None]-.055
    assert np.array_equal(expanded[4:],np.broadcast_to(z[4:,:,None,None,:],expanded[4:].shape))
    return expanded

def diagnostics():
    check_digest('CODE.sha256')
    check_digest('DIAGNOSTIC.sha256')
    det,alt=[],[]
    for idx,s in enumerate(settings()):
        level,start,g,c=s
        keys=[level,STARTS[start],LEVELS[level][0][start],g,c]
        baseline=simulate(s,np.zeros((T,5,1)))
        assert np.max(abs(baseline[0,:,0,0]-100*keys[2]))<1e-9
        mu0,_,p0,_=score(baseline)
        x=simulate(s,disturbances(idx))
        mu,se,ps,_=score(x)
        f=x[:,:,0]
        centre,mismatch=components(f)
        hit=[np.mean(np.any(f[j,4:]>=100-1e-10,axis=0),axis=-1) for j in (0,1,5)]
        near=np.mean(f[0,-1]>=99,axis=-1)
        for k,p in enumerate(PULSES):
            row=keys+[p]+list(mu[:,k])+[int(ps[k])]+list(mu0[:,k])+[int(p0[k])]
            row+= [v[a] for a in (k+1,0) for v in (centre,mismatch,*hit,near)]
            det.append(row)
        del f,x
        z=disturbances(1000+idx)
        ref=simulate(s,z)
        m,sr,pr,orig=score(ref)
        del ref
        for h,em in [(0.,[.022,.044,.066,.088]),(.0275,[.055]*4)]:
            run=simulate(s,shift(z,h,em))
            ma,sa,pa,variant=score(run)
            assert np.allclose(variant[0],orig[0])
            for k in ([1,2] if h==0 else [1]):
                name='employer_phased' if k==2 else ('affordability_only' if h==0 else 'half_willingness')
                effect,err=stats(variant[k]-orig[k])
                row=keys+[PULSES[k],name]
                row+=list(m[:,k])+[sr[1,k],int(pr[k])]
                row+=list(ma[:,k])+[sa[1,k],int(pa[k]),effect,err]
                alt.append(row)
            del run
    basekeys=['G4','A','treated_growth','untreated_growth','vs_none_A']
    headers=KEYS[:6]+[p+k for p in ('','quiet_') for k in basekeys+['pass1']]
    headers+=[a+k for a in ('treated_','control_') for k in ('midpoint','minus_mismatch',
                'ever_enrolment_100','ever_desired_100','ever_capacity_100','final_enrolment_ge99')]
    write_table('noise.csv',headers,det)
    headers=KEYS[:6]+['alternative']+[p+k for p in ('reference_','variant_')
             for k in basekeys+['A_mcse','pass1']]+['variant_minus_reference_A','paired_mcse']
    write_table('pathways.csv',headers,alt)

if __name__=='__main__':
    diagnostics()
