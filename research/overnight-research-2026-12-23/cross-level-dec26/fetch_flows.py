"""Archive Eurostat UOE national administrative flows via the DBnomics mirror."""
import json
import sys
from pathlib import Path
import requests

dest = Path(sys.argv[1])
for name, level in [("educ_uoe_grad01", ["ED3", "ED344_354"]), ("educ_uoe_ent01", ["ED6"])]:
    dims = {"freq": ["A"], "unit": ["NR"], "sex": ["T"], "age": ["TOTAL"], "isced11": level}
    url = f"https://api.db.nomics.world/v22/series/Eurostat/{name}"
    r = requests.get(url, params={"dimensions": json.dumps(dims), "observations": 1, "limit": 1000}, timeout=90)
    r.raise_for_status()
    assert r.json()["series"]["num_found"] == len(r.json()["series"]["docs"])
    (dest / (name + ".json")).write_bytes(r.content)
