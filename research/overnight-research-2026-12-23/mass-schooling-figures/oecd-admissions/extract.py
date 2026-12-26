"""Refresh the published source cells. Supply the OECD D6 workbook as an argument."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
WORKBOOK_SHA = "7fa41b7c4093fd3255f140715df47fee0351abaab694dae62c2765c93c3a8169"
FINLAND = "https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/khak/13ry.px"


def extract_oecd(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != WORKBOOK_SHA:
        raise ValueError("The source workbook changed. Review the sheet layout and flags.")
    book = load_workbook(path, read_only=True, data_only=True)
    figure = book["Figure D6.6."]
    roster = [name for (name,) in figure.iter_rows(min_row=44, max_row=63, min_col=2,
                                                   max_col=2, values_only=True)]
    assert len(set(roster)) == 20 and None not in roster
    table = book["Table D6.4."]
    cells = {r[0]: (i, r) for i, r in enumerate(table.iter_rows(
        min_row=11, max_row=52, max_col=8, values_only=True), start=11)}
    with (HERE / "oecd-source.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["system", "year", "table_row", "column1", "flag1", "column2", "flag2",
                    "column3", "flag3"])
        for name in roster:
            i, row = cells[name]
            year = 2023 if "1" in str(row[1]).split(", ") else 2024
            w.writerow([name, year, i, *row[2:8]])
    book.close()


def extract_finland():
    with urlopen(FINLAND, timeout=30) as r:
        dimensions = json.load(r)["variables"]
    choices = {"Year": ["2024"], "Area of educational institutions": ["SSS"],
               "Gender": ["SSS"]}
    query = []
    for dim in dimensions:
        values = dim["values"] if dim["code"] == "contentscode" else choices[dim["text"]]
        query.append({"code": dim["code"], "selection": {"filter": "item", "values": values}})
    body = json.dumps({"query": query, "response": {"format": "json-stat2"}}).encode()
    request = Request(FINLAND, data=body, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=40) as r:
        data = json.load(r)
    cats = data["dimension"]["contentscode"]["category"]
    with (HERE / "finland-source.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "code", "item", "value"])
        for code, i in sorted(cats["index"].items(), key=lambda pair: pair[1]):
            w.writerow([2024, code, cats["label"][code], data["value"][i]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    extract_oecd(args.workbook)
    extract_finland()
