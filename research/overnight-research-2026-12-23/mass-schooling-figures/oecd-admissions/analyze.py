"""Compare the admissions stages using the archived source cells (standard library)."""
import csv
from collections import Counter
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (HERE / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})


def compare(no_offer, unused, tolerance=0):
    if abs(no_offer - unused) <= tolerance:
        return "tie"
    return "no offer" if no_offer > unused else "after offer"


def system_result(row):
    flags = tuple(row[f"flag{i}"] for i in (1, 2, 3))
    first, unused, rejected = [float(row[f"column{i}"]) if row[f"column{i}"] else None
                               for i in (1, 2, 3)]
    study = first
    offer = takeup = common = conditional = practical = None
    if flags == ("", "", ""):
        status = "complete"
        assert abs(first + unused + rejected - 100) < 0.02
        offer = first + unused
        takeup = 100 * first / offer
        common = compare(rejected, unused)
        practical = compare(rejected, unused, 1)
        conditional = compare(rejected, 100 - takeup)
    elif flags == ("d", "x(1)", ""):
        status = "offers combined"
        study = None
        offer = first
    elif flags == ("", "a", ""):
        status = "post-offer category inapplicable"
        assert abs(first + rejected - 100) < 0.001
        offer = first  # Scotland: published OECD accepted share, not all raw offers issued.
    elif flags == ("", "m", "m"):
        status = "studying only"
    else:
        raise ValueError(f"Unrecognised coding for {row['system']}: {flags}")
    return dict(system=row["system"], year=row["year"], coverage=status,
                graduate_application_pct=None, offer_per_100_applicants=offer,
                no_offer_per_100_applicants=rejected, unused_offer_per_100_applicants=unused,
                studying_per_100_applicants=study, studying_per_100_accepted=takeup,
                larger_loss_per_100_applicants=common, larger_loss_1pp_tie=practical,
                larger_conditional_loss=conditional)


def summarize(label, rows):
    counts = Counter(r["larger_loss_1pp_tie"] for r in rows)
    return dict(sample=label, systems=len(rows), no_offer_larger_exact=sum(
        r["larger_loss_per_100_applicants"] == "no offer" for r in rows),
        no_offer_larger_by_over_1pp=counts["no offer"], within_1pp=counts["tie"],
        after_offer_larger_by_over_1pp=counts["after offer"],
        no_offer_larger_conditional=sum(r["larger_conditional_loss"] == "no offer" for r in rows),
        median_no_offer_per_100=median(r["no_offer_per_100_applicants"] for r in rows),
        median_unused_offer_per_100=median(r["unused_offer_per_100_applicants"] for r in rows))


def main():
    rows = [system_result(r) for r in read("oecd-source.csv")]
    assert len({r["system"] for r in rows}) == 20
    write("system-results.csv", rows)
    full = [r for r in rows if r["coverage"] == "complete"]
    write("comparison.csv", [summarize("all complete", full), summarize(
        "omit Flemish Community", [r for r in full if r["system"] != "Flemish Comm. (Belgium)"])])
    values = {r["code"]: float(r["value"]) for r in read("finland-source.csv")}
    apply = sum(values[k] for k in ("yliha_pro", "amkha_pro", "amkyliha_pro"))
    assert abs(apply + values["ammha_pro"] + values["eihak_pro"] - 100) <= 0.21
    start = values["yliopisto_pro"] + values["amk_pro"]
    write("finland-cohort.csv", [dict(year=2024, spring_matriculation_passers=int(values["yyht"]),
                                      pct_applied_higher_education=apply,
                                      pct_started_higher_education=start,
                                      application_minus_start_pp=apply-start)])


if __name__ == "__main__":
    main()
