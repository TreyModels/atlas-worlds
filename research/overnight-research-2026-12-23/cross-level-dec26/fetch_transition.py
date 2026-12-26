"""WDI archive of UIS progression from the last primary grade into secondary."""
from pathlib import Path
import sys
import requests

url = "https://api.worldbank.org/v2/country/all/indicator/SE.SEC.PROG.ZS"
resp = requests.get(url, params={"format":"json","per_page":25000,"source":2}, timeout=90)
resp.raise_for_status()
meta, rows = resp.json()
assert meta["pages"] == 1 and len(rows)==meta["total"]
(Path(sys.argv[1])/"wdi_progression.json").write_bytes(resp.content)
