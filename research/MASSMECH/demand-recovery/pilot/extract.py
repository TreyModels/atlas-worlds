"""Rebuild the small fixed design from three published national tables only."""
from pathlib import Path
import sys, hashlib
import pandas as pd
import numpy as np

HERE=Path(__file__).resolve().parent
FILES=['motor-test/aggregate.csv.gz','persistence-hysteresis/premiums.csv',
       'persistence-hysteresis/government/spending.csv']
STAGES={'primary':'1','secondary':'3','tertiary':'5T8'}

def main(root):
    d,p,g=[pd.read_csv(root/path,low_memory=False) for path in FILES]
    (HERE/'SOURCES.sha256').write_text(''.join(
        hashlib.sha256((root/path).read_bytes()).hexdigest()+'  '+path+'\n' for path in FILES))
    d=d[d.year.between(1998,2024)]
    base=d[(d.stage=='1') & (d.income>0)].groupby('code').filter(lambda x: x.year.nunique()==27)
    codes=sorted(base.code.unique())
    assert len(codes)==187 and base.groupby('code').region.nunique().eq(1).all()
    keep=base.sort_values(['year','code'])[['code','region','year','income']].reset_index(drop=True)
    keep['dlog_ppp_pc']=np.log(keep.income).groupby(keep.code).diff()
    coverage=[]
    for name,stage in STAGES.items():
        a=d[d.stage.eq(stage)][['code','year','roll','age','private','public']]
        b=p[p.definition.eq('monthly_'+name)][['code','year','source','notes','premium']]
        c=g[g.stage.eq(name)][['code','year','population','real_total']]
        x=keep[['code','year']]
        for df in (a,b,c):
            x=x.merge(df,how='left',on=['code','year'],validate='one_to_one',sort=False)
        assert x[['code','year']].equals(keep[['code','year']])
        valid={'E':x['roll'].gt(0)&x.age.gt(0),
               'P':x.private.notna()&x.public.notna(),
               'G':x.real_total.gt(0)&x.population.gt(0),
               'W':x.premium.notna()&x.source.notna()}
        def both(mask):
            return mask & mask.groupby(x.code).shift(1,fill_value=False)
        changes={key:both(mask) for key,mask in valid.items()}
        source_ok=x.source.eq(x.source.groupby(x.code).shift(1))
        notes=x.notes.fillna('') # treat two blank metadata strings as unchanged only
        notes_ok=notes.eq(notes.groupby(x.code).shift(1))
        comparable=changes['W'] & source_ok & notes_ok
        for period,lo in [('initial',1999),('later',2012)]:
            t=x.year.between(lo,lo+12)
            def count(mask):
                return int((mask & t).sum())
            row=dict(stage=name,period=period,possible=int(t.sum()),
                     **{key:count(v) for key,v in changes.items() if key!='W'},
                     W_endpoints=count(changes['W']),W_switch_source=count(changes['W']&~source_ok),
                     W_change_notes=count(changes['W']&source_ok&~notes_ok),
                     W=count(comparable),all_five=count(changes['E']&changes['P']&changes['G']&comparable))
            coverage.append(row)
        changes['W']=comparable
        for key,v in changes.items():
            keep[f'{name}_{key}']=v.astype('int8')
    out=keep[keep.year>1998].drop(columns='income')
    assert len(out)==187*26 and not out.isna().any().any()
    out.to_csv(HERE/'design.csv',float_format='%.12g',index=False)
    pd.DataFrame(coverage).to_csv(HERE/'coverage.csv',index=False)
    print(pd.DataFrame(coverage).to_string(index=False))
if __name__=='__main__':
    main(Path(sys.argv[1]))
