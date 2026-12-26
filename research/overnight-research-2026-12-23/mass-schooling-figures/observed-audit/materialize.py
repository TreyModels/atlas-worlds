"""Construct an isolated input tree, leaving all published and imputed sources intact."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json,sys,shutil
import pandas as pd

out=Path(__file__).resolve().parent
root=out.parent.parent
raw=Path(sys.argv[1]).resolve()
audit=Path(sys.argv[2]).resolve()
assert not audit.is_relative_to(raw) and not audit.is_relative_to(root)
work=audit/'study'
shadow=audit/'raw'
work.mkdir(parents=True,exist_ok=True)
for src in root.iterdir():
    if src.is_dir():
        shutil.copytree(src,work/src.name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('observed-audit','__pycache__'))
shadow.mkdir(exist_ok=True)
special={'astra-inputs':'OPRI-202602.zip','comparative-transitions-dec26':'sdg202611.zip'}
for src in raw.iterdir():
    dest=shadow/src.name
    if src.name not in special:
        if not dest.exists():dest.symlink_to(src)
        continue
    dest.mkdir(exist_ok=True)
    for file in src.iterdir():
        target=dest/file.name
        if file.name!=special[src.name]:
            if not target.exists():target.symlink_to(file)
            continue
        prefix='OPRI' if src.name=='astra-inputs' else 'SDG'
        with ZipFile(file) as original,ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=1) as z:
            for name in original.namelist():
                if name!=prefix+'_DATA_NATIONAL.csv':
                    z.writestr(name,original.read(name));continue
                with z.open(name,'w') as destination,original.open(name) as inp:
                    header=True
                    for g in pd.read_csv(inp,chunksize=200000,dtype=str,keep_default_na=False):
                        g=g[(g.QUALIFIER=='') & (g.MAGNITUDE=='')].copy()
                        if prefix=='SDG':
                            g=g[~g.INDICATOR_ID.str.startswith('CR.MOD.')]
                            obs=g[g.INDICATOR_ID.str.match(r'^CR\.[123](?:\.|$)')].copy()
                            obs.INDICATOR_ID=obs.INDICATOR_ID.str.replace('CR.','CR.MOD.',n=1,regex=False)
                            g=pd.concat([g,obs],ignore_index=True)
                        g.to_csv(destination,index=False,header=header)
                        header=False
print(work,shadow)
