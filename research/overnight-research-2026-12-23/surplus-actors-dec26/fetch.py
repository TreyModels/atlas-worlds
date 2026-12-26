"""Cache public country aggregates and published tables used in this audit."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,json,hashlib
import requests
raw=Path(sys.argv[1]); raw.mkdir(parents=True,exist_ok=True)
urls={"ilo.bin":"https://rplumber.ilo.org/data/indicator/?id=EAR_EMTA_SEX_EDU_NB_A&type=code&format=.csv.gz",
      "pag.pdf":"https://static.cambridge.org/content/id/urn:cambridge.org:id:article:S0003055420000647/resource/name/S0003055420000647sup001.pdf",
      "phl.pdf":"https://pidswebs.pids.gov.ph/CDN/PUBLICATIONS/pidsrp1904.pdf"}
for k in ["IC.FRM.WRKF.WK10","IC.FRM.TRNG.ZS"]:
    urls[k+".json"]="https://api.worldbank.org/v2/country/all/indicator/"+k+"?format=json&per_page=30000&source="+("13" if k.endswith("WK10") else "2")
params={"dimensions":json.dumps({"freq":["A"],"unit":["CLV15_MNAC"],"coicop":["CP10","CP102","CP104"]}),
        "observations":1,"limit":1000}
urls["eurostat.json"]=requests.Request("GET","https://api.db.nomics.world/v22/series/Eurostat/nama_10_co3_p3",params=params).prepare().url
def get(item):
    name,url=item
    f=raw/name
    if not f.exists():
        r=requests.get(url,timeout=80);r.raise_for_status()
        if name=="eurostat.json":
            s=r.json()["series"]
            assert s["num_found"]==len(s["docs"])
        elif name.endswith(".json"):
            meta,rows=r.json()
            assert len(rows)==meta["total"] and meta["pages"]==1
        f.write_bytes(r.content)
    return name,{"url":url,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()}
with ThreadPoolExecutor(max_workers=3) as ex:
    manifest=dict(ex.map(get,urls.items()))
Path(__file__).with_name("inputs.json").write_text(json.dumps(manifest,indent=2)+"\n")
