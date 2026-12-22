"""Validate the spoils scenarios and report paired changes."""
import csv
from itertools import product
from statistics import mean

from spoils_experiment import ARMS, OUT, REGIONS, write


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    records = [r for region in REGIONS for r in read(OUT/f"{region}-endpoints.csv")]
    keys = ("region","profile","arm","seed")
    index = {tuple(r[k] for k in keys):r for r in records}
    seeds = sorted({r["seed"] for r in records})
    profiles = ("concentrated","distributed")
    assert len(index)==len(records)
    assert set(index)==set(product(REGIONS,profiles,ARMS,seeds))
    for r in records:
        cash,damage=ARMS[r["arm"]]
        assert cash or float(r["captured_treasury"])==0
        assert damage or float(r["district_output_loss_years"])==0
        assert int(r["transfers_with_cash"])<=int(r["territorial_gains"])
    for region in REGIONS:
        baseline = read(OUT.parent/"legitimacy-results"/f"{region}-endpoints.csv")
        for r in baseline:
            if r["arm"]!="strong_contingent" or r["seed"] not in seeds:
                continue
            new=index[region,r["profile"],"neither",r["seed"]]
            for key in ("first_unified","final_states","years_unified","territorial_gains","whole_absorptions"):
                assert r[key]==new["unified_years" if key=="years_unified" else key],(key,r,new)
    contrasts=[]
    for region, profile in product(REGIONS,profiles):
        for a,b in (("treasury_only","neither"),("treasury_and_damage","damage_only"),
                    ("damage_only","neither"),("treasury_and_damage","neither")):
            for metric in ("first_unified","unified_years","territorial_gains","whole_absorptions","territorial_breakups"):
                pairs=[(int(index[region,profile,a,seed][metric]),int(index[region,profile,b,seed][metric]))
                       for seed in seeds]
                if metric=="first_unified":
                    pairs=[(x,y) for x,y in pairs if x and y]
                diff=[x-y for x,y in pairs]
                contrasts.append(dict(region=region,profile=profile,arm=a,control=b,metric=metric,
                                      pairs=len(diff),mean_difference=mean(diff) if diff else "",
                                      higher=sum(d>0 for d in diff),lower=sum(d<0 for d in diff)))
    write(OUT/"paired-contrasts.csv",contrasts)
    print(f"Verified {len(records)} trajectories and exact reproduction of the previous control")


if __name__=="__main__":
    main()
