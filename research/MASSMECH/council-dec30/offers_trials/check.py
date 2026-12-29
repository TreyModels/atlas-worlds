"""Replay the published-aggregate audit. No downloads or individual data."""
import argparse
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def points(number):
    return format(D(number) * 100, ".1f") if number else ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--papers", type=Path,
                        help="optional folder of GH16.pdf, GH26.pdf and CO02.pdf")
    args = parser.parse_args()
    assert digest(ROOT / "PLAN.md") == (ROOT / "PLAN.sha256").read_text().split()[0]
    sources = {r["id"]: r for r in rows("sources.csv")}
    if args.papers:
        for key, item in sources.items():
            if item["sha256_local_copy"]:
                assert digest(args.papers / (key + ".pdf")) == item["sha256_local_copy"], key
    gates = rows("gates.csv")
    assert len(gates) == 10
    for trial in ("Ghana", "Colombia"):
        check = {r["gate"]: r["assessment"] for r in gates if r["trial"] == trial}
        assert set(check) == set("12345") and check["2"] == "unverified"
        print(trial, "same-intake price comparison unavailable")
    samples = {r["comparison"]: r for r in rows("samples.csv")}
    for group, sample in samples.items():
        if group.startswith("GH_"):
            assert int(sample["applicants_or_screened"]) - int(sample["pre_assignment_excluded"]) == (
                int(sample["offer"]) + int(sample["control"]))
    assert samples["GH_YEAR"]["table_n"] == samples["GH_CALL"]["table_n"] == ""
    assert int(samples["GH_2013"]["followup_attempted"]) == 2064 - 14
    for group in ("CO_BOG", "CO_COMB"):
        assert int(samples[group]["table_n"]) < int(samples[group]["completed_contacts_or_interviews"]) < (
            int(samples[group]["followup_attempted"])) < int(samples[group]["applicants_or_screened"])
    fee, = rows("cost.csv")
    assert fee["units"] == "USD" and int(fee["table_n"]) < int(samples["CO_BOG"]["table_n"])
    results = []
    records = rows("evidence.csv")
    assert len(records) == len({r["id"] for r in records}) == 10
    for row in records:
        key = row["id"]
        assert row["source_page"] == sources[row["source"]]["url"] + "#page=" + row["pdf_page"].split("–")[0]
        coefficient, se = row["coefficient"], row["standard_error"]
        assert bool(coefficient) == bool(se)
        if key == "GH_CALL":
            assert not coefficient and row["total_n"] == "1686"
            continue  # Tracking diagnostic only.
        if key == "GH_YEAR":
            assert not coefficient and not any(row[c] for c in ("offered_n", "comparison_n", "total_n"))
            coefficient = str(D(row["offered_mean"]) - D(row["comparison_mean"]))
        elif key in ("GH_F", "GH_M"):
            assert int(row["offered_n"]) + int(row["comparison_n"]) == int(row["total_n"])
            assert D(row["offered_mean"]) - D(row["comparison_mean"]) == D(coefficient)
        else:
            assert key.startswith("CO_") and not row["offered_mean"]
            assert int(row["total_n"]) == (1147 if "_BOG_" in key else 1577)
            assert (row["coverage"] == "private only") == (not key.endswith("_ANY"))
        results.append((key, row["population"], row["horizon"], row["measure"],
                        row["estimate_type"], points(coefficient), points(se), row["total_n"]))
    assert sum(int(r["total_n"]) for r in records if r["id"] in ("GH_F", "GH_M")) == (
        int(samples["GH_2013"]["table_n"]))
    with (ROOT / "points.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["id", "population", "horizon", "measure", "estimate_type",
                         "difference_pp", "published_se_pp", "table_n"])
        writer.writerows(results)
    print(len(results), "related comparisons written, no pooled result or reconstructed SE")


if __name__ == "__main__":
    main()
