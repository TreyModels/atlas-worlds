"""Align source-coded first state interventions with bounded historical crossings."""
from pathlib import Path
import re,sys
import pandas as pd
import pymupdf
out=Path(__file__).resolve().parent
raw=Path(sys.argv[1])
fields=["funding","administration","universal_provision","compulsory","free_poor","certification","teacher_training","curriculum"]
codes=dict(x.split(':') for x in """Austria:AUT Belgium:BEL Denmark:DNK Finland:FIN France:FRA Greece:GRC Ireland:IRL Italy:ITA Netherlands:NLD Norway:NOR Portugal:PRT Spain:ESP Sweden:SWE Switzerland:CHE Argentina:ARG Bolivia:BOL Brazil:BRA Chile:CHL Colombia:COL Cuba:CUB Ecuador:ECU Guatemala:GTM Jamaica:JAM Mexico:MEX Paraguay:PRY Peru:PER Uruguay:URY Venezuela:VEN""".split())
codes.update({"Costa Rica":"CRI","El Salvador":"SLV","Trinidad & Tobago":"TTO"})
rows=[]
with pymupdf.open(raw/"pag.pdf") as pdf:
    for page in range(34,40):
        table=pdf[page].find_tables().tables[0].extract()
        for r in table[1:]:
            country=(r[0] or "").replace("\n"," ").strip()
            if not country or country in ["Europe","Latin America"]:
                continue
            assert country in codes or country in ["England","Prussia"],country
            row=dict(country=country,code=codes.get(country),page=page+1)
            for key,cell in zip(fields,r[1:]):
                m=re.match(r"^\s*(\d{4})\b",cell or "")
                row[key]=int(m[1]) if m else None
            rows.append(row)
pol=pd.DataFrame(rows)
assert len(pol)==pol.country.nunique()==33
pol.to_csv(out/"state_dates.csv",index=False)
h=pd.read_csv(out.parent/"global-history-dec26/historical_cells.csv").query('stage=="pri"')
events=[]
for r in pol.itertuples():
    d=h[h.code.eq(r.code)].sort_values("year").reset_index(drop=True)
    for cut in [20,50,80]:
        # First pair of consecutive five-year observations remaining above the threshold.
        hit=d.index[(d.enrolment>=cut)&(d.enrolment.shift(-1)>=cut)&(d.year.shift(-1)==d.year+5)]
        i=hit[0] if len(hit) else None
        bounded=i is not None and i>0 and d.year[i-1]==d.year[i]-5 and d.enrolment[i-1]<cut
        for f in fields:
            date=getattr(r,f)
            row=dict(country=r.country,code=r.code,threshold=cut,policy=f,date=date,classification="missing_date_or_crossing")
            if bounded and pd.notna(date):
                a,b=d.year[i-1],d.year[i]
                row.update(last_below=a,first_above=b,named=bool(d.named.iloc[i-1:i+2].all()),
                           classification="before" if date<=a else "after" if date>b else "in_bracket")
            events.append(row)
e=pd.DataFrame(events)
e.to_csv(out/"state_crossings.csv",index=False)
summ=[]
for sample,z in [("bounded",e[e.last_below.notna()]),("named_endpoints",e[e.named.eq(True)])]:
    counts=z.groupby(["threshold","policy","classification"]).size().unstack(fill_value=0).reset_index()
    counts["sample"]=sample
    summ.append(counts)
pd.concat(summ).to_csv(out/"state_summary.csv",index=False)
