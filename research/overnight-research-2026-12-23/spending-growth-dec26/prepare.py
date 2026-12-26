"""Build the aggregate analysis panel from the two linked public releases."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import sys

import numpy as np
import pandas as pd
import requests

out = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
cache = raw / "spending-growth-dec26"
cache.mkdir(exist_ok=True)
op = raw / "astra-inputs/OPRI-202602.zip"
levels = {"X.PPPCONST.FSGOV":"all","X.PPPCONST.1.FSGOV":"primary",
          "X.PPPCONST.2T3.FSGOV":"secondary","X.PPPCONST.5T8.FSGOV":"tertiary",
          "GER.2":"lower_ger"}
with ZipFile(op) as z:
    reader = pd.read_csv(z.open("OPRI_DATA_NATIONAL.csv"),chunksize=300000,
                         usecols=["COUNTRY_ID","YEAR","INDICATOR_ID","VALUE"],dtype={"INDICATOR_ID":str})
    u = pd.concat(chunk[chunk.INDICATOR_ID.isin(levels)] for chunk in reader)
panel = u.pivot(index=["COUNTRY_ID","YEAR"],columns="INDICATOR_ID",values="VALUE").rename(columns=levels)
panel.index.names=["code","year"]
inputs = [op]
for key, label in [("SP.POP.TOTL","population"),("NY.GDP.PCAP.PP.KD","income"),("SE.XPD.TOTL.GD.ZS","budget_gdp")]:
    path = cache / (key + ".json")
    if not path.exists():
        r = requests.get("https://api.worldbank.org/v2/country/all/indicator/"+key,
                         params=dict(format="json",per_page=30000,source=2,date="1980:2024"),timeout=80)
        r.raise_for_status()
        meta, data = r.json()
        assert meta["pages"]==1 and meta["total"]==len(data)
        path.write_bytes(r.content)
    inputs.append(path)
    rows = pd.DataFrame(json.loads(path.read_bytes())[1]).rename(columns={"countryiso3code":"code","date":"year"})
    rows = rows[rows.code.isin(panel.index.get_level_values(0))]
    rows.year = rows.year.astype(int)
    s = rows.set_index(["code","year"]).value.rename(label)
    panel = panel.join(s,how="outer")
for level in ["all","primary","secondary","tertiary"]:
    panel[level] = panel[level]*1e6/panel.population.where(panel.population>0)
panel.loc[panel.index.get_level_values(1).isin(range(1980,2025))].sort_index().to_csv(out/"panel.csv.gz",compression={"method":"gzip","mtime":0},float_format="%.10g")
(out/"input_hashes.json").write_text(json.dumps({str(f.relative_to(raw)):hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs},indent=2)+"\n")
