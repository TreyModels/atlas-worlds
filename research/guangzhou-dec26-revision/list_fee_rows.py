from pathlib import Path
import pymupdf, pandas as pd, sys

doc = pymupdf.open(sys.argv[1])
rows = []
for page in range(82, 96):
    for tab in doc[page - 1].find_tables().tables:
        for record in tab.extract():
            r = ["" if v is None else "".join(v.split()) for v in record]
            if len(r) not in [11, 13] or not r[0].isdigit() or r[2] != "民办":
                continue
            plan = r[9] if len(r) == 13 else r[8]
            rows.append(
                dict(page=page, row=r[0], name=r[1], type=r[3], seats=plan, note=r[-1])
            )
pd.DataFrame(rows).to_csv(Path(__file__).parent / "official_fee_rows.csv", index=False)
for r in rows:
    print(r["page"], r["row"], r["name"], r["seats"], r["note"][:190])
