"""Audit UIS metadata without constructing additional outcomes."""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import sys
import hashlib
D=Path(__file__).resolve().parent
op=Path(sys.argv[1])
assert hashlib.sha256(op.read_bytes()).hexdigest()=='7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'
codes=['X.PPPCONST.FSGOV','X.PPPCONST.1.FSGOV','X.PPPCONST.2T3.FSGOV','X.PPPCONST.5T8.FSGOV']
with ZipFile(op) as z:
    m=pd.concat([x[x.INDICATOR_ID.isin(codes)] for x in pd.read_csv(z.open('OPRI_METADATA.csv'),chunksize=200000)])
m=m[m.YEAR.between(1980,2024)]
m.groupby(['INDICATOR_ID','TYPE','METADATA'],dropna=False).size().rename('n').reset_index().to_csv(D/'metadata_counts.csv',index=False)
