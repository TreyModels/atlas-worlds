from pathlib import Path
import hashlib
import json
import pandas as pd
import match
import fetch
import urllib.parse

def read(roots):
    ads, sources, posts = [], [], []
    for root in roots:
        for file in sorted(Path(root).glob('20??-??*.json')):
            raw = file.read_bytes()
            feed = json.loads(raw)['feed']
            year, month = map(int,file.name[:7].split('-'))
            params = {'alt':'json','published-min':fetch.iso(year,month),
                      'published-max':fetch.iso(year+int(month==12),month%12+1),'max-results':100}
            if len(file.stem)>7:
                params['start-index'] = int(file.stem[8:])
            sources.append(dict(file=file.name, url='https://mysubicjobs.blogspot.com/feeds/posts/default?'+urllib.parse.urlencode(params),
                posts=len(feed.get('entry',[])), reported=int(feed['openSearch$totalResults']['$t']), sha256=hashlib.sha256(raw).hexdigest()))
            for date,url,lines in match.read(file):
                entries = list(match.extract(lines))
                posts.append(dict(date=date,url=url,rows=len(entries),empty=sum(not d for c,t,d in entries)))
                for c,t,d in entries:
                    ads.append(dict(date=date,url=url,firm=match.firm(c),title=match.norm(t),text=d))
    posts = pd.DataFrame(posts)
    assert posts.url.is_unique
    assert len(set(s['file'][:7] for s in sources))==132
    assert set(posts.date.str[:4])==set(str(y) for y in range(2015,2026))
    sources = pd.DataFrame(sources)
    for month, group in sources.groupby(sources.file.str[:7]):
        assert group.posts.sum()==group.reported.max(), month
    data = pd.DataFrame(ads)
    data['year'] = data.date.str[:4].astype(int)
    return data, posts, sources

if __name__=='__main__':
    import sys
    data, posts, sources = read(sys.argv[1:])
    data.to_pickle('../private.pkl')
    posts.to_csv('posts.csv',index=False)
    sources.to_csv('sources.csv',index=False)
    print(data.groupby('year').size())
    print(data.title.value_counts().head(70).to_string())
