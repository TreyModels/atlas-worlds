import sys, os, time, hashlib, json, urllib.request, urllib.error
RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','raw')
UA="research-crawler (academic network analysis)"
LOG=os.path.join(RAW,'_requests.log')
_last=[0.0]
def get(url, force=False):
    h=hashlib.sha1(url.encode()).hexdigest()[:16]
    p=os.path.join(RAW,h+'.body'); m=os.path.join(RAW,h+'.meta')
    if os.path.exists(p) and not force:
        return open(p,'rb').read()
    for att in range(4):
        w=1.2-(time.time()-_last[0])
        if w>0: time.sleep(w)
        _last[0]=time.time()
        try:
            req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept-Encoding':'identity'})
            with urllib.request.urlopen(req,timeout=40) as r:
                b=r.read(); st=r.status
            open(p,'wb').write(b); open(m,'w').write(json.dumps({'url':url,'status':st,'t':time.strftime('%F %T')}))
            open(LOG,'a').write(f"{time.strftime('%F %T')}\t{st}\t{len(b)}\t{url}\n")
            return b
        except urllib.error.HTTPError as e:
            open(LOG,'a').write(f"{time.strftime('%F %T')}\t{e.code}\t0\t{url}\n")
            if e.code in (404,403,410): 
                open(m,'w').write(json.dumps({'url':url,'status':e.code})); open(p,'wb').write(b''); return b''
            time.sleep(2**att*2)
        except Exception as e:
            open(LOG,'a').write(f"{time.strftime('%F %T')}\tERR {e}\t0\t{url}\n"); time.sleep(2**att*2)
    return None
if __name__=='__main__':
    b=get(sys.argv[1]); sys.stdout.buffer.write(b or b'')
