"""Index explicit data-handling operations in every Python/R analysis in the study tree."""
from pathlib import Path
import re
import pandas as pd
out=Path(__file__).resolve().parent
root=out.parent.parent
rules={
    'local missing-value operation':r'\.interpolate\(|\.ffill\(|\.bfill\(|\bapprox\(|\bna\.approx\(',
    'imputation or draw reference':r'imput|rubin|posterior|backcast',
    'source flag or historical provenance':r'QUALIFIER|MAGNITUDE|named_both|named_endpoints|source.flag',
    'source model or survey comparison':r'CR\.MOD\.|modelled.completion|survey.completion',
    'complete rows or explicit gap rule':r'dropna\(|complete\.cases\(|max_gap|maxgap|drop_na\(',
    'source reader':r'read_csv\(|read\.csv\(|read_stata\(|read_sas\(|ZipFile\(|readRDS\(|np\.load\(',
}
patterns={k:re.compile(v,re.I) for k,v in rules.items()}
operations=[];scripts=[]
for f in sorted(root.rglob('*')):
    if out in f.parents or f.suffix.lower() not in ['.py','.r']:continue
    rel=f.relative_to(root);flags=set()
    for i,line in enumerate(f.read_text(errors='replace').splitlines(),1):
        for name,rx in patterns.items():
            if rx.search(line):
                flags.add(name);operations.append(dict(script=rel,line=i,operation=name,source=line.strip()[:480]))
    scripts.append(dict(script=rel,**{k:k in flags for k in rules}))
pd.DataFrame(scripts).to_csv(out/'script_sources.csv',index=False)
pd.DataFrame(operations).to_csv(out/'source_lines.csv.gz',index=False,compression={'method':'gzip','mtime':0})
