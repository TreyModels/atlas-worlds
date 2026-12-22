from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
for group in ['regional','polities']:
    files=sorted(root.glob(group+'-*.csv'))
    assert len(files)==8
    with (root/(group+'.csv')).open('wb') as dest:
        for j,p in enumerate(files):
            with p.open('rb') as src:
                header=src.readline()
                if j==0: dest.write(header)
                shutil.copyfileobj(src,dest)
