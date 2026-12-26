"""Print UK register admissions from the Philippines in Table 4 of the DFID report."""
import argparse
import csv
import re
import sys
from pathlib import Path

from pypdf import PdfReader


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="International recruitment of health workers to the UK")
    args = parser.parse_args()
    page = PdfReader(args.pdf).pages[10].extract_text()
    table = page.split("Table 4: Main Source Countries to the UK Nurse Register")[1]
    years = re.search(r"(?m)^Country\s+([^\n]+)", table).group(1).split()
    counts = re.search(r"(?m)^Philippines\s+([^\n]+)", table).group(1).split()
    if years != ["1998/99", "1999/2000", "2000/01", "2001/02", "2002/03"]:
        raise ValueError("Unexpected year columns in Table 4")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["registration_year", "philippines_admissions"])
    writer.writerows(zip(years, map(int, counts), strict=True))


if __name__ == "__main__":
    main()
