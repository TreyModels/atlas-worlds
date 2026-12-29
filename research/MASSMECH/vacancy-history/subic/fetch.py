"""Read Philippine-dated vacancy feed. Keep raw data private and outside the repository."""
from pathlib import Path
import datetime as dt, time, csv, sys, urllib.parse, urllib.request, hashlib, json

def iso(y,m):
    return (dt.datetime(y,m,1)-dt.timedelta(hours=8)).isoformat()+'Z'

def extract(root, years, manifest):
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    with manifest.open('w') as fp:
        wr=csv.writer(fp,lineterminator='\n')
        wr.writerow(['file','feed','n','sha256'])
        for y in years:
            for m in range(1,13):
                n=1
                while True:
                    file=root/(f'{y}-{m:02d}'+(f'-{n}' if n>1 else '')+'.json')
                    params={'alt':'json','published-min':iso(y,m),'published-max':iso(y+int(m==12),m%12+1),'max-results':100}
                    if n>1: params['start-index']=n
                    url='https://mysubicjobs.blogspot.com/feeds/posts/default?'+urllib.parse.urlencode(params)
                    if not file.is_file():
                        for attempt in range(4):
                            try:
                                with urllib.request.urlopen(url,timeout=40) as response:
                                    body=response.read()
                                json.loads(body)['feed']
                                file.write_bytes(body)
                                time.sleep(0.5)
                                break
                            except Exception:
                                if attempt==3: raise
                                time.sleep(3*(attempt+1))
                    body=file.read_bytes()
                    feed=json.loads(body)['feed']
                    count=len(feed.get('entry',[]))
                    total=int(feed['openSearch$totalResults']['$t'])
                    print(file.name, count,total,flush=True)
                    wr.writerow([file.name,url,count,hashlib.sha256(body).hexdigest()])
                    fp.flush()
                    if n+count>total: break
                    if not count: raise ValueError('archive pagination failed')
                    n+=count

if __name__=='__main__':
    base=Path(__file__).resolve().parent
    pick=sys.argv[1]
    if pick=='primary': years=[2015,2025]; manifest='sources.csv'
    elif pick=='extension': years=[2022,2023,2024]; manifest='extension_sources.csv'
    else: raise ValueError('select primary or extension')
    extract(Path(sys.argv[2]).expanduser(),years,base/manifest)
