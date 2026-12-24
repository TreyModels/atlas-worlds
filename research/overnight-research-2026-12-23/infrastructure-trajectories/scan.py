"""Find five-year national episodes where a low-coverage service stalls."""
import argparse
import csv
import json
from pathlib import Path
from statistics import median

SERVICES = ("electricity", "dtp3", "sec")
MEASURES = (*SERVICES, "u5mr", "fertility")


def load(archive, vaccination):
    metadata = json.loads((archive / "meta.json").read_text())
    countries = {code for code, info in metadata.items() if info["region"] != "Aggregates"}
    data = {}
    for series in ("electricity", "sec", "u5mr", "fertility"):
        data[series] = {(code, int(year)): value for code, year, value in
                        json.loads((archive / f"{series}.json").read_text())
                        if code in countries and isinstance(value, (int, float))}
    with vaccination.open(newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        data["dtp3"] = {(code, int(year)): float(value) for _, code, year, value, *_ in reader
                        if code in countries and value}
    return countries, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("vaccination", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    countries, data = load(args.archive, args.vaccination)
    windows = []
    for code in sorted(countries):
        for year in range(1990, 2020, 5):
            if all((code, y) in data[key] for y in (year, year + 5) for key in MEASURES):
                start = {key: data[key][code, year] for key in MEASURES}
                change = {key: data[key][code, year + 5] - start[key] for key in MEASURES}
                windows.append((code, year, start, change))
    scenarios = []
    for stall, jump in ((2, 10), (0, 10), (2, 15)):
        cases = []
        for code, year, start, change in windows:
            for service in SERVICES:
                others = [change[key] for key in SERVICES if key != service]
                if 0 <= start[service] < 80 and change[service] <= stall and max(others) >= jump:
                    cases.append({"country": code, "start": year, "end": year + 5, "stalled": service,
                                  "start_level": start[service], "both_others_jump": min(others) >= jump,
                                  **{f"change_{key}": round(change[key], 6) for key in MEASURES}})
        summary = {"stall_max_pp": stall, "jump_min_pp": jump, "services": {}}
        for service in SERVICES:
            group = [case for case in cases if case["stalled"] == service]
            summary["services"][service] = {
                "windows": len(group), "countries": len({case["country"] for case in group}),
                "both_others_jump": sum(case["both_others_jump"] for case in group),
                "decline_at_least_5pp": sum(case[f"change_{service}"] <= -5 for case in group),
                **{f"median_change_{key}": median([case[f"change_{key}"] for case in group]) if group else None
                   for key in ("u5mr", "fertility")},
            }
        scenarios.append(summary)
        if (stall, jump) == (2, 10) and cases:
            with (args.output / "episodes.csv").open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(cases[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(cases)
    result = {"common_windows": len(windows), "common_countries": len({row[0] for row in windows}),
              "scenarios": scenarios}
    (args.output / "summary.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
