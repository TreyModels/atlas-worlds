"""Compare long and recent training histories on common national test cases."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import false_discovery_control, t
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'neural'))
from regular import smaller,predict
from model import standardize,targets

def inputs(mode):
    p=pd.read_csv(root/'panel.csv.gz').set_index(['code','year']).sort_index()
    if mode=='annual':
        p=p.loc[(p.index.get_level_values('year')>=1960)&(p.index.get_level_values('year')<=2025)]
        # Use release-consistent outcomes. Keep original series as candidate inputs.
        v=p.copy()
        for name in ['wdi_NY.GDP.PCAP.KD','wdi_SP.POP.TOTL','wdi_NY.GDP.MKTP.KD',
                     'hist_maddison_gdp_pc','wdi_NY.GDP.PCAP.PP.KD','cohort_Births']:
            v[name]=100*np.log(v[name].where(v[name]>0))
        out=[c for c in v if c.startswith('school_') and not c.endswith('per_teacher')]
        out+=['wdi_'+x for x in 'NY.GDP.PCAP.KD NY.GDP.MKTP.KD SP.POP.TOTL SP.DYN.TFRT.IN SP.DYN.CBRT.IN SP.URB.TOTL.IN.ZS SL.UEM.1524.ZS SL.UEM.TOTL.ZS SL.AGR.EMPL.ZS SL.EMP.WORK.ZS SL.EMP.TOTL.SP.ZS EG.ELC.ACCS.ZS GC.TAX.TOTL.GD.ZS SE.XPD.TOTL.GD.ZS SE.XPD.TOTL.GB.ZS SE.PRM.CMPT.ZS SE.SEC.CMPT.LO.ZS SE.SEC.PROG.ZS SE.ADT.LITR.ZS SH.IMM.IDPT SP.DYN.LE00.IN SP.DYN.IMRT.IN NV.AGR.TOTL.ZS NV.IND.MANF.ZS NV.SRV.TOTL.ZS'.split()]
        out+=['cohort_Births','hist_maddison_gdp_pc','hist_schooling_years']
        out+=[c for c in v if c.startswith(('completion_','state_'))]
        out+=[c for c in v if c.startswith('modern_') and c[7:] in targets and c[7:] not in
             [s+'_'+k for s in ['primary','lower','upper','tertiary'] for k in ['pupils','age','gross','teachers','completion','survey']]]
        out+=[c for c in v if c.startswith('finance_')]
        out+=[c for c in v if c.startswith('ilo_') and ('_EDU_AGGREGATE_' in c or '_YTHADULT_Y15-24_' in c or '_ECO_ISIC4_' in c)]
        h=3
        first=1960
        cutoff=2016
        test_start=2017
        test_end=2022
        recent=1998
    else:
        p=p.loc[p.index.get_level_values('year').isin(range(1820,2011,5))]
        v=p.loc[:,p.columns.str.startswith(('lee_','state_','hist_','wdi_','health_','school_','completion_'))].copy()
        for name in ['wdi_NY.GDP.PCAP.KD','wdi_SP.POP.TOTL','wdi_NY.GDP.MKTP.KD','hist_maddison_gdp_pc']:
            v[name]=100*np.log(v[name].where(v[name]>0))
        out=['lee_enrolment_pri','lee_enrolment_sec','lee_enrolment_ter','hist_maddison_gdp_pc',
             'hist_life_expectancy','hist_fertility','hist_schooling_years','state_v2x_pubcorr',
             'state_v2stfisccap_osp','state_v2strenadm_osp','state_v2stcritrecadm_osp','state_v2clrspct_osp']
        h=5
        first=1820
        cutoff=1980
        test_start=1985
        test_end=2005
        recent=1950
    # Restrict each change to dates exactly h years apart, even when a calendar has gaps.
    def shift(frame,step):
        index=frame.index
        shifted=frame.copy(deep=False)
        shifted.index=pd.MultiIndex.from_arrays([index.get_level_values('code'),index.get_level_values('year')+step],names=index.names)
        return shifted.reindex(index)
    y=shift(v[out],-h)-v[out]
    lag=v-shift(v,h)
    features=pd.concat([v,lag.add_prefix('change_')],axis=1)
    features['year']=p.index.get_level_values('year')
    return features,y,lag[out],h,first,cutoff,test_start,test_end,recent

def run(mode):
    x,y,lag,h,first,cutoff,test_start,test_end,recent=inputs(mode)
    year=x.index.get_level_values('year').to_numpy()
    codes=x.index.get_level_values('code')
    groups=np.random.default_rng(2026).permutation(sorted(codes.unique()))
    folds=codes.map({c:i%5 for i,c in enumerate(groups)}).to_numpy()
    rows=[]
    for fold in range(5):
        test=(folds==fold)&(year>=test_start)&(year<=test_end)
        outer=(folds!=fold)&(year+h<=cutoff)&y.notna().any(axis=1).to_numpy()
        fits={}
        for label,start in [('long',first),('recent',recent)]:
            allowed=outer&(year>=start)
            train=allowed&(folds!=(fold+1)%5)
            val=allowed&~train
            assert not set(codes[train|val])&set(codes[test])
            assert year[train|val].max()+h<year[test].min()
            a,info=standardize(x,train)
            target=y.to_numpy(float)
            keep=np.isfinite(target[train]).sum(axis=0)>=40
            z=target[:,keep]
            center=np.nanmean(z[train],axis=0)
            sd=np.nanstd(z[train],axis=0)
            sd=np.where(sd>1e-6,sd,1)
            norm=np.clip((z-center)/sd,-5,5)
            weights,epochs=smaller(a[train],norm[train],(a[val],norm[val]),81+fold)
            estimate=predict(a[test],weights)*sd+center
            fits[label]=pd.DataFrame(estimate,index=x.index[test],columns=y.columns[keep])
            print(mode,fold,label,train.sum(),a.shape[1],keep.sum(),epochs,flush=True)
            np.savez_compressed(root/f'{mode}_{label}_{fold}.npz',**info,targets=y.columns[keep].to_numpy(dtype=str),loc=center,scale=sd,**{f'w{i}':w for i,w in enumerate(weights)})
        for name in fits['long'].columns.intersection(fits['recent'].columns):
            q=pd.DataFrame({'actual':y.loc[test,name],'long':fits['long'][name],'recent':fits['recent'][name],
                            'flat':0,'drift':lag.loc[test,name].fillna(0)})
            q['outcome']=name
            q['fold']=fold
            rows.append(q.dropna())
    predictions=pd.concat(rows).reset_index()
    predictions.to_csv(root/f'{mode}_predictions.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.9g')
    results=[]
    for name,q in predictions.groupby('outcome'):
        if q.code.nunique()<5:continue
        errors=q[['long','recent','flat','drift']].sub(q.actual,axis=0).abs().groupby(q.code).mean()
        r=dict(outcome=name,countries=len(errors),observations=len(q),**errors.mean().to_dict())
        for base in ['recent','flat','drift']:
            diff=errors['long']-errors[base]
            se=diff.std()/np.sqrt(len(diff))
            r['p_'+base]=2*t.sf(abs(diff.mean()/se),len(diff)-1) if se>0 else 1
        results.append(r)
    s=pd.DataFrame(results)
    for base in ['recent','flat','drift']:
        s['q_'+base]=false_discovery_control(s['p_'+base])
    s.to_csv(root/f'{mode}_scores.csv',index=False,float_format='%.9g')
    print(mode,len(s),sum(s.long<s.recent),sum((s.long<s.recent)&(s.q_recent<.05)),flush=True)
    print(s[s.outcome.str.contains('pupils$|lee_enrolment|SL.EMP.WORK.ZS|SL.UEM.1524.ZS|SP.DYN.TFRT.IN')].round(3).to_string(index=False))
if __name__=='__main__':run(sys.argv[1])
