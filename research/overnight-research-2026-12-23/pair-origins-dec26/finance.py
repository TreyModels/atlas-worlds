"""Trace stage-coded World Bank approvals and WDI budget measures. Pass a local cache directory."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import sys
from time import sleep
import requests
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
cache = Path(sys.argv[1])
cache.mkdir(parents=True, exist_ok=True)
iso = dict(
    x.split(":")
    for x in "OMN:OM ZWE:ZW BWA:BW NAM:NA DOM:DO BGD:BD PER:PE BLZ:BZ PRY:PY NRU:NR BTN:BT MWI:MW DZA:DZ PAN:PA NIC:NI ERI:ER NPL:NP GHA:GH SYR:SY YEM:YE IDN:ID HND:HN LSO:LS ETH:ET SLB:SB TZA:TZ LAO:LA BDI:BI SEN:SN LBR:LR STP:ST BEN:BJ CIV:CI NGA:NG".split()
)
rev = {v: k for k, v in iso.items()}
base = pd.read_csv(out / "outcome_audit.csv")
assert set(base.code) == set(iso)
provenance = []


def fetch(name, url, params):
    dest = cache / (name + ".json")
    if not dest.exists():
        for attempt in range(3):
            try:
                r = requests.get(url, params=params, timeout=45)
                r.raise_for_status()
                j = r.json()
                assert isinstance(j, (list, dict))
                dest.write_bytes(r.content)
                break
            except (requests.RequestException, ValueError):
                if attempt == 2:
                    raise
                sleep(1 + attempt)
    provenance.append(
        {
            "file": dest.name,
            "url": requests.Request("GET", url, params=params).prepare().url,
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
        }
    )
    return json.loads(dest.read_bytes())


def projects(stage):
    api = "https://search.worldbank.org/api/v2/projects"
    start = 0
    ids = {}
    records = []
    while True:
        j = fetch(
            stage + str(start),
            api,
            dict(
                format="json",
                sector_exact=stage + " Education",
                os=start,
                rows=100,
                fl="id,project_name,countrycode,boardapprovaldate,sector_namecode,status",
                srt="id",
                order="asc",
            ),
        )
        pg = {k: v for k, v in j.get("projects", {}).items() if k.startswith("P")}
        assert not ids.keys() & pg.keys() and pg
        ids.update(pg)
        for pid, x in pg.items():
            assert stage + " Education" in [
                s["name"] for s in x.get("sector_namecode", [])
            ]
            countries = x.get("countrycode", [])
            if not isinstance(countries, list):
                countries = [countries]
            # Avoid assigning multi-country operations to single national episodes.
            if (
                len(countries) != 1
                or countries[0] not in rev
                or not x.get("boardapprovaldate")
            ):
                continue
            year = int(x["boardapprovaldate"][:4])
            if 1985 <= year <= 2020:
                records.append(
                    dict(
                        stage=stage.lower(),
                        code=rev[countries[0]],
                        approval=x["boardapprovaldate"][:10],
                        project=pid,
                        name=x["project_name"],
                        status=x.get("status"),
                        url="https://projects.worldbank.org/en/projects-operations/project-detail/"
                        + pid,
                    )
                )
        if len(ids) == int(j["total"]):
            break
        start += len(pg)
        assert start < int(j["total"])
    return records


def wdi(ind):
    api = "https://api.worldbank.org/v2/country/all/indicator/" + ind
    j = fetch(ind, api, dict(source=2, format="json", date="1985:2020", per_page=20000))
    assert int(j[0]["pages"]) == 1
    return [
        dict(
            code=x["countryiso3code"],
            year=int(x["date"]),
            variable=ind,
            value=x["value"],
        )
        for x in j[1]
        if x["value"] is not None and x["countryiso3code"] in iso
    ]


indicators = ["SE.XPD.TOTL.GD.ZS", "SE.XPD.SECO.ZS", "NY.GDP.MKTP.KD"]
with ThreadPoolExecutor(max_workers=4) as executor:
    project_tasks = [
        executor.submit(projects, k) for k in ["Primary", "Secondary", "Tertiary"]
    ]
    wdi_tasks = [executor.submit(wdi, k) for k in indicators]
    projects_df = pd.DataFrame([a for task in project_tasks for a in task.result()])
    obs = pd.DataFrame([a for task in wdi_tasks for a in task.result()])
p = obs.pivot(index=["code", "year"], columns="variable", values="value")
p["all_levels_real"] = p["SE.XPD.TOTL.GD.ZS"] / 100 * p["NY.GDP.MKTP.KD"]
p["secondary_real"] = p.all_levels_real * p["SE.XPD.SECO.ZS"] / 100
prows = []
frows = []
for s in base.itertuples():
    for phase, l, r in [("before", -5, 0), ("during", 0, 5)]:
        for stage in ["primary", "secondary", "tertiary"]:
            sel = projects_df[
                (projects_df.code == s.code)
                & (projects_df.stage == stage)
                & (
                    projects_df.approval.str[:4]
                    .astype(int)
                    .between(s.start + l, s.start + r - 1)
                )
            ]
            prows.append(
                dict(
                    pair=s.pair,
                    role=s.role,
                    code=s.code,
                    stage=stage,
                    phase=phase,
                    first_year=s.start + l,
                    last_year=s.start + r - 1,
                    count=len(sel),
                    project_ids="|".join(sorted(sel.project)),
                )
            )
        for m in ["all_levels_real", "secondary_real"]:
            v = p[m].get((s.code, s.start + l), np.nan)
            w = p[m].get((s.code, s.start + r), np.nan)
            frows.append(
                dict(
                    pair=s.pair,
                    role=s.role,
                    code=s.code,
                    metric=m,
                    phase=phase,
                    start=s.start + l,
                    end=s.start + r,
                    start_constant_2015_usd=v,
                    end_constant_2015_usd=w,
                    growth_pct=(w / v - 1) * 100 if v > 0 else np.nan,
                )
            )
for df, name in [
    (
        projects_df.sort_values(["code", "stage", "approval", "project"]),
        "bank_projects",
    ),
    (pd.DataFrame(prows), "bank_project_windows"),
    (pd.DataFrame(frows), "wdi_spending"),
    (obs.sort_values(["code", "year", "variable"]), "wdi_input_observations"),
]:
    df.to_csv(out / (name + ".csv"), index=False, float_format="%.8f")
(out / "finance_sources.json").write_text(
    json.dumps(sorted(provenance, key=lambda x: x["file"]), indent=2) + "\n"
)
