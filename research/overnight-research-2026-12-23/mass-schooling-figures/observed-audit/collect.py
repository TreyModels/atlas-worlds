"""Package numerical school-data replays and index the wider study without duplicating raw data."""
import sys
import json
import csv
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import numpy as np
import pandas as pd

out=Path(__file__).resolve().parent
root=out.parent.parent
base=Path(sys.argv[1]).resolve()
study=base/'study'
def frame(p):
    try:return pd.read_csv(p,low_memory=False)
    except pd.errors.EmptyDataError:return pd.DataFrame()

def validation_summary(d):
    d=d.assign(gap=pd.cut(d.span,[0,5,10,np.inf],labels=['<=5','6-10','>10']),
               ae=(d.pred-d.truth).abs(),benchmark=(d.linear-d.truth).abs(),covered=d.truth.between(d.lo90,d.hi90))
    return d.groupby(['model','stage','gap'],observed=True).agg(countries=('code','nunique'),masked_observations=('truth','size'),
            max_anchor_span=('span','max'),mae_points=('ae','mean'),linear_mae_points=('benchmark','mean'),coverage_90=('covered','mean')).reset_index()
v=frame(out/'mi_validation.csv.gz')
d=frame(out/'intake_validation.csv').assign(stage='primary gross intake',model='flow')
combined=pd.concat([v,d,v[v.model.eq('chart')].assign(stage='pooled stages')])
validation_summary(combined).to_csv(out/'validation_summary.csv',index=False,float_format='%.7g')

assets=[]; tidy=[]
# The scratch copy preserves nanosecond modification times until a replay rewrites a file.
# Package existing public system-level tables only. Include header-only results when support vanishes.
with ZipFile(out/'paired_results.zip','w',ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(study.rglob('*.csv')):
        rel=p.relative_to(study);orig=root/rel
        if not orig.is_file() or p.stat().st_mtime_ns==orig.stat().st_mtime_ns:continue
        if p.stat().st_size>20_000_000:continue
        parent=rel.parts[0]
        if parent not in ['mass-schooling-figures','cross-level-dec26','pair-origins-dec26','surplus-actors-dec26',
                          'upper-secondary-mechanisms-dec26','global-history-dec26','wealth-definition-audit-dec26','secondary-followup-dec26','seven-systems-dec26','spending-growth-dec26','comparative-transitions-dec26','global-goals-dec26']:continue
        for label,file in [('published',orig),('school_screen',p)]:z.write(file,label+'/'+rel.as_posix())
        a,b=frame(orig),frame(p)
        assets.append(dict(path=rel,published_rows=len(a),screen_rows=len(b),status='replayed; zero rows means no estimate'))
        # Use the original specification identifiers, including numeric horizons and flags.
        # Only align tables when these keys identify a unique row on both sides.
        for count in ['systems','countries','pairs','n','windows']:
            if count not in a:continue
            stop=a.columns.get_loc(count)
            keys=list(a.columns[:stop])
            if str(rel)=='cross-level-dec26/estimates.csv':
                keys=['link','lower','higher','h','gap','variant','sample','direction']
            if str(rel)=='spending-growth-dec26/summary.csv':
                keys=['stage','variant','country_disjoint','measure']
            if not keys or not set(keys)<=set(b.columns) or a.duplicated(keys).any() or b.duplicated(keys).any():continue
            if any(x in keys for x in ['code','country','country_code','COUNTRY_ID','estimate','slope','p','lo','low','r','left','right','mean_pre','initial']):continue
            est=next((k for k in ['pct_slope','percent_estimate','slope','estimate','r','elasticity','median','mean_change','median_gain'] if k in a),None)
            if not est:continue
            subkeys=[k for k in ['systems','countries','pairs','n','windows',est] if k in a and k not in keys]
            pair=a[keys+subkeys].merge(b.reindex(columns=keys+subkeys),on=keys,how='outer',suffixes=('_published','_screen'),indicator=True)
            for row in pair.to_dict('records'):
                rec=dict(path=rel,specification=json.dumps({k:row[k] for k in keys},default=str),effect=est,
                         published=row.get(est+'_published'),screen=row.get(est+'_screen'),row_status=row['_merge'])
                for nm in ['systems','countries','pairs','n','windows']:
                    for source in ['published','screen']:
                        rec[source+'_'+nm]=row.get(nm+'_'+source)
                tidy.append(rec)
            break
    a=frame(root/'mass-schooling-figures/dynamics_results.csv')
    b=frame(study/'mass-schooling-figures/dynamics_school_actors.csv')
    rel='mass-schooling-figures/dynamics_school_actors.csv'
    z.writestr('published/'+rel,a[a.series.isin(b.series)].to_csv(index=False))
    z.writestr('school_screen/'+rel,b.to_csv(index=False))
    assets.append(dict(path=rel,published_rows=len(a[a.series.isin(b.series)]),screen_rows=len(b),status='schools and actors; see economic.csv for macro'))
pd.DataFrame(assets).to_csv(out/'paired_index.csv',index=False)
pd.DataFrame(tidy).to_csv(out/'test_comparisons.csv.gz',index=False,compression={'method':'gzip','mtime':0})

# Trace sources and tests outside the paired archive as well. An index entry is not a rerun.
changed={str(x['path']) for x in assets}
ledger=[]
for f in sorted(root.rglob('*')):
    if out in f.parents or not f.is_file() or '.git' in f.parts:continue
    if f.suffix not in ['.csv','.json','.py','.R','.md'] and not f.name.endswith('.csv.gz'):continue
    rel=str(f.relative_to(root))
    tag='paired source replay' if rel in changed else 'indexed original; see family notes for source and coverage'
    ledger.append(dict(path=rel,status=tag))
pd.DataFrame(ledger).to_csv(out/'study_index.csv',index=False)
