"""Rebuild this release in a disposable directory, leaving the archived results intact."""
from argparse import ArgumentParser
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd
from docx import Document

def check_frame(path,expected):
    actual=pd.read_csv(path)
    reference=pd.read_csv(expected)
    assert list(actual.columns)==list(reference.columns) and actual.shape==reference.shape, path.name
    for col in actual:
        if pd.api.types.is_numeric_dtype(actual[col]):
            np.testing.assert_allclose(actual[col],reference[col],rtol=1e-7,atol=1e-8,equal_nan=True,err_msg=path.name+' '+col)
        else:
            pd.testing.assert_series_equal(actual[col],reference[col])

if __name__=='__main__':
    p=ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('output',type=Path);p.add_argument('--pdf',action='store_true');args=p.parse_args()
    repo=args.repo.resolve(); ref=Path(__file__).resolve().parent
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):p.error('Choose a new or empty output directory.')
    for name in ['fees.py','intake.py','history.py','figures.py','sample_checks.py','revise.py','female-source-labels.csv.gz']:
        shutil.copy(ref/name,out/name)
    shutil.copytree(ref/'inputs',out/'inputs')
    env=os.environ.copy()
    env.update(OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MPLBACKEND='Agg',PYTHONDONTWRITEBYTECODE='1')
    with tempfile.TemporaryDirectory() as tmp:
        env['MPLCONFIGDIR']=tmp
        for name in ['fees','intake','history','sample_checks','figures']:
            cmd=[sys.executable,str(out/(name+'.py'))]+([str(repo)] if name!='figures' else [])
            subprocess.run(cmd,check=True,env=env,cwd=out)
    for name in ['fee-estimates.csv','fee-country-donors.csv','fee-event-times.csv','intake-estimates.csv','intake-windows.csv.gz','historical-starts.csv','historical-sensitivity.csv','sample-membership.csv','sample-checks.csv']:
        check_frame(out/name,ref/name)
    doc='Massification and Its Mechanisms.docx'
    subprocess.run([sys.executable,str(out/'revise.py'),str(repo),str(out/doc)],check=True,env=env)
    a,b=Document(out/doc),Document(ref/doc)
    assert [p.text for p in a.paragraphs]==[p.text for p in b.paragraphs]
    def tables(d):return [[[c.text for c in row.cells] for row in tab.rows] for tab in d.tables]
    assert tables(a)==tables(b) and len(a.inline_shapes)==len(b.inline_shapes)==7
    if args.pdf:
        with tempfile.TemporaryDirectory() as profile:
            subprocess.run(['soffice','-env:UserInstallation='+Path(profile).as_uri(),'--headless','--convert-to','pdf','--outdir',str(out),str(out/doc)],check=True)
    print('Verified 9 statistical outputs, all manuscript paragraphs and table cells, and 7 figures.')
