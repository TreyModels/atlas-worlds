"""Rebuild the 99 stage-by-country aggregates from existing WIDE release files."""
from pathlib import Path
import hashlib
import sys
import pandas as pd
import numpy as np

HERE=Path(__file__).resolve().parent
WIDE_SHA='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
PRIOR_SHA='f5d39cedf0d8cbbf12cff47a3a55ed12877049a0ba924cc991ff780c1f1c124d'
CELL_SHA='df6a56115f2353f224ac163d85d8045d361deff62318a5cb882009b6cfb487d8'
STAGES={'primary':'comp_prim_1524','secondary':'comp_upsec_2029','higher':'comp_higher_2yrs_2529'}
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def run(wide,prior):
    frame=prior/'nesting_by_country.csv'
    cells=prior/'wide/cells.csv'
    assert digest(wide)==WIDE_SHA and digest(frame)==PRIOR_SHA and digest(cells)==CELL_SHA
    colnames=['iso_code','year','survey','category','wealth']+[k+v for k in STAGES.values() for v in ['_m','_no']]
    a=pd.read_csv(wide,encoding='latin1',usecols=colnames,low_memory=False)
    a=a[a.survey.eq('DHS') & a.category.isin(['Total','Wealth'])].copy()
    a.loc[a.category.eq('Total'),'wealth']='Q0'
    a['q']=a.wealth.str[-1].astype(int)
    raw=a.set_index(['iso_code','year','q']).sort_index()
    hist=pd.read_csv(frame).query("check=='all_three'").sort_values('iso3')
    orig=pd.read_csv(cells).set_index(['iso3','year','metric'])
    assert hist.iso3.nunique()==len(hist)==33 and 'PHL' not in set(hist.iso3)
    rows=[]
    for r in hist.itertuples():
        for stage,indicator in STAGES.items():
            row=dict(iso3=r.iso3,country=r.country,stage=stage,start=r.start,end=r.end)
            for i,y in enumerate([r.start,r.end]):
                z=raw.loc[r.iso3,y]
                assert z.index.is_unique
                m=(z[indicator+'_m']*100).reindex(range(6))
                n=z[indicator+'_no'].reindex(range(6))
                prev=orig.loc[r.iso3,y,stage]
                for q in [1,2,4,5]:
                    assert n[q]>=50 and abs(m[q]-prev['q'+str(q)])<1e-6
                    row[f'q{q}_{i}']=m[q]
                row['bottom'+str(i)]=(m[1]+m[2])/2
                row['top'+str(i)]=(m[4]+m[5])/2
                for q,k in [(3,'q3_'),(0,'total')]:
                    row[k+str(i)]=m[q] if n[q]>=50 else np.nan
                    row[k+'n'+str(i)]=n[q]
            row['observed']=round(row['top1']-row['bottom1']-row['top0']+row['bottom0'],6)
            field='middle_change' if stage=='secondary' else stage+'_change'
            assert abs(row['observed']-getattr(r,field))<1e-6
            rows.append(row)
    out=pd.DataFrame(rows)
    out.to_csv(HERE/'inputs.csv',index=False,float_format='%.9f')
    (HERE/'sources.sha256').write_text(''.join(digest(p)+'  '+label+'\n' for p,label in [
        (wide,'wide_apr2026.csv'),(frame,'dhs-wealth-transitions/nesting_by_country.csv'),
        (cells,'dhs-wealth-transitions/wide/cells.csv')]))
    print('Verified rows',len(out),'missing margins',out[['total0','total1','q3_0','q3_1']].isna().sum().to_dict())

if __name__=='__main__':
    run(Path(sys.argv[1]).expanduser(),Path(sys.argv[2]).expanduser() if len(sys.argv)>2 else HERE.parent/'dhs-wealth-transitions')
