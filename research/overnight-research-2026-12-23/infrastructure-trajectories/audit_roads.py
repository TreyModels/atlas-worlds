"""Audit exact five-year overlap of road records and the infrastructure panel."""
import argparse
import json
from pathlib import Path

from scan import MEASURES, load


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("vaccination", type=Path)
    parser.add_argument("road_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    countries, data = load(args.archive, args.vaccination)
    output = {}
    for path in sorted(args.road_dir.glob("IS.ROD.*.json")):
        response = json.loads(path.read_text())
        road = {(row["country"]["id"], int(row["date"])) for row in response[1]
                if row["country"]["id"] in countries and row["value"] is not None}
        common = {(code, year) for code, year in road if year % 5 == 0
                  and all((code, year) in data[key] for key in MEASURES)}
        windows = {(code, year) for code, year in common if (code, year + 5) in common}
        output[path.stem] = {
            "country_years": len(road), "countries": len({code for code, _ in road}),
            "common_five_year_grid_rows": len(common), "common_five_year_windows": len(windows),
            "common_window_countries": sorted({code for code, _ in windows}),
        }
    args.output.write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
