"""Milestone order in sex-specific UNESCO enrolment series. No gap filling."""
import argparse
import csv
import json
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median


def crossing(series, threshold):
    years = sorted(series)
    for i, year in enumerate(years[:-1]):
        if series[year] < threshold or series[years[i+1]] < threshold:
            continue
        if years[i+1] - year > 3:
            continue
        if i == 0 or all(series[y] >= threshold for y in years[:i]):
            return "left", None, year
        previous = max(y for y in years[:i] if series[y] < threshold)
        if year - previous > 5:
            return "gap", previous, year
        return "observed", previous, year
    return "unresolved", None, None


def compare(first, second):
    if first[0] != "observed" or second[0] != "observed":
        return "unresolved"
    if first[2] <= second[1]:
        return "first"
    if second[2] <= first[1]:
        return "second"
    return "overlap"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("education", type=Path)
    args = parser.parse_args()
    root = Path(__file__).parent
    countries = {c for c, v in json.loads(args.metadata.read_text()).items() if v["region"] != "Aggregates"}
    files = {"primary": root / "primary_net.csv"}
    for level in ("lower", "upper", "tertiary"):
        folder = level + "_secondary_net_enrolment" if level != "tertiary" else "tertiary_gross_enrolment"
        files[level] = next((args.education / folder).glob("*.csv"))
    data = defaultdict(dict)
    sources = {}
    for level, path in files.items():
        meta = path.with_suffix(".json" if level == "primary" else ".metadata.json")
        sources[level] = json.loads(meta.read_text())["chart"]
        with path.open() as handle:
            for row in csv.DictReader(handle):
                if row["Code"] not in countries:
                    continue
                for sex in ("Girls", "Boys"):
                    if row[sex]:
                        data[row["Code"], sex, level][int(row["Year"])] = float(row[sex])
    results = []
    for sex in ("Girls", "Boys"):
        for code in sorted(countries):
            for level in files:
                series = data[code, sex, level]
                if not series:
                    continue
                for threshold in ([15, 50] if level == "tertiary" else [50, 80, 90, 95]):
                    status, lo, hi = crossing(series, threshold)
                    results.append(dict(code=code, sex=sex, level=level, threshold=threshold,
                                        first_year=min(series), last_year=max(series), n=len(series),
                                        status=status, lower=lo, upper=hi))
    with (root / "milestones.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    lookup = {(r["code"],r["sex"],r["level"],r["threshold"]):
              (r["status"],r["lower"],r["upper"]) for r in results}
    summary = {}
    comparisons = [("primary",90,"lower",50),("lower",90,"upper",50),
                   ("upper",90,"tertiary",15),("primary",50,"lower",50),
                   ("lower",50,"upper",50),("upper",50,"tertiary",15),
                   ("primary",80,"lower",50),("lower",80,"upper",50),
                   ("primary",95,"lower",50),("lower",95,"upper",50)]
    for sex in ("Girls", "Boys"):
        summary[sex] = {}
        for level in files:
            a,b = (15,50) if level == "tertiary" else (50,90)
            cases = [r for r in results if r["sex"] == sex and r["level"] == level]
            durations = []
            for code in countries:
                x = lookup.get((code,sex,level,a))
                y = lookup.get((code,sex,level,b))
                if x and y and x[0] == y[0] == "observed" and y[2] >= x[2]:
                    durations.append(y[2]-x[2])
            summary[sex][level] = {"countries":len(cases)//(2 if level=="tertiary" else 4),
              "start":min(r["first_year"] for r in cases), "end":max(r["last_year"] for r in cases),
              "thresholds":{t:Counter(r["status"] for r in cases if r["threshold"]==t) for t in (a,b)},
              "paired_duration_n":len(durations),"median_years":median(durations) if durations else None}
        for l,a,r,b in comparisons:
            counts = Counter()
            for code in countries:
                x = lookup.get((code,sex,l,a))
                y = lookup.get((code,sex,r,b))
                if x and y:
                    counts[compare(x,y)] += 1
            summary[sex][f"{l}{a}_vs_{r}{b}"] = counts
    # A separate, same-year snapshot includes countries already above a milestone.
    snapshots = {}
    for sex in ("Girls", "Boys"):
        snapshots[sex] = {}
        for left, right, threshold in [("primary","lower",50),("lower","upper",50),("upper","tertiary",15)]:
            counts = Counter()
            for code in countries:
                a, b = data[code,sex,left], data[code,sex,right]
                if 2019 in a and 2019 in b:
                    counts["matched"] += 1
                    if b[2019] >= threshold:
                        counts["next_mass"] += 1
                        if a[2019] < 90:
                            counts["next_mass_previous_below90"] += 1
            snapshots[sex][left+"_"+right] = counts
    summary["snapshot_2019"] = snapshots
    for level, path in files.items():
        sources[level]["csv_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    (root/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    (root/"sources.json").write_text(json.dumps(sources,indent=2)+"\n")


if __name__ == "__main__":
    main()
