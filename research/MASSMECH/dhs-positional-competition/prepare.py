"""Optional refresh from the *public* WIDE file and verified earlier release."""
from pathlib import Path
import hashlib,sys
import pandas as pd,numpy as np
HERE=Path(__file__).resolve().parent
WIDE='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
CELLS='df6a56115f2353f224ac163d85d8045d361deff62318a5cb882009b6cfb487d8'
CODES={'primary':'comp_prim_1524','lower':'comp_lowsec_1524','secondary':'comp_upsec_2029','higher':'comp_higher_2yrs_2529'}

def prepare(wide,prior):
    assert hashlib.sha256(wide.read_bytes()).hexdigest()==WIDE
    assert hashlib.sha256(prior.read_bytes()).hexdigest()==CELLS
    a=pd.read_csv(prior)
    a=a[a.metric.isin(CODES)].copy()
    fields=['iso_code','year','survey','category','wealth']+[c+s for c in CODES.values() for s in ['_m','_no']]
    w=pd.read_csv(wide,usecols=fields,encoding='latin1',low_memory=False)
    w=w[(w.survey=='DHS')&(w.category=='Wealth')].copy()
    w['q']=w.wealth.str[-1].astype(int)
    assert not w.duplicated(['iso_code','year','q']).any()
    w=w.set_index(['iso_code','year','q']).sort_index()
    assert set(w.index.droplevel(2))==set(zip(a.iso3,a.year))
    ns=[]
    for r in a.itertuples():
        g=w.loc[r.iso3,r.year].reindex([1,2,4,5])
        m=g[CODES[r.metric]+'_m']*100
        n=g[CODES[r.metric]+'_no']
        assert np.allclose(m,[r.q1,r.q2,r.q4,r.q5],atol=1e-7,equal_nan=True)
        if np.isfinite(r.minimum_count):assert np.isclose(n.min(),r.minimum_count) and n.notna().all()
        ns.append(n.to_numpy())
    a[['n1','n2','n4','n5']]=np.array(ns)
    # Omit the quintile rates and counts failing the reporting screen.
    fail=a.minimum_count.fillna(0)<50
    a.loc[fail,['top','bottom','gap','q1','q2','q4','q5','n1','n2','n4','n5']]=np.nan
    a.to_csv(HERE/'inputs.csv',index=False,float_format='%.8f')
    (HERE/'sources.sha256').write_text(WIDE+'  wide_apr2026.csv\n'+CELLS+'  dhs-wealth-transitions/wide/cells.csv\n')
    print('Verified against WIDE:',a.iso3.nunique(),'countries,',len(a)//len(CODES),'survey waves.')

if __name__=='__main__':
    prepare(Path(sys.argv[1]).expanduser(),Path(sys.argv[2]).expanduser() if len(sys.argv)>2 else HERE.parent/'dhs-wealth-transitions/wide/cells.csv')
