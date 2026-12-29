"""Optional audit of published DHS dimensions. Does not fetch variable values."""
import subprocess
from urllib.parse import urlencode
from collections import defaultdict, Counter
import csv
import json
import sys

codes=['ED_EDAT_B_'+suffix for suffix in ['CPR','CSC','HGH','NUM']]
totals=Counter()
labels=defaultdict(set)
surveys=defaultdict(set)
for breakdown in ('background','ALL'):
    i=1
    while True:
        opts=dict(f='json',indicatorIds=','.join(codes),breakdown=breakdown,
                  returnFields='IndicatorId,SurveyId,CharacteristicCategory,CharacteristicLabel',perpage=5000,page=i)
        url='https://api.dhsprogram.com/rest/dhs/data?'+urlencode(opts,safe=',')
        data=json.loads(subprocess.check_output(['curl','--max-time','35','--retry','2','-fsSL',url]))
        for row in data['Data']:
            assert not set(row)-set(opts['returnFields'].split(','))
            k=breakdown,row['IndicatorId'],row['CharacteristicCategory']
            totals[k]+=1
            labels[k].add(row['CharacteristicLabel'])
            surveys[k].add(row['SurveyId'])
        if i>=data['TotalPages']:break
        i+=1
    print(breakdown,i,'pages',file=sys.stderr)
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['breakdown','indicator','category','surveys','cells','category_labels_except_regions'])
for key, count in sorted(totals.items()):
    out.writerow([*key,len(surveys[key]),count,' | '.join(sorted(labels[key])) if len(labels[key])<100 else 'many labels'])
