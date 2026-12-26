"""Retabulate publicly reported employer-side observations, keeping denominators distinct."""
import re,sys
from pathlib import Path
import pymupdf
import pandas as pd
out=Path(__file__).resolve().parent
with pymupdf.open(Path(sys.argv[1])/"phl.pdf") as pdf:
    survey,portal,commercial=[" ".join(pdf[i].get_text().split()) for i in (22,24,25)]
    assert "503" in survey and all(s in survey for s in ("41 percent were","35 percent were not","24 percent were willing"))
    assert "106 companies posted 235 jobs" in portal
    assert all(re.search(pattern,portal) for pattern in [r"185 78.7",r"37 15.7",r"12 5.1",r"1 0.4"])
    assert "only 20 entries" in commercial and "agent (18)" in commercial
records=[]
for group,n in [("experience_required",185),("qualifications_unspecified",37),("HS_no_experience",12),("explicit_SHS",1)]:
    records.append(dict(source="PhilJobNet",date="2018-06-05/2018-07-06",denominator="postings screened for high-school graduates",base=235,measure=group,numerator=n,percent=100*n/235))
for group,pct in [("willing",24),("undecided",41),("unwilling",35)]:
    records.append(dict(source="JobStreet survey",date="2018-02",denominator="surveyed company representatives",base=503,measure=group,numerator=None,percent=pct))
records.append(dict(source="JobStreet postings",date="2018-10-13",denominator="explicitly SHS-open postings requiring no experience",base=20,measure="customer_service_or_call_center",numerator=18,percent=90))
pd.DataFrame(records).to_csv(out/"employer_ph.csv",index=False,float_format="%.5g")
