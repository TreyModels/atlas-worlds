"""Compare aggregate student counts around the 1992 Addu secondary opening."""

import re
import sys
from pathlib import Path

import pandas as pd
import pymupdf

output = Path(__file__).resolve().parent
with pymupdf.open(sys.argv[1]) as pdf:
    table = "\n".join(page.get_text(sort=True) for page in pdf)


def count_row(label):
    match = re.search(rf"^\s*{re.escape(label)}[ \t]+(.*)$", table, re.MULTILINE)
    values = [int(token.replace(",", "")) for token in match.group(1).split()]
    assert len(values) == 28
    return pd.Series(values, index=range(1988, 2016))


addu = count_row("Addu Atoll (S)")
other = count_row("Atolls") - addu
assert (other > 0).all()
# Ministry of Education, World Bank ICR annex 2, attachment B (PDF page 53).
# Zero before the opening is a structural zero for this particular school.
school = {1988: 0, 1991: 0, 1992: 339, 1993: 416, 1994: 446, 1995: 468, 1996: 488}
records = []
for start, end in [(1988, 1991), (1991, 1993), (1991, 1994), (1991, 1995)]:
    growth_addu = 100 * (addu[end] / addu[start] - 1)
    growth_other = 100 * (other[end] / other[start] - 1)
    rest_growth = 100 * ((addu[end] - school[end]) / (addu[start] - school[start]) - 1)
    records.append(
        dict(
            start=start,
            end=end,
            addu_start=addu[start],
            addu_end=addu[end],
            other_start=other[start],
            other_end=other[end],
            addu_growth=growth_addu,
            other_growth=growth_other,
            gap_points=growth_addu - growth_other,
            new_school_roll=school[end],
            gap_excluding_school=rest_growth - growth_other,
        )
    )
pd.DataFrame(records).to_csv(
    output / "atoll_growth.csv", index=False, float_format="%.3f"
)
