"""Historical scenario sensitivity for one-time gains and damaged tax bases."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np

from cascade_experiment import D, Geography, REGIONS, compile_network, layers, scenarios, simulate, starts, write
from cascade_geography import SpatialDefense, physical_graph
from legitimacy_experiment import Institutions, crisis_draws

OUT = Path(__file__).resolve().parent / "spoils-results"
ARMS = {"neither": (False, False), "treasury_only": (True, False),
        "damage_only": (False, True), "treasury_and_damage": (True, True)}


class Spoils:
    def __init__(self, draws, capture, damage):
        self.capture, self.damage = capture, damage
        self.impairment = np.zeros((draws, D))
        self.total_capture = np.zeros(draws)
        self.paid_events = np.zeros(draws, dtype=int)
        self.total_output_loss = np.zeros(draws)

    def output_multiplier(self):
        self.total_output_loss += self.impairment.sum(axis=1)
        multiplier = 1 - self.impairment
        self.impairment *= .82
        return multiplier

    def transfer(self, row, loser, winner, moved, former, treasuries, income):
        if self.capture:
            proportion = income[moved].sum() / income[former].sum()
            amount = max(0, treasuries[row, loser]) * .65 * proportion
            treasuries[row, loser] -= amount
            treasuries[row, winner] += amount
            self.total_capture[row] += amount
            self.paid_events[row] += amount > 0
        if self.damage:
            self.impairment[row, moved] = np.minimum(.45, self.impairment[row, moved] + .20)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", choices=REGIONS, required=True)
    parser.add_argument("--draws",type=int,default=32)
    parser.add_argument("--years",type=int,default=2000)
    args=parser.parse_args()
    if args.draws<1 or args.years<1:
        parser.error("Positive draws and years required")
    seeds=list(range(7,7+args.draws))
    geo=Geography.load(args.region)
    world=scenarios(seeds,args.years)
    regional=layers(geo)
    components=compile_network(regional[2])
    initial=starts(geo,seeds,7)
    routes,anchors=physical_graph(geo,1)
    flood,disease=(np.stack(a,axis=1) for a in zip(*(crisis_draws(geo,s,args.years) for s in seeds)))
    summary,endpoints=[],[]
    for profile,(name,(capture,damage)) in product(("concentrated","distributed"),ARMS.items()):
        spatial=SpatialDefense(geo,routes,anchors,"terrain",profile,"severe",world[0]["frontier"])
        institutions=Institutions(.24,True,flood,disease)
        spoils=Spoils(args.draws,capture,damage)
        result,_,_=simulate(geo,regional,components,initial,world,1,1,1,spatial,institutions,spoils)
        key=dict(region=args.region,profile=profile,arm=name)
        merged={**result,"unified_years":institutions.years_unified,"territorial_breakups":institutions.fragments,
                "captured_treasury":spoils.total_capture,"transfers_with_cash":spoils.paid_events,
                "district_output_loss_years":spoils.total_output_loss}
        endpoints.extend(dict(**key,seed=seed,**{k:v[i] for k,v in merged.items()}) for i,seed in enumerate(seeds))
        first=np.asarray(result["first_unified"])
        summary.append(dict(**key,draws=args.draws,ever_unified=int((first>0).sum()),
                            by_250=int(((first>0)&(first<=250)).sum()),ending_unified=int((result["final_states"]==1).sum()),
                            **{f"mean_{k}":float(np.mean(v)) for k,v in merged.items() if k in
                               ("unified_years","territorial_breakups","captured_treasury","transfers_with_cash",
                                "district_output_loss_years","territorial_gains","whole_absorptions")}))
        print(summary[-1],flush=True)
    OUT.mkdir(exist_ok=True)
    write(OUT/f"{args.region}-summary.csv",summary)
    write(OUT/f"{args.region}-endpoints.csv",endpoints)


if __name__=="__main__":
    main()
