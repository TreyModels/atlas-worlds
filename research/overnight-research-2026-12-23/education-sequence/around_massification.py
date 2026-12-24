"""Paired changes around observed enrolment milestones, with no imputed endpoints."""
import argparse
import csv
import json
import statistics
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("health", type=Path)
    args = parser.parse_args()
    root = Path(__file__).parent
    measures = {}
    for name in ("fertility","u5mr","wage_emp","flfp","electricity","urban","prm_cmp","lsc","ter","sec"):
        measures[name] = {(c,int(y)):v for c,y,v in json.loads((args.archive/f"{name}.json").read_text())
                          if isinstance(v,(float,int))}
    with args.health.open() as f:
        reader = csv.reader(f)
        next(reader)
        measures["dtp3"] = {(c,int(y)):float(v) for _,c,y,v,*_ in reader if v and c}
    with (root/"milestones.csv").open() as f:
        events = [r for r in csv.DictReader(f) if r["status"]=="observed"
                  and int(r["threshold"])==(15 if r["level"]=="tertiary" else 50)]
    records = []
    for event in events:
        country = event["code"]
        year = int(event["upper"])
        for horizon in (5,10):
            for name, series in measures.items():
                keys = [(country,year+t) for t in (-horizon,0,horizon)]
                if not all(k in series for k in keys):
                    continue
                a,b,c = [series[k] for k in keys]
                records.append(dict(code=country,sex=event["sex"],level=event["level"],year=year,
                                    horizon=horizon,measure=name,before=a,at=b,after=c,
                                    pre_change=b-a,post_change=c-b,change_difference=c-2*b+a))
    with (root/"event_windows.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    output = []
    for sex in ("Girls","Boys"):
        for level in ("primary","lower","upper","tertiary"):
            for h in (5,10):
                for name in measures:
                    rows = [r for r in records if (r["sex"],r["level"],r["horizon"],r["measure"])==(sex,level,h,name)]
                    if not rows:
                        continue
                    output.append(dict(sex=sex,level=level,horizon=h,measure=name,n=len(rows),
                                       pre_decline=sum(r["pre_change"]<0 for r in rows),
                                       post_decline=sum(r["post_change"]<0 for r in rows),
                                       both_decline=sum(r["pre_change"]<0 and r["post_change"]<0 for r in rows),
                                       faster_post_decline=sum(r["change_difference"]<0 for r in rows),
                                       **{k:round(statistics.median(r[k] for r in rows),4)
                                          for k in ("pre_change","post_change","change_difference")}))
    with (root/"event_summary.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(output[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)


if __name__ == "__main__":
    main()
