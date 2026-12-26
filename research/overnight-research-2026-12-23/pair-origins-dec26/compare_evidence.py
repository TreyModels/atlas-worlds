"""Combine source observations, measured pretrends, completion and finance for the fixed pairs."""

from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
pairs = pd.read_csv(out.parent / "astra-review/bundle/pairs_school_year.csv")
events = pd.read_csv(out / "source_events.csv")
q = pd.read_csv(out / "outcome_audit.csv").set_index("code")
raw = pd.read_csv(out / "episode_changes.csv")
dates = pd.read_csv(out / "threshold_dates.csv").query(
    "stage=='secondary' and threshold==10"
)
bank = pd.read_csv(out / "bank_project_windows.csv")
assert set(events.code) == set(q.index)
readings = {
    "OMN": "School provision in Oman was rising before the matched window and kept expanding. Zimbabwe entered its window after higher exam charges and reported unmet demand for assistance. The records do not isolate a national price or capacity effect.",
    "BWA": "Botswana extended the junior cycle after securing entry for primary completers. Namibia still rationed senior places geographically. These are different barriers at different grades; the national secondary ratios combine them.",
    "DOM": "The Dominican evidence establishes mixed provision at the endpoint. Bangladesh already subsidized rural girls before the selected stall. National roll changes cannot isolate private supply or the subsidy.",
    "PER": "Peruvian infrastructure investments were already reaching poorer districts. Belize reported selective admission and pressure on secondary places. The Peru programme spans multiple levels, leaving the secondary-specific order open.",
    "PRY": "Paraguay extended basic education through grades 7–9 and supported construction and training. Nauru experienced a fiscal and staffing breakdown. The exact lead between Paraguayan construction and teacher deployment is unresolved.",
    "BTN": "Bhutan's schools and teachers were growing before the named 2003 credit. Malawi had already removed primary fees and reported insufficient conventional secondary places for the resulting pipeline. Earlier funding in Bhutan remains possible.",
    "DZA": "Algeria was changing which years belonged to primary and middle school. Some rural Panamanian primary graduates had no nearby lower-secondary provision. These records identify reclassification and a local supply barrier, respectively.",
    "NIC": "Nicaraguan pupil rolls were already increasing at baseline. Eritrea added secondary schools during its stalled window. More facilities alone cannot distinguish which national rate would rise.",
    "NPL": "Nepal's lower-secondary network expanded strongly before 2000, with flat school counts and continued teacher growth around baseline. Ghana's budget review shows recurrent pay pressure and rising basic rolls. It provides no corresponding secondary-place chronology.",
    "SYR": "Syria extended compulsory schooling during its rise. Yemen approved a targeted secondary-access project during its stall. Both decisions precede some subsequent outcomes, but the available records do not establish their national delivery sequences.",
    "IDN": "Indonesian operating transfers and later construction agreements can be dated before observed places and take-up. Honduras reported both financial barriers and restricted rural provision; the official upper-cycle duration also changed.",
    "LSO": "Lesotho's first fee-free primary cohort reached secondary during the rise. Ethiopia's ministry reports that demand for university entrants raised progression into preparatory grades during its national stall. The two mechanisms act on different transitions.",
    "SLB": "Solomon Islands fee relief arrived late in the rise. Tanzania experienced a large secondary build-out before its stall. Choosing the survey window changes which investments are visible.",
    "LAO": "Lao staffing had already begun expanding before the 2011 project approval. Burundi also built classrooms and removed an admissions exam before or around the start of its stall. Cycle changes in both systems complicate attribution.",
    "SEN": "Senegal's middle-school construction programme began before the rise. Liberia reopened schools after Ebola as its comparison window began. Recovery and new capacity have different implications for the measured trajectories.",
    "STP": "São Tomé successively expanded capacity through the final primary grades ahead of secondary growth, and subsequently consolidated tertiary institutions. Beninese fee relief predated its stall. Neither record supplies a complete annual budget-to-place sequence.",
    "CIV": "Côte d’Ivoire extended compulsory schooling and financed use of private places. The Nigerian survey documents households’ constraints but provides no before-and-after demand measure. The Ivorian pupil and population series also fail the exact GER identity in this release.",
}
assert set(readings) == set(pairs.rise_code)
pieces = []
for i, p in pairs.iterrows():
    row = dict(pair=i + 1, comparison=readings[p.rise_code])
    for role in ["rise", "stall"]:
        code = p[role + "_code"]
        ys = int(p[role + "_year"])
        row.update(
            {
                role + "_code": code,
                role + "_years": f"{ys}–{ys + 5}",
                role + "_ger_change_pp": q.loc[code, "uis_ger_change"],
            }
        )
        for m in ["pupils", "teachers_per_100_age", "public_spend", "feeder_count"]:
            for phase in ["before", "during"]:
                selected = raw[
                    (raw.code == code)
                    & (raw.stage == "secondary")
                    & (raw.metric == m)
                    & (raw.period == phase)
                ]
                row[f"{role}_{m}_{phase}_pct"] = selected.change.iloc[0]
        for m in ["pupils", "teachers"]:
            row[f"{role}_{m}_10pct_date"] = dates[
                (dates.code == code) & (dates.metric == m)
            ].first_year.iloc[0]
        row[role + "_source_links"] = " | ".join(
            events.loc[events.code.eq(code), "url"]
        )
    pieces.append(row)
pd.DataFrame(pieces).to_csv(
    out / "pair_interpretations.csv", index=False, float_format="%.4f"
)
fin = pd.read_csv(out / "wdi_spending.csv").pivot(
    index=["pair", "metric", "phase"], columns="role", values="growth_pct"
)
fin["diff"] = fin.rise - fin.stall
table = fin.groupby(["metric", "phase"]).agg(
    complete_pairs=("diff", "count"), median_paired_growth_diff=("diff", "median")
)
table.to_csv(out / "wdi_summary.csv", float_format="%.5f")
bank.groupby(["stage", "phase", "role"]).agg(
    systems=("code", "size"),
    with_approval=("count", lambda s: (s > 0).sum()),
    project_approvals=("count", "sum"),
).to_csv(out / "approval_summary.csv")
# Verify the primary-staffing signal against basic development balance across the very same pairs.
staff = (
    pd.read_csv(out / "primary_staffing_decomposition.csv")
    .query("period=='before'")
    .copy()
)
staff = staff.merge(
    pairs.assign(pair=np.arange(1, 18))[
        [
            "pair",
            "rise_electricity_base",
            "stall_electricity_base",
            "rise_dtp3_base",
            "stall_dtp3_base",
            "rise_code",
            "stall_code",
        ]
    ],
    on="pair",
    validate="one_to_one",
)
staff["both_baselines_within_15pp"] = (
    abs(staff.rise_electricity_base - staff.stall_electricity_base) <= 15
) & (abs(staff.rise_dtp3_base - staff.stall_dtp3_base) <= 15)
staff.to_csv(out / "staffing_pair_balance.csv", index=False, float_format="%.5f")
