"""Did more youth outside work, school and training precede expanded schooling?"""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from youth_response import regress

root = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--raw-zip',type=Path)
args = p.parse_args()
panel = pd.read_csv(root/'youth_panel.csv.gz')
if args.raw_zip:
    with ZipFile(args.raw_zip) as archive:
        name = next(n for n in archive.namelist() if n.startswith('API_'))
        raw = pd.read_csv(archive.open(name),skiprows=4).set_index('Country Code')
    raw = raw.loc[raw.index.isin(panel.code.unique())].filter(regex=r'^\d{4}$')
    raw.rename_axis('code').rename_axis('year',axis=1).stack().rename('neet').to_csv(root/'youth_neet_input.csv')
    (root/'youth_neet_source.txt').write_text(
        'ILOSTAT Labour Force Statistics via World Development Indicators, SL.UEM.NEET.ZS.\n'
        'https://api.worldbank.org/v2/en/indicator/SL.UEM.NEET.ZS?downloadformat=csv\n'
        + 'Raw ZIP SHA-256 '+hashlib.sha256(args.raw_zip.read_bytes()).hexdigest()+'\n')
rates = pd.read_csv(root/'youth_neet_input.csv')
panel = panel.merge(rates,on=['code','year'],how='left')
results = []
for level,g in panel[panel.level.isin(['upper','tertiary'])].groupby('level'):
    for gap in [0,1]:
        slices = []
        for label, offset in [('initial',-5), ('anchor',0), ('start',gap), ('end',gap+5)]:
            f = g.copy()
            f.year -= offset
            slices.append(f.set_index(['code','year']).add_suffix('_'+label))
        a = pd.concat(slices,axis=1,join='inner').reset_index()
        a['x'] = (a.neet_anchor-a.neet_initial)/10
        a['pop'] = np.log(a.youth_initial)
        a['growth'] = np.log(a.youth_anchor/a.youth_initial)
        metrics = ['roll','staff','public','completion','exit_age'] if level=='upper' else ['roll','staff','participation']
        for metric in metrics:
            def measure(k):
                s = a[metric+'_'+k]
                return 100*np.log(s.where(s>0)) if metric in ['roll','public','staff'] else s
            a['y'] = measure('end')-measure('start')
            a['y0'] = measure('initial')
            for anchors,sample in [('annual',a),('fifth_year',a[a.year.mod(5).eq(0)])]:
                r = regress(sample,['y0','pop','growth','neet_initial'])
                results.append(dict(level=level,metric=metric,gap=gap,anchors=anchors,**r))
pd.DataFrame(results).to_csv(root/'youth_neet_results.csv',index=False,float_format='%.9g')
