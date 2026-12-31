"""Extract one or more classified ILO series by their exact file ID."""
from pathlib import Path
import argparse
import pandas as pd

root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('id',nargs='+')
parser.add_argument('--country')
parser.add_argument('--start',type=int,default=1)
parser.add_argument('--end',type=int,default=9999)
parser.add_argument('--source-root',type=Path,default=Path.home()/'overnight-research-local/massmech-ilo')
a=parser.parse_args()
index=pd.read_csv(root/'ilo_coverage.csv').set_index('id')
codes=set((root/'codes.txt').read_text().split())
if a.country:
    codes &= {a.country.upper()}
if not codes:
    raise ValueError('Country outside the MASSMECH panel.')
for key in a.id:
    if key not in index.index:
        raise ValueError('Use an id in ilo_coverage.csv.')
    file=a.source_root/index.loc[key,'file']
    out=root/(key+'_selection.csv.gz')
    with out.open('xb') as handle:
        import gzip
        with gzip.open(handle,'wt') as gz:
            header=True
            for frame in pd.read_csv(file,chunksize=200000,low_memory=False):
                chosen=frame[frame.ref_area.isin(codes)&frame.time.between(a.start,a.end)]
                chosen.to_csv(gz,index=False,header=header)
                header=False
    print(out)
