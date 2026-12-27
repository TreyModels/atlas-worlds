"""Inventory the numerical evidence linked by the 28-lead audit and replay chronology tests."""
import csv
import io
import json
import re
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
project = here.parent
study = project.parent / "overnight-research-2026-12-23"
audit = (project / "leads-audit.md").read_text()
records = []
for number, (name, body) in enumerate(re.findall(r"^- \*\*(.*?)\*\*(.*)$", audit, re.M), 1):
    links = re.findall(r"\]\((.*?)\)", body)
    if number in (2, 3, 4, 9, 24, 27):
        if number in (2, 3):
            links.append(str(study / "education-onset/history/episodes.csv"))
        if number == 4:
            links.extend(map(str, sorted((study / "education-onset/nonlinear").glob("*paired.csv"))))
        if number == 9:
            links.append(str(study / "mass-schooling-figures/upper-tertiary-direction/estimates.csv"))
        if number == 24:
            links.append(links[0].replace("README.md", "results/A2_longrun.json"))
        if number == 27:
            links = [str(study / "survey-attendance/comparison.csv")]
    for link in links:
        if not link.endswith((".csv", ".json")):
            continue
        if link.startswith("https://"):
            sha, path = link.split("/blob/")[1].split("/", 1)
            raw = subprocess.check_output(["git", "show", f"{sha}:{path}"], cwd=project, text=True)
            source = link
        else:
            path = (project / link).resolve()
            raw = path.read_text()
            source = str(path.relative_to(project.parents[1]))
        if link.endswith(".json"):
            data = json.loads(raw)
            unit = "top-level JSON entries"
        else:
            data = list(csv.DictReader(io.StringIO(raw)))
            unit = "saved rows"
        records.append((number, name, source, unit, len(data)))
assert {r[0] for r in records} == set(range(1, 29))
with (here / "lead_sources.csv").open("w") as out:
    writer = csv.writer(out)
    writer.writerow(["lead", "claim", "source", "unit", "count"])
    writer.writerows(records)

import pandas as pd
episodes = pd.read_csv(study / "education-onset/history/episodes.csv")
rows = []
for (start, window), frame in episodes.groupby(["start", "window"]):
    for stages in (["pri", "fertility"], ["pri", "sec", "ter"]):
        dates = frame.loc[frame[[s + "_status" for s in stages]].eq("dated").all(axis=1),
                          [s + "_year" for s in stages]]
        gaps = dates.diff(axis=1).iloc[:, 1:]
        rows.append((start, window, "-".join(stages), len(dates), gaps.gt(0).all(axis=1).sum(),
                     gaps.ge(0).all(axis=1).sum()))
pd.DataFrame(rows, columns=["start", "window", "sequence", "dated_systems", "strict_order",
                            "order_allowing_ties"]).to_csv(here / "sequence_replay.csv", index=False)
