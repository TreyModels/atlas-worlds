"""V8 system-identification world: one shared corruption process, four rival enforcement rules.

All outputs are synthetic. No agent represents a real official.

Design (see SPEC.md):
  * The corruption-generation process is shared by every rule (obligations can be switched off).
  * Enforcement = aggregate intensity g_rule(t)  x  within-year allocation w_rule(i,t).
    The two tests in tests.py target these two parts separately ("when" and "who").
  * Every rule and every observable uses information dated t-1 or earlier when deciding year t.

Rules
  null      evidence-driven anti-corruption: risk follows accumulated misconduct; intensity follows prevalence.
  bus       owner's hypothesis: corruption is tolerated while the unit delivers; misconduct is punished where
            delivery failed; protection lapses and exposure rises when a patron falls; intensity follows
            the share of failing units. Rent contraction + inherited obligations drain delivery budgets.
  paranoid  Torigian (Foreign Affairs, 7 Dec 2026): continuous cleansing with no equilibrium; rising
            'temperature'; leader cannot read loyalty, so targets are chosen on noisy loyalty signals whose
            noise grows with fear; top ranks most exposed before successions; corruption only weakly matters;
            the leader's own faction is not protected.
  stalin    consolidation purge: rival factions targeted while they remain; the leader's faction protected;
            denunciation cascades along any tie; intensity front-loaded and fading as rivals are removed.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import numpy as np

SECTORS = ('land', 'finance', 'defence', 'admin')
SECTOR_SHARE = (.30, .20, .15, .35)
RULES = ('null', 'bus', 'paranoid', 'stalin')
CONGRESS = (2012, 2017, 2022, 2027)
CAMPAIGN_START = 2013

# Gross land-grant receipts, trillion CNY (MoF). 2013-2025 from the repository's verified series
# (models/D_chatgpt_v7_identification/data). 2008-2012 approximate MoF figures (to verify).
# 2026 = Jan-Sep 1.6087 annualised (estimate); 2027 = scenario assumption. Gross receipts are an
# opportunity index here, not discretionary rents.
LAND = {2008: 1.03, 2009: 1.42, 2010: 2.94, 2011: 3.15, 2012: 2.85, 2013: 4.12, 2014: 4.26, 2015: 3.25,
        2016: 3.75, 2017: 5.21, 2018: 6.51, 2019: 7.26, 2020: 8.41, 2021: 8.71, 2022: 6.69, 2023: 5.80,
        2024: 4.87, 2025: 4.15, 2026: 2.30, 2027: 2.20}


def rent_index(year: int) -> np.ndarray:
    """Per-sector opportunity index (~1 = typical). Land is data-based; others are labelled scenarios."""
    y = int(np.clip(year, 2008, 2027))
    land = LAND[y] / 5.0
    finance = 1.0 if y < 2018 else 1.15 if y < 2022 else 0.85          # scenario: credit boom then tightening
    defence = 0.8 * 1.07 ** (y - 2013)                                  # scenario: ~7%/yr budget growth
    return np.array([land, finance, defence, 1.0])


def succession(year: int) -> float:
    """1 in a Party Congress year and the year before it, else 0."""
    return float(any(year in (c - 1, c) for c in CONGRESS))


def ramp(year: int) -> float:
    return 0.0 if year < CAMPAIGN_START else 1 - np.exp(-(year - CAMPAIGN_START + 1) / 2.0)


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -35, 35)))


@dataclass(frozen=True)
class Params:
    rule: str = 'bus'
    n: int = 1200
    orgs: int = 40
    start: int = 2008
    end: int = 2026
    # --- shared corruption generation ---
    c0: float = -0.6            # baseline propensity
    alpha: float = 1.0          # response to sector opportunity
    kappa: float = 0.3          # obligations push toward misconduct (bus core; 0 = off)
    tau: float = 0.6            # choice temperature
    deter: float = 3.0          # deterrence from last year's org investigation rate
    obligations: bool = True    # inherited obligations (patron + office legacy)
    omega: float = 0.5          # share of patron obligations inherited by a client at entry
    legacy: float = 0.4         # share of predecessor's obligations inherited by the office
    ob_decay: float = 0.95   # obligations are sticky claims (the payroll), sized in the boom
    ob_gain: float = 0.15       # misconduct creates obligations in proportion to rents taken (boom-era debts)
    pay_share: float = 0.6      # share of current rents that can be channelled to service obligations
    drain: float = 1.0          # unmet obligations drain delivery budgets
    deliv_threshold: float = 0.55
    deliv_noise: float = 0.06
    # --- observation ---
    obs_deliv_noise: float = 0.05
    obs_tie: float = 0.6        # probability a true patron tie is publicly observable
    obs_faction_err: float = 0.15
    # --- enforcement (shared scale) ---
    h_target: float = 0.03      # mean annual investigation hazard at full campaign intensity
    h_pre: float = 0.006
    core_recruit: float = 0.45  # share of post-2012 appointments drawn from the leader's network
    # --- rule-specific weights (unused weights are ignored by other rules) ---
    a_c: float = 1.0            # evidence weight (null, bus); paranoid uses a_c_weak
    a_c_weak: float = 0.2
    tol: float = 0.15           # bus: weight on misconduct where the unit delivered
    a_d: float = 4.0            # bus: delivery gap
    a_pf: float = 1.0           # bus: patron fell in last two years
    a_prot: float = 0.8         # bus: protected by an incumbent top-rank patron
    f0: float = 0.05            # bus: intensity floor in failure-share index
    g_trend: float = 0.08       # paranoid: annual rise of temperature
    s_succ: float = 0.6         # paranoid: succession multiplier (top rank, and intensity)
    a_rank: float = 1.0         # paranoid: top-rank exposure
    a_sig: float = 1.0          # paranoid: weight on (noisy) disloyalty signal
    sig_noise: float = 0.8      # paranoid: signal noise at temperature 1
    a_f: float = 2.0            # stalin: rival faction while rivals remain
    a_core: float = 1.5         # stalin: leader's faction protected
    a_n: float = 0.7            # stalin: denunciation per fallen tie last year
    f_min: float = 0.25         # stalin: residual intensity after consolidation
    k_cons: float = 1.5
    g_cap: float = 5.0

    def check(self):
        if self.rule not in RULES:
            raise ValueError(f'rule must be one of {RULES}')
        if not 0 <= self.tol <= 1:
            raise ValueError('tol in [0,1]')


class World:
    def __init__(self, p: Params, seed: int):
        p.check()
        self.p = p
        ss = np.random.SeedSequence(seed)
        names = ('init', 'choice', 'deliv', 'enforce', 'turnover', 'obs', 'signal')
        self.rng = {k: np.random.default_rng(s) for k, s in zip(names, ss.spawn(len(names)))}
        r = self.rng['init']
        N = p.n
        self.org_sector = r.choice(4, p.orgs, p=SECTOR_SHARE)
        self.org = r.integers(0, p.orgs, N)                      # seat -> organisation (fixed)
        self.rank = r.choice(3, N, p=[.06, .24, .70])             # seat rank (fixed)
        self.sector = self.org_sector[self.org]
        self.next_id = 0
        self.pid = np.full(N, -1, np.int64)
        self.faction = np.zeros(N, np.int8)   # 0 leader core, 1-4 rivals, 5 unaffiliated
        self.theta = np.zeros(N); self.comp = np.zeros(N); self.loyal = np.zeros(N)
        self.B = np.zeros(N); self.E = np.zeros(N); self.corrupt = np.zeros(N, bool)
        self.patron = np.full(N, -1, np.int64)                    # patron person id
        self.tie_obs = np.zeros(N, bool)
        self.fac_obs = np.zeros(N, np.int8)
        self.entry_year = np.zeros(N, np.int32)
        init_fac = r.choice(6, N, p=[.12, .12, .12, .12, .12, .40])
        for i in range(N):
            self._appoint(i, p.start, faction=int(init_fac[i]), rng=r, initial=True)
        self.rival_initial = max(1, int(((self.faction >= 1) & (self.faction <= 4)).sum()))
        self.deliv = np.full(p.orgs, .7); self.deliv_obs_prev = self.deliv.copy()
        self.inv_prev = np.zeros(N, bool)             # seat-level: investigated last year
        self.fallen_by_year = {}                      # year -> set of person ids investigated
        self.org_inv_rate = np.zeros(p.orgs)
        self.prev_counts = []
        self.prev_patrons_of_fallen = set()

    # ---------- appointments ----------
    def _appoint(self, i, year, faction=None, rng=None, initial=False):
        p = self.p; r = rng or self.rng['turnover']
        if faction is None:
            if year >= CAMPAIGN_START and r.random() < p.core_recruit:
                faction = 0
            else:   # draw faction from current org incumbents (excluding self)
                mates = np.flatnonzero((self.org == self.org[i]) & (self.pid >= 0))
                mates = mates[mates != i]
                faction = int(self.faction[r.choice(mates)]) if len(mates) else 5
        self.pid[i] = self.next_id; self.next_id += 1
        self.faction[i] = faction
        self.theta[i] = r.normal(); self.comp[i] = r.uniform(.4, 1.); self.loyal[i] = r.normal()
        self.entry_year[i] = year; self.E[i] = 0.; self.corrupt[i] = False
        # patron: a higher-rank incumbent, same faction preferred, same org preferred
        cand = np.flatnonzero((self.rank < self.rank[i]) & (self.pid >= 0))
        old_B = self.B[i]
        self.patron[i] = -1; ob = 0.
        if len(cand):
            pref = cand[self.faction[cand] == faction] if faction != 5 else cand
            if len(pref) and r.random() < .8:
                cand = pref
            same_org = cand[self.org[cand] == self.org[i]]
            if len(same_org) and r.random() < .6:
                cand = same_org
            j = int(r.choice(cand))
            if faction != 5 or r.random() < .5:
                self.patron[i] = self.pid[j]
                ob = p.omega * self.B[j]
        if p.obligations:
            self.B[i] = (r.uniform(0, 1) if initial else 0.) + ob + (0. if initial else p.legacy * old_B)
        else:
            self.B[i] = 0.
        self.tie_obs[i] = self.patron[i] >= 0 and r.random() < p.obs_tie
        err = r.random() < p.obs_faction_err
        self.fac_obs[i] = r.integers(0, 6) if err else faction

    def _slot_of(self, pids):
        """Map person ids to current seats (-1 if no longer in office)."""
        order = np.argsort(self.pid); sp = self.pid[order]
        pos = np.searchsorted(sp, pids); pos = np.clip(pos, 0, len(sp) - 1)
        hit = sp[pos] == pids
        return np.where(hit & (pids >= 0), order[pos], -1)

    # ---------- one year ----------
    def step(self, year):
        p = self.p; N = p.n
        R = rent_index(year); opp = R[self.sector] * np.array([1.5, 1.2, 1.0])[self.rank]
        # 1. misconduct choice (shared)
        need = self.B if p.obligations else np.zeros(N)
        z = p.c0 + p.alpha * np.log(opp) + p.kappa * need - self.theta - p.deter * self.org_inv_rate[self.org]
        self.corrupt = self.rng['choice'].random(N) < sig(z / p.tau)
        self.E = .7 * self.E + self.corrupt
        if p.obligations:
            self.B = p.ob_decay * self.B + p.ob_gain * self.corrupt * opp
        # 2. delivery: unmet obligations under rent contraction drain delivery budgets
        shortfall = self.corrupt * np.maximum(0, need - p.pay_share * opp) if p.obligations else np.zeros(N)
        w = np.bincount(self.org, minlength=p.orgs).clip(1)
        comp_o = np.bincount(self.org, self.comp, p.orgs) / w
        drain_o = np.bincount(self.org, shortfall, p.orgs) / w
        shock = self.rng['deliv'].normal(0, p.deliv_noise, p.orgs)
        self.deliv = np.clip(.5 * self.deliv + .5 * (comp_o - p.drain * drain_o) + shock, 0, 1)
        deliv_obs = self.deliv + self.rng['obs'].normal(0, p.obs_deliv_noise, p.orgs)
        # 3. enforcement for this year uses last year's delivery, falls and state
        gap_prev = np.maximum(0, p.deliv_threshold - self.deliv_prev_true) if hasattr(self, 'deliv_prev_true') else np.zeros(p.orgs)
        fail_prev = gap_prev > 0
        recent = self.fallen_by_year.get(year - 1, set()) | self.fallen_by_year.get(year - 2, set())
        last = self.fallen_by_year.get(year - 1, set())
        patron_fell = np.isin(self.patron, list(recent)) if recent else np.zeros(N, bool)
        pslot = self._slot_of(self.patron)
        protected = (pslot >= 0) & (self.rank[np.maximum(pslot, 0)] == 0) & (self.faction[np.maximum(pslot, 0)] == 0)
        # ties: patron, clients, same-org colleagues (any tie, for denunciation)
        n_fallen_tie = np.zeros(N)
        if last:
            fell_org = np.bincount(self.org[self.inv_prev], minlength=p.orgs)
            n_fallen_tie += fell_org[self.org]                                 # org colleagues (incl. predecessor)
            n_fallen_tie += np.isin(self.patron, list(last))                   # own patron fell
            n_fallen_tie += np.isin(self.pid, list(self.prev_patrons_of_fallen))  # a client fell (exposure upward)
        rival = (self.faction >= 1) & (self.faction <= 4)
        core = self.faction == 0
        cons = rival.sum() / self.rival_initial
        temp = np.exp(p.g_trend * max(0, year - CAMPAIGN_START))
        if year < CAMPAIGN_START:
            logw = p.a_c * self.E; g = 1.0; H = p.h_pre
        else:
            H = p.h_target * ramp(year)
            if p.rule == 'null':
                prev0 = getattr(self, 'prev_2012', self.corrupt.mean())
                logw = p.a_c * self.E; g = self.prev_last / max(prev0, 1e-3)
            elif p.rule == 'bus':
                f_ref = getattr(self, 'fail_2012', .1)
                logw = (p.a_c * self.E * (p.tol + (1 - p.tol) * fail_prev[self.org]) + p.a_d * gap_prev[self.org]
                        + p.a_pf * patron_fell - p.a_prot * protected)
                g = (fail_prev.mean() + p.f0) / (f_ref + p.f0)
            elif p.rule == 'paranoid':
                signal = -self.loyal + self.rng['signal'].normal(0, p.sig_noise * temp, N)
                top = self.rank == 0
                logw = p.a_c_weak * self.E + p.a_rank * top * (1 + p.s_succ * succession(year)) + p.a_sig * signal / temp
                g = temp * (1 + p.s_succ * succession(year))
            else:  # stalin
                logw = p.a_f * rival * cons - p.a_core * core + p.a_n * n_fallen_tie
                g = p.f_min + (1 - p.f_min) * cons ** p.k_cons / max(getattr(self, 'cons_2012', 1.), 1e-3) ** p.k_cons
        g = float(np.clip(g, 0, p.g_cap))
        wgt = np.exp(logw - logw.max())
        hazard = np.clip(H * g * wgt / wgt.mean(), 0, .6)
        inv = self.rng['enforce'].random(N) < hazard
        # 4. record (observables use t-1 information only; event is the outcome at t)
        rec = dict(year=year, pid=self.pid.copy(), rank=self.rank.copy(), sector=self.sector.copy(), org=self.org.copy(),
                   fac_obs=self.fac_obs.copy(), tie_obs=self.tie_obs.copy(),
                   patron_fell_obs=(patron_fell & self.tie_obs),
                   protected_obs=(protected & self.tie_obs),
                   n_fallen_coorg=np.bincount(self.org[self.inv_prev], minlength=p.orgs)[self.org].astype(float),
                   deliv_obs_prev=self.deliv_obs_prev[self.org].copy(),
                   rent_prev=rent_index(year - 1)[self.sector],
                   rent_peak_drop=(np.max([rent_index(y) for y in range(2008, max(year, 2009))], axis=0) - rent_index(year - 1))[self.sector],
                   event=inv.copy(),
                   # latent, for diagnostics only (never used by tests.py)
                   _corrupt=self.corrupt.copy(), _E=self.E.copy(), _B=self.B.copy(), _hazard=hazard, _faction=self.faction.copy())
        agg = dict(year=year, events=int(inv.sum()), at_risk=N, prevalence=float(self.corrupt.mean()),
                   fail_share_true=float(fail_prev.mean()), fail_share_obs=float((self.deliv_obs_prev < p.deliv_threshold).mean()),
                   rival_share_obs=float(((self.fac_obs >= 1) & (self.fac_obs <= 4)).mean()), cons_true=float(cons),
                   intensity=float(H * g), temp=float(temp))
        if year == CAMPAIGN_START - 1:
            self.prev_2012 = self.corrupt.mean(); self.fail_2012 = max(fail_prev.mean(), .02); self.cons_2012 = max(cons, 1e-3)
        self.prev_last = self.corrupt.mean()
        # 5. turnover: investigated leave; retirements; vacancies filled
        self.fallen_by_year[year] = set(self.pid[inv].tolist())
        self.prev_patrons_of_fallen = set(self.patron[inv].tolist()) - {-1}
        self.org_inv_rate = np.bincount(self.org[inv], minlength=p.orgs) / w
        retire = (self.rng['turnover'].random(N) < 1 / 12) & ~inv
        for i in np.flatnonzero(inv | retire):
            self._appoint(i, year + 1)
        self.inv_prev = inv
        self.deliv_prev_true = self.deliv.copy(); self.deliv_obs_prev = deliv_obs
        return rec, agg


def simulate(p: Params, seed: int):
    """Returns (records list, aggregate list). Years start..end; years before 2010 are burn-in-like."""
    w = World(p, seed)
    recs, aggs = [], []
    for y in range(p.start, p.end + 1):
        rec, agg = w.step(y)
        recs.append(rec); aggs.append(agg)
    return recs, aggs


def params_dict(p: Params) -> dict:
    return asdict(p)
