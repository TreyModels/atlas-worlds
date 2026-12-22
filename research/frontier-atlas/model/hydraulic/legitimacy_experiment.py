"""Paired multiscale crises, fiscal protection, and contingent unity recognition."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np

from cascade_experiment import D, Geography, REGIONS, compile_network, layers, scenarios, simulate, starts, write
from cascade_geography import SpatialDefense, physical_graph

OUT = Path(__file__).resolve().parent / "legitimacy-results"
ARMS = {"zero": (0, False), "weak_fixed": (.10, False), "weak_contingent": (.10, True),
        "strong_fixed": (.24, False), "strong_contingent": (.24, True)}
PROFILES = ("concentrated", "distributed")


def crisis_draws(geo, seed, years):
    rng = np.random.default_rng(seed + 15840)
    risk, basin_index, _ = layers(geo)
    # Shared random streams across geographies. Physical exposure differs.
    flood = (rng.random((years, D)) < .035 * risk) * rng.uniform(.06, .19, (years, D))
    disease = (rng.random((years, D)) < .04) * rng.uniform(.008, .033, (years, D))
    regional_flood = np.zeros_like(flood)
    regional_disease = np.zeros_like(disease)
    large = np.zeros_like(flood)
    broad = np.zeros_like(disease)
    phase = np.repeat(rng.uniform(.55, 1.6, size=(years+19)//20), 20)[:years]
    regional_trigger = rng.random(years) < .115 * phase
    disease_trigger = rng.random(years) < .105 * phase
    epicenters, watersheds = rng.integers(0, D, size=(2, years))
    strengths = rng.uniform(.15, .34, years)
    illness = rng.uniform(.025, .065, years)
    for t in np.flatnonzero(regional_trigger):
        anchor = watersheds[t]
        footprint = (basin_index == basin_index[anchor]) | (geo.distance[anchor] < .20)
        regional_flood[t, footprint] = strengths[t] * np.minimum(1.3, risk[footprint])
    for t in np.flatnonzero(disease_trigger):
        footprint = geo.distance[epicenters[t]] < .36
        regional_disease[t:t+3, footprint] = np.maximum(regional_disease[t:t+3, footprint], illness[t])
    huge_trigger = rng.random(years) < .014 * phase
    broad_trigger = rng.random(years) < .012 * phase
    # Rare landscape-wide pulses. Flood footprints follow watershed and
    # proximity, while broad epidemic losses span the full model window.
    for t in np.flatnonzero(huge_trigger):
        anchor = watersheds[t]
        footprint = (basin_index == basin_index[anchor]) | (geo.distance[anchor] < .44)
        large[t:t+2, footprint] = .37 + .12 * strengths[t]
    for t in np.flatnonzero(broad_trigger):
        broad[t:t+4] = np.maximum(broad[t:t+4], (.037 + .27*illness[t]) * (.75 + .45*geo.market))
    flood = np.minimum(.65, flood + regional_flood + large)
    disease = np.minimum(.16, disease + regional_disease + broad)
    return flood, disease


class Institutions:
    def __init__(self, strength, erodes, flood, disease):
        self.strength, self.erodes = strength, erodes
        self.flood, self.disease = flood, disease
        n, d = flood.shape[1:]
        self.legitimacy = np.zeros((n,d))
        self.grievance = np.zeros((n,d))
        self.relief = np.zeros((n,d))
        self.underrelief = np.zeros((n,d))
        self.shock = np.zeros((n,d), dtype=bool)
        self.levy = np.zeros((n,d))
        self.current_discount = np.zeros((n,d))
        self.years_unified = np.zeros(n, dtype=int)
        self.reunifications = np.zeros(n, dtype=int)
        self.fragments = np.zeros(n, dtype=int)
        self.low_recognition_fragments = np.zeros(n, dtype=int)
        self.had_unity = np.zeros(n, dtype=bool)
        self.total_relief = np.zeros(n)
        self.gains_by_recognized_claimants = np.zeros(n, dtype=int)

    def shocks(self, t):
        return self.flood[t], self.disease[t]

    def revenue(self, year, revenue, owner, members, present, cash, base, flood, disease, succession):
        united = present.sum(axis=1) == 1
        recognizers = self.legitimacy > 0
        # Baseline recognition attaches when an incumbent restores unity.
        self.legitimacy = np.where(present, self.legitimacy, 0)
        self.legitimacy = np.where(present & united[:, None] & ~recognizers, .80, self.legitimacy)
        self.legitimacy = np.where(present & united[:, None], self.legitimacy + .028*(1-self.legitimacy),
                                  .982*self.legitimacy)
        if self.erodes:
            self.legitimacy[succession] *= .72
        pressure = self.grievance
        potential = np.einsum("ndk,nd->nk", members, revenue)
        damage = np.einsum("ndk,nd->nk", members, (flood+.8*disease)*revenue)
        request = 1.25*damage
        self.relief = np.minimum(request, .32*np.maximum(cash,0)+.08*potential)
        self.total_relief += self.relief.sum(axis=1)
        self.underrelief = np.maximum(request-self.relief,0)/np.maximum(potential,.012)
        self.shock = damage > .05 * np.maximum(potential,.012)
        # The extraction response elicits extra current remittances at a
        # delayed legitimacy/cooperation cost.
        self.levy = np.where(present, np.clip(-cash/np.maximum(base,.025),0,.20),0)
        self.current_discount = np.where(self.legitimacy > 0, self.strength*(.45-self.legitimacy), 0)
        multiplier = 1 + self.levy + self.strength*self.legitimacy - .23*np.clip(pressure,0,1)
        return revenue * np.clip(multiplier[np.arange(len(owner))[:,None],owner],.65,1.48)

    def fiscal_outcome(self, unmet, stress, present):
        # Distinguish a single shock from recurring unaddressed fiscal failure.
        prior = self.grievance.copy()
        self.grievance = np.where(present, .84*prior + 1.8*self.underrelief + .34*unmet + .13*self.levy, 0)
        if self.erodes:
            compounded = np.clip(prior-.12, 0, 1) * (self.underrelief + .48*np.minimum(stress,.8))
            self.legitimacy *= np.maximum(.1, 1 - .31*compounded)

    def adjust_margin(self, margin, owner):
        own = self.legitimacy[np.arange(len(owner))[:,None],owner]
        return margin + self.strength*.23*(own[:,None,:]-own[:,:,None])

    def adjust_rebellion(self, pressure, owner):
        idx = np.arange(len(owner))[:,None]
        return pressure + .18*self.grievance[idx,owner] + self.current_discount[idx,owner]

    def reset(self, draw, state):
        self.legitimacy[draw,state] = self.grievance[draw,state] = 0

    def transition(self, draw, loser, winner, moved, former, rebels):
        if rebels:
            self.reset(draw,winner)
        else:
            attractive = self.legitimacy[draw,winner] - self.legitimacy[draw,loser]
            self.gains_by_recognized_claimants[draw] += int(self.strength > 0 and attractive > .25)
        if self.erodes:
            self.legitimacy[draw,loser] *= max(.18, 1-.58*moved/former)

    def record_year(self, prior, current, owner):
        unity = current == 1
        reunion = (prior > 1) & unity
        fragment = (prior == 1) & ~unity
        self.reunifications += reunion & self.had_unity
        self.fragments += fragment
        self.low_recognition_fragments += fragment & (self.legitimacy.max(axis=1) < .5)
        self.had_unity |= unity
        self.years_unified += unity


def run(region, years, draws):
    seeds = list(range(7, 7+draws))
    geo = Geography.load(region)
    regional = layers(geo)
    components = compile_network(regional[2])
    initial = starts(geo, seeds, 7)
    world = scenarios(seeds, years)
    routes, anchors = physical_graph(geo, 1)
    flood, disease = (np.stack(item,axis=1) for item in zip(*(crisis_draws(geo,seed,years) for seed in seeds)))
    summaries, endpoints, paths = [], [], []
    for profile, (arm,(strength, erodes)) in product(PROFILES, ARMS.items()):
        geo_defense = SpatialDefense(geo,routes,anchors,"terrain",profile,"severe",world[0]["frontier"])
        institution = Institutions(strength,erodes,flood,disease)
        outcome, path, _ = simulate(geo,regional,components,initial,world,1,1,1,geo_defense,institution)
        key = dict(region=region,profile=profile,arm=arm,years=years)
        extras = {name:getattr(institution,name) for name in
                  ("years_unified","reunifications","fragments","low_recognition_fragments","total_relief","gains_by_recognized_claimants")}
        first=np.asarray(outcome["first_unified"])
        summaries.append(dict(**key,draws=draws,ever_unified=int((first>0).sum()),by_250=int(sum((first>0)&(first<=250))),
                              ending_unified=int(sum(outcome["final_states"]==1)),qin_like=sum(outcome["qin_like"]),
                              succession_assessable=sum(outcome["succession_assessable"]),
                              retained_after_succession=sum(outcome["retained_after_succession"]),
                              **{f"mean_{k}":float(np.mean(v)) for k,v in extras.items()}))
        endpoints.extend(dict(**key,seed=seed,**{k:v[i] for k,v in {**outcome,**extras}.items()})
                         for i,seed in enumerate(seeds))
        paths.extend(dict(**key,**row) for row in path)
        print(summaries[-1],flush=True)
    OUT.mkdir(exist_ok=True)
    for name, records in (("summary",summaries),("endpoints",endpoints),("trajectories",paths)):
        write(OUT / f"{region}-{name}.csv",records)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region",required=True,choices=REGIONS)
    parser.add_argument("--years",type=int,default=2000)
    parser.add_argument("--draws",type=int,default=32)
    args=parser.parse_args()
    if args.draws<1 or args.years<1:
        parser.error("years and draws must be positive")
    run(args.region,args.years,args.draws)
