"""Published OECD report only. No survey files, chart digitisation or model fitting."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import pymupdf

HERE = Path(__file__).resolve().parent
PDF_URL = "https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf"
PDF_SHA = "d7e996e5081554339d2012e9c829fa0cc1403f9f9099fe5ee331cc4c577d1f1b"
CODES = ["Netherlands", "Portugal", "Italy", "Slovak Republic", "Hungary"]


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path, key):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    data = {r[key]: r for r in rows}
    check(len(rows) == len(data) == 5 and set(data) == set(CODES), str(path))
    return data


def emit(name, rows, write):
    out = HERE / name
    if write:
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    with out.open(encoding="utf-8", newline="") as f:
        check(list(csv.DictReader(f)) == rows, f"{name} differs from inputs")


def audit(pdf, write):
    check(digest(pdf) == PDF_SHA, "PDF revision mismatch, inspect source first")
    check(digest(HERE / "PLAN.md") == "14d43328fc03123aca24904782a85dc1c0dc1b962eb7e4900963c76402927efb", "plan changed")
    check(digest(HERE / "rowan.csv") == "b69ad0c2f36142ecdeec31c36ce07f3eb312991e86d0c3cc8dcc32f6dd238537", "first read changed")
    with pymupdf.open(pdf) as doc:
        # PDF pages are offset from the printed numbering by two pages.
        pages = {p.number + 1: " ".join(p.get_text().split()) for p in doc}
        check(len(pages) == 74, "pagination")
        check(not doc.embfile_names(), "check PDF attachments")
        check(not any(link.get("uri") for link in doc[42].get_links()), "check figure links")
    anchors = {
        26: ["collected in 2022 and 2023", "population level within each country"],
        28: ["53% of firms with a skill gap", "37% of firms with no gap"],
        29: ["internal job mobility", "mentoring", "performance monitoring", "feedback"],
        30: ["Around nine in ten", "Figure 2.1."],
        42: ["Offer training (Model 1)", "Observations 34 588", "moderate gaps (Model 2)"],
        43: ["Figure 2.11.", " ".join(CODES), "Gap No gap Don't know", "any size skill gap",
             "country-size-industry", "firm size, industry and country", "p-values in brackets", "*** p <0.001"],
        49: ["2021 and 2022", "main reference period: 2020", "nine months after"],
        51: ["QB2 x x x x x"],
        52: ["completed by September 2022"],
        54: ["reverting the scale", "an updated dataset"],
        56: ["Hungary (N = 6 714)", "Pass Pass Fail (small number of cases*) Pass Pass"],
        58: ["country, industry, and enterprise size"],
        59: ["gap_0", "no skill gap or don’t know", "gap_1"],
        60: ["solution_a_1", "Provide training Q3"],
        61: ["train_flag_1", "training activity in reference year QB2"],
        65: ["their current job", "5) None 6) Don’t know", "Q3.", "A Provide training"],
        68: ["QB2.", "in 20XX?", "self-directed learning"],
        69: ["QB4.", "preferred strategy"],
    }
    for page, tests in anchors.items():
        for test in tests:
            check(test in pages[page], f"PDF page {page} missing {test}")
    print("PASS report hash, source labels, dates, item routing and scope")
    a = read(HERE / "rowan.csv", "country")
    b = read(HERE.parent / "review" / "chair_on_employers.csv", "system")
    translate = {"larger": "higher", "smaller": "lower", "indistinguishable": "indistinguishable"}
    fig = []
    for country in CODES:
        x, y = a[country], b[country]
        check((y["figure"], y["pdf_page"], y["printed_page"]) == ("2.11", "43", "41"), country)
        check(x["uncertain_response_visible"] == "yes", country)
        first = translate[x["gap_vs_no_gap"]]
        unknown = translate[x["uncertain_response_vs_no_gap"]]
        check(first == y["gap_vs_no_gap"] and unknown == y["unknown_vs_no_gap"], country)
        fig.append(dict(country=country, gap_vs_no_gap=first, unknown_vs_no_gap=unknown,
                        readers="2", source=PDF_URL + "#page=43"))
    emit("figure211.csv", fig, write)
    print("PASS 5 country labels, 3 categories, 2 readers. Bar directions are manual inputs.")
    # Read the printed table, keeping the row predictor distinct from its column outcomes.
    table = pages[43].split("Table 2.4.")[1].split("Note:")[0]
    m = re.search(r"OLS coefficients Experiencing any size skill gap \(Model 1\) "
                  r"Experiencing pronounced skill gaps \(Model 2\) Offer training "
                  r"(-?[\d.]+)\*\*\* \(([\d.]+)\) (-?[\d.]+)\*\*\* \(([\d.]+)\) "
                  r"R-squared ([\d.]+) ([\d.]+) Observations (\d+ \d+) (\d+ \d+)", table)
    check(m, "Table 2.4 layout")
    models = []
    for j, outcome in enumerate(["any_gap", "pronounced_gap"]):
        models.append(dict(model=str(j + 1), outcome=outcome, predictor="training_offered",
                           ols=m[1 + j * 2], p_printed=m[2 + j * 2], p_bound="<0.001",
                           r_squared=m[5 + j], observations=m[7 + j].replace(" ", ""),
                           source=PDF_URL + "#page=43"))
    emit("table24.csv", models, write)
    print("PASS Table 2.4 extraction", [(r["ols"], r["observations"]) for r in models])
    # Compare achieved samples across annexes. Counts do not supply the bar denominators.
    achieved = {"Hungary": "6 715", "Italy": "17 617", "Netherlands": "4 450",
                "Portugal": "3 419", "Slovak Republic": "2 387"}
    for country, count in achieved.items():
        for page in (50, 73):
            check(re.search(re.escape(country) + r"[ 0-9]+" + count + r"\b", pages[page]), country)
    total = sum(int(v.replace(" ", "")) for v in achieved.values())
    check(total == 34588, "achieved sample")
    print("PASS achieved sample", total, "Table A A.4 differs by one for Hungary")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, help="local copy of the published report")
    parser.add_argument("--write", action="store_true", help="regenerate the two output tables")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        path = args.pdf or Path(tmp) / "report.pdf"
        if not args.pdf:
            subprocess.run(["curl", "-fsSL", "--max-time", "60", PDF_URL, "-o", str(path)], check=True)
        audit(path, args.write)
