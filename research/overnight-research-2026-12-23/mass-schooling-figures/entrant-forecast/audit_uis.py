"""Print entrant and graduate count label candidates from a UIS OPRI bulk release."""
import csv
import io
import sys
from zipfile import ZipFile

with ZipFile(sys.argv[1]) as release:
    with release.open("OPRI_LABEL.csv") as raw:
        labels = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig"))
        for row in labels:
            label = row["INDICATOR_LABEL_EN"].lower()
            if "entrant" in label or "admission" in label or ("graduat" in label and "(number)" in label):
                print(row)
