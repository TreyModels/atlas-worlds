"""Summarize saved event-order scenarios without refitting models."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def summarize(source, output):
    scenarios = json.loads(source.read_text())["results"]
    threshold_sets = {tuple(scenario["thresholds"]) for scenario in scenarios}
    if len(threshold_sets) != len(scenarios):
        raise ValueError("Duplicate threshold scenarios")
    primary = next(s for s in scenarios if s["thresholds"] == [50, 50, 4, 50])
    primary_cases = {case["country"]: case["classification"]
                     for case in primary["countries_with_observed_inversion"]}
    inversions = defaultdict(dict)
    for scenario in scenarios:
        threshold = tuple(scenario["thresholds"])
        for case in scenario["countries_with_observed_inversion"]:
            for event in case["inversions"]:
                key = (case["country"], event["proposed_earlier"], event["proposed_later"])
                gap = event["earlier_interval"][0] - event["later_interval"][1]
                if gap < 0 or threshold in inversions[key]:
                    raise ValueError(f"Invalid or duplicate inversion: {key}, {threshold}")
                inversions[key][threshold] = gap

    with output.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["iso3", "proposed_earlier", "proposed_later", "inversion_scenarios",
                         "total_scenarios", "smallest_gap_years", "largest_gap_years", "primary_case"])
        for key, gaps in sorted(inversions.items()):
            writer.writerow([*key, len(gaps), len(scenarios), min(gaps.values()),
                             max(gaps.values()), primary_cases.get(key[0], "")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    summarize(args.source, args.output)
