"""Index source tables and compile an exact row list of explicitly labelled correlation estimates."""
import csv
import gzip
import json
from pathlib import Path
import re
import subprocess
from collections import defaultdict
from urllib.parse import quote

here = Path(__file__).resolve().parent
root = here.parents[1]
files = subprocess.check_output(['git','ls-files'],cwd=root,text=True).splitlines()
files += [str(f.relative_to(root)) for f in here.glob('*.csv') if f.name in ('eci_only.csv','matrix.csv','survey_pairs.csv')]
catalog=[]
correlations=[]
families=defaultdict(list)
for name in sorted(set(files)):
    path=root/name
    if not path.exists() or path.name in ('table_index.csv','correlation_rows.csv.gz','INVENTORY.md'):continue
    if name.endswith(('.csv','.csv.gz')):
        opener=gzip.open if name.endswith('.gz') else open
        with opener(path,'rt',encoding='utf-8-sig',errors='replace') as stream:
            reader=csv.DictReader(stream)
            fields=reader.fieldnames or []
            measures=[k for k in fields if re.fullmatch(r'(r|rho|corr|correlation|pearson|spearman|partial_r|partial_corr|pooled_r|.+_r|r_(?:forward|reverse)|.+_corr)',k,re.I)]
            n=0
            for n,row in enumerate(reader,1):
                for m in measures:
                    try: v=float(row[m])
                    except (TypeError,ValueError): continue
                    if -1<=v<=1:correlations.append((name,n,m,v,json.dumps(row,ensure_ascii=False)))
            catalog.append((name,n,' | '.join(fields)))
    if not name.endswith('.md') or path==here/'README.md':continue
    if not re.search(r'(report|readme|findings|closeout|ledger|order|gates|companion|balance|audit|results|markets-notes|floor-metrics)',path.name,re.I):continue
    txt=path.read_text(errors='replace')
    title=next((line.lstrip('# ').strip() for line in txt.splitlines() if line.startswith('# ')),path.stem)
    family=name.split('/')[0]
    families[family].append((name,title))
with open(here/'table_index.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['source_table','data_rows','columns']);w.writerows(catalog)
with gzip.open(here/'correlation_rows.csv.gz','wt') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['source_table','data_row_1_based','measure','estimate','original_row_with_labels_and_uncertainty']);w.writerows(correlations)
with open(here/'INVENTORY.md','w') as f:
    f.write('# Massification findings and correlation inventory\n\n')
    f.write(f'The [table index](table_index.csv) covers {len(catalog)} CSV archives under the overnight research directory, including inputs and diagnostics. The [coefficient list](correlation_rows.csv.gz) contains {len(correlations):,} cells explicitly labelled as correlations in the listed columns. Read each with its original row, direction, denominator and uncertainty. Duplicates across analyses are intentional. Slopes, timing counts, pair differences and results stored in JSON or ZIP retain their original units in the linked studies. The 95,712,009 model fits were not all archived as individual coefficients.\n\n')
    f.write('The [observed and imputed comparison ledger](../observed-audit/test_comparisons.csv.gz) has one row per archived specification and effect in that audit. The [historical fit ledger](../../HISTORICAL_TEST_LEDGER.md) records the earlier searches.\n')
    for family,entries in sorted(families.items()):
        f.write(f'\n## {family}\n\n')
        for name,title in entries:f.write(f'- [{title}](../../{quote(name)})\n')
