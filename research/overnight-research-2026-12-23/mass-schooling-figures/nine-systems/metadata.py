"""Keep source annotations for school counts and primary completion used in the paired analysis."""
import sys
from pathlib import Path
from zipfile import ZipFile
import pandas as pd

out=Path(__file__).resolve().parent
raw=Path(sys.argv[1])
keep=set(pd.read_csv(out/'source_cells.csv').code)
parts=[]
for path,pre,ids in [(raw/'astra-inputs/OPRI-202602.zip','OPRI',['20070','20170','SAP.3']),
                     (raw/'comparative-transitions-dec26/sdg202611.zip','SDG',['CR.1','CR.MOD.1','YEARS.FC.FREE.1T3'])]:
    with ZipFile(path) as z,z.open(pre+'_METADATA.csv') as f:
        for chunk in pd.read_csv(f,chunksize=200000,keep_default_na=False,dtype={'INDICATOR_ID':str}):
            part=chunk[chunk.INDICATOR_ID.isin(ids)&chunk.COUNTRY_ID.isin(keep)&chunk.YEAR.between(1994,2020)]
            parts.append(part)
d=pd.concat(parts).sort_values(['COUNTRY_ID','INDICATOR_ID','YEAR','TYPE'])
d.to_csv(out/'source_notes.csv.gz',index=False,compression={'method':'gzip','mtime':0})
