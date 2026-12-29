"""Seven Philippine DHS rounds, survey-weighted aggregate outputs only."""
from inputs import *
from scipy.stats import t
import hashlib
out=Path(__file__).resolve().parent
root=Path(sys.argv[1]).expanduser()
assert hashlib.sha256((out/'design.md').read_bytes()).hexdigest()==(out/'design.sha256').read_text().split()[0]
rows=[]; ledger=[]; estimates={}; changes=[]
for yr in extras:
    d,files=load(root,yr)
    for f in files:ledger.append([yr,f.name,hashlib.sha256(f.read_bytes()).hexdigest()])
    # HV022 is missing in 2003, one or more singleton strata in 2008.
    s=(d.hv023 if yr==2003 else d.hv024 if yr==2008 else d.hv022)
    assert not s.isna().any() and not d.hv021.isna().any()
    assert s.groupby(d.hv021).nunique().max()==1
    pid,labels=pd.factorize(d.hv021)
    stratum=s.groupby(d.hv021).first().loc[labels].to_numpy()
    sid,st=np.unique(stratum,return_inverse=True)
    ns=np.bincount(st)
    assert min(ns)>=2
    dof=len(labels)-len(ns)
    w=d.hv005.to_numpy(float)
    sex=d.hv104.to_numpy()
    age=d.hv105.to_numpy()
    ok=d.hv103.eq(1).to_numpy()&np.isin(sex,[1,2])
    cat=d.hv109.to_numpy()
    years=d.hv108.to_numpy()
    q=d.hv270.to_numpy()
    urban=d.hv025.to_numpy()
    def se(influence):
        centered=influence-(np.bincount(st,weights=influence)/ns)[st]
        return np.sqrt(np.sum(ns[st]/(ns[st]-1)*centered**2))
    def fit(sample,valid,y,std=False):
        sample=ok&sample
        mask=sample&valid
        if mask.sum()<100 or len(np.unique(pid[mask]))<20:return
        if min((mask&y).sum(),(mask&~y).sum())<10:return
        missing=1-w[mask].sum()/w[sample].sum()
        if missing>.15:return
        cells=(age*2+sex)[mask].astype(int) if std else np.zeros(mask.sum(),int)
        _,i=np.unique(cells,return_inverse=True)
        if std and (min(np.bincount(i))<15 or len(np.unique(i))!=20):return
        denom=np.bincount(i,weights=w[mask])
        prob=np.bincount(i,weights=w[mask]*y[mask])/denom
        scores=np.bincount(pid[mask],weights=100*w[mask]/(denom[i]*len(prob))*(y[mask]-prob[i]),minlength=len(labels))
        assert np.isclose(scores.sum(),0)
        return (100*prob.mean(),scores,round(mask.sum(),-1),100*missing)
    def add(window,measure,group,record):
        if record is None:return
        val,infl,count,miss=record
        err=se(infl)
        k=t.ppf(.975,dof)
        rows.append([yr,window,measure,group,count,miss,val,err,val-k*err,val+k*err])
        estimates[yr,window,measure,group]=(val,err)
    def report(window,measure,sample,valid,y,groups,standard=False):
        r={}
        for name,m in groups.items():
            rec=fit(sample&m,valid,y,standard)
            if rec is not None:r[name]=rec;add(window,measure,name,rec)
        for x,b in [('top40','bottom40'),('urban','rural'),('secondary_only','below_secondary'),('higher','secondary_only'),('women','men')]:
            if x in r and b in r:
                add(window,measure,x+' minus '+b,(r[x][0]-r[b][0],r[x][1]-r[b][1],None,None))
    def span(a,b):return (age>=a)&(age<=b)
    groups={'all':True,'rural':urban==2,'urban':urban==1,'bottom40':np.isin(q,[1,2]),'top40':np.isin(q,[4,5]),'women':sex==2,'men':sex==1}
    valid=np.isin(cat,range(6))
    # Additional checks after seeing the initial run: wealth contrasts for secondary
    # only and higher, and attendance in Q3-5. No respondent scored as completed
    # secondary in the 1998 recode, so omit that threshold and use HV108 separately.
    groups['q3_to_q5']=np.isin(q,[3,4,5])
    if yr==1998: assert not (cat[ok]==4).any()
    outcomes={'primary_or_more':(valid,cat>=2),'secondary_or_more':(valid,cat>=4),'higher':(valid,cat==5),'at_least_10_years':((years>=0)&(years<=25),years>=10)}
    for window,domain in [('25-34',span(25,34)),('30-39',span(30,39)),('approx_1964-68',span(yr-1968,yr-1964))]:
        for key,(v,r) in outcomes.items():
            if yr==1998 and key=='secondary_or_more':continue
            report(window,key,domain,v,r,groups if window!='approx_1964-68' else {'all':True})
            if window=='25-34':
                report(window,key+'_age_sex',domain,v,r,{'all':True},True)
                add(window,key+'_urban_weight','all',fit(domain,v&np.isin(urban,[1,2]),urban==1))
        if window!='approx_1964-68' and yr!=1998:
            report(window,'secondary_only',domain,valid,cat==4,groups)
            report(window,'higher_if_secondary_or_more',domain&valid&(cat>=4),valid,cat==5,groups)
    if yr in [2003,2017,2022]:
        for a,b in [(16,17),(18,20)]:
            att=d.hv121.isin([1,2]).to_numpy()
            v=d.hv121.isin([0,1,2]).to_numpy()
            report(f'{a}-{b}','attended',span(a,b),v,att,groups)
            # One denominator across level components. Report any attendance again
            # on that denominator so changes add up without a missing-level residual.
            va=v&(~att|d.hv122.isin([0,1,2,3]).to_numpy())
            for key,m in [('attended_level_known',att),('secondary_attendance',att&d.hv122.eq(2).to_numpy()),('higher_attendance',att&d.hv122.eq(3).to_numpy()),('at_most_secondary_attendance',att&d.hv122.le(2).to_numpy())]:
                report(f'{a}-{b}',key,span(a,b),va,m,groups)
            if yr==2022:
                now=d.sh19b
                vv=v&(~att|now.between(0,802).to_numpy())
                report(f'{a}-{b}','senior_high_attendance',span(a,b),vv,att&now.between(301,308).to_numpy(),groups)
                report(f'{a}-{b}','bachelors_or_above_attendance',span(a,b),vv,att&now.between(601,802).to_numpy(),groups)

    if yr>=2008:
        f,u,b=extras[yr]
        has=d[u].eq(1)|d[b].eq(1)
        both=d[u].eq(0)&d[b].eq(0)
        vk=has|both
        if yr!=2017:vk=vk|d[f].eq(0)
        report('25-34','SSS_GSIS_age_sex',span(25,34),vk.to_numpy()&valid,has.to_numpy(),{'all':True,'below_secondary':cat<4,'secondary_only':cat==4,'higher':cat==5},True)
        report('25-34','SSS_GSIS',span(25,34),vk.to_numpy()&valid,has.to_numpy(),{'all':True,'below_secondary':cat<4,'secondary_only':cat==4,'higher':cat==5})
    if yr==2022:
        g=d.sh17b
        # How many adolescents in households in Q3-5 were out of school and
        # had not completed the relevant diploma? SH17B cannot tell us intent.
        school=g.isin([0,1,2,101,102,103,104,105,106,201,202,203,204,205,*range(301,309)])|g.between(401,802)
        grad=g.isin([205,302,304,306,308])|g.between(401,802)
        for a,b in [(16,17),(18,20)]:
            report(f'{a}-{b}','out_below_diploma',span(a,b),v&(school.to_numpy()|(cat==0)),~att&~grad.to_numpy(),groups)
        for a,b in [(25,34),(30,39)]:
            dom=span(a,b)
            known=g.isin([0,1,2,101,102,103,104,105,106,201,202,203,204,205,*range(301,309)])|g.between(401,802)
            complete=g.isin([205,302,304,306,308])|g.between(401,802)
            report(f'{a}-{b}','named_secondary_or_more',dom,known.to_numpy()|(cat==0),complete.to_numpy(),groups)
            report(f'{a}-{b}','named_above_secondary',dom,known.to_numpy()|(cat==0),g.between(401,802).to_numpy(),groups)
pd.DataFrame(ledger,columns=['year','source_file','sha256']).to_csv(out/'dhs_sources.csv',index=False)
z=pd.DataFrame(rows,columns='year age measure group unweighted_n_rounded miss_pct pct_or_gap se lo hi'.split())
z.to_csv(out/'dhs.csv',index=False,float_format='%.6f')
for (y,w,k,g),(val,err) in estimates.items():
    for a,b in [(1993,2022),(1993,2017),(2003,2022),(2008,2022),(2017,2022)]:
        if y!=a or (b,w,k,g) not in estimates:continue
        v,e=estimates[b,w,k,g]
        r=1.96*np.hypot(err,e)
        changes.append([a,b,w,k,g,v-val,v-val-r,v-val+r])
pd.DataFrame(changes,columns='first last age measure group change_pp lo hi'.split()).to_csv(out/'differences.csv',index=False,float_format='%.6f')
def at(y,k,g='all'):return estimates[y,'25-34',k,g][0]
parts=[]
for k in outcomes:
    for a,b in [(1993,2022),(1993,2017),(2017,2022)]:
        wt=np.array([at(yr,k+'_urban_weight')/100 for yr in (a,b)])
        r=np.array([at(yr,k,'rural') for yr in (a,b)])
        u=np.array([at(yr,k,'urban') for yr in (a,b)])
        total=at(b,k)-at(a,k)
        within=wt.mean()*(u[1]-u[0])+(1-wt.mean())*(r[1]-r[0])
        comp=(wt[1]-wt[0])*(u.mean()-r.mean())
        assert abs(total-within-comp)<.001
        parts.append([a,b,k,total,within,comp,*wt])
pd.DataFrame(parts,columns='first last measure total_pp within_pp composition_pp first_urban_fraction last_urban_fraction'.split()).to_csv(out/'urban.csv',index=False,float_format='%.6f')
