"""V13 TOY: adds 'bus_trust'. The leader extends good-faith trust to the replaced cohort. Corruption diverts a
share of each unit's work into hidden defects, which surface by chance and in proportion to their size. When
the diverted share he sees exceeds what he expected, trust falls (more than proportionally if it astounds),
and the eye opens on the failed unit, its system, then everyone, including former officials. CCDI holds a
file on a corrupt act only with probability `know` and can run at most `k_max` of officials a year (more as
distrust rises). Nothing in this rule is dated.

V12 TOY: v11 plus a BACKLOG. Retired officials stay investigable for `lookback` years with their
accumulated exposure; h_former scales their hazard against serving officials.

V11 TOY: v10 with timing measured on SENIOR officials (sim ranks 0-1 ~ centrally managed cadres), and
b_senior = how much of the detection-capacity gain reaches senior ranks (0 = none, 1 = as much as others).

V10 TOY: v9 plus rule 'capacity': purges are routine evidence-based discipline whose DETECTION capacity
rises (2018 National Supervisory Commission, big-data supervision from ~2023, 2024 revised disciplinary
regulation). No political layer and no economic driver. Dates chosen knowing the 2024-25 surge, the same
after-the-fact freedom the fundamentals rules had.

V9 TOY: v8b plus economic fundamentals, leader age, a Mao-style insecurity rule and a shielded bus.

New rules:
  mao          performance insecurity: intensity rises with bad fundamentals, leader age and succession;
               targets are critics (latent candour) and heir-like figures; leader's people are shielded
               until visible as heirs
  bus_shield   owner's bus with: own appointees shielded until visible as heirs, heir threat growing with
               leader age, intensity responding to fundamentals
Fundamentals form was chosen AFTER seeing the 2024-25 surge: calibration, not prediction.

Original v8b docstring follows.
V8b: threat-triggered enforcement (owner's bus, as restated 8 Dec 2026) against rival purge rules.

SYNTHETIC. No agent represents a real official. See DESIGN_v8b.md.

Every year, all rules share:
  * misconduct generation, which rises with rank ("getting on the bus"), plus boom-era obligations;
  * ROUTINE enforcement: evidence-driven discipline at a campaign-ramped intensity (the CCDI baseline).
Rules differ only in the POLITICAL layer: who the centre "opens its eye" on, and how hard.

  null          no political layer
  bus_threat    owner: eye opens on threat = successor salience (CV x visibility x outside talk, or own base)
                + clique threat (size / cohesion / resource base) [+ optional delivery]; the leader's
                own faction is NOT protected; a purged hub can take its clique down
  bus_delivery  v8 prototype: misconduct punished where delivery failed; patron fall exposes clients
  paranoid      Torigian: noisy loyalty signals, rising temperature, top rank before successions
  stalin        rival factions while they remain; own faction protected; denunciation along any tie

The owner's open design questions are SWEPT parameters, not fixed choices:
  Q1 succ_mix   0 = heir threat is the person's own base, 1 = outside talk
  Q2 takedown   probability a purged hub's clique members follow
  Q3 w_size, w_cohesion, w_resource   clique-threat weights
  Q4 g_rank     how fast misconduct rises with rank (the top-rank prevalence is reported)
  Q5 w_deliv    delivery channel inside bus_threat (bus_delivery remains a separate rule)
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import numpy as np
from model import LAND, rent_index, succession, ramp, sig, SECTOR_SHARE, CAMPAIGN_START

RULES_B = ('null', 'bus_threat', 'bus_shield', 'mao', 'bus_delivery', 'paranoid', 'stalin', 'capacity', 'bus_trust')

# Official real GDP growth, %, approximate (NBS; verify before publication). 2026 is an assumption.
GDP = {2001: 8.3, 2002: 9.1, 2003: 10.0, 2004: 10.1, 2005: 11.4, 2006: 12.7, 2007: 14.2, 2008: 9.7, 2009: 9.4,
       2010: 10.6, 2011: 9.6, 2012: 7.9, 2013: 7.8, 2014: 7.4, 2015: 7.0, 2016: 6.8, 2017: 6.9, 2018: 6.7,
       2019: 6.0, 2020: 2.2, 2021: 8.4, 2022: 3.0, 2023: 5.2, 2024: 5.0, 2025: 5.0, 2026: 4.5}


PROMISE = 7.2   # % a year implied by the 18th Congress goal of doubling 2010 GDP by 2020


def stress(year):
    """Fundamentals gap known at the start of `year`: growth shortfall against the promise + land-receipt drop."""
    t = year - 1
    slow = max(0.0, PROMISE - GDP[t]) / 3.0
    peak = max(LAND[y] for y in range(2008, max(t, 2008) + 1))
    return slow + (peak - LAND[max(t, 2008)]) / peak


def age_term(year):
    return max(0, year - 1953 - 60) / 13.0
PROMINENT_SHARE = 0.15          # share of organisations that are high-visibility (capital, Shanghai, flagship ministries)


@dataclass(frozen=True)
class PB:
    rule: str = 'bus_threat'
    n: int = 1500
    orgs: int = 40
    start: int = 2006
    end: int = 2026
    # shared misconduct
    c0: float = -1.2
    alpha: float = 1.0
    g_rank: float = 1.5          # Q4: rank gradient (height 0, .5, 1 for mid, senior, top)
    kappa: float = 0.3
    tau: float = 0.6
    deter: float = 3.0
    ob_decay: float = 0.95
    ob_gain: float = 0.15
    omega: float = 0.5
    legacy: float = 0.4
    pay_share: float = 0.6
    drain: float = 1.0
    deliv_noise: float = 0.06
    deliv_threshold: float = 0.55
    # observation
    obs_deliv_noise: float = 0.05
    # routine enforcement (shared)
    h_routine: float = 0.015
    h_pre: float = 0.006
    # political layer
    pol_rate: float = 0.012      # expected political cases per official-year at intensity 1
    core_recruit: float = 0.45
    # bus_threat
    a_succ: float = 2.0
    succ_mix: float = 0.5        # Q1
    talk_persist: float = 0.6
    talk_feedback: float = 0.3
    s_succ: float = 0.6          # succession amplification (bus_threat and paranoid)
    a_clq: float = 2.0
    w_size: float = 0.5          # Q3
    w_cohesion: float = 0.25
    w_resource: float = 0.25
    takedown: float = 0.3        # Q2
    w_deliv: float = 0.0         # Q5
    # bus_delivery (v8 prototype)
    a_c: float = 1.0
    tol: float = 0.15
    a_d: float = 4.0
    a_pf: float = 1.0
    # paranoid
    g_trend: float = 0.08
    a_rank: float = 1.0
    a_sig: float = 1.0
    sig_noise: float = 0.8
    a_c_weak: float = 0.2
    # stalin
    a_f: float = 2.0
    a_core: float = 1.5
    a_n: float = 0.7
    f_min: float = 0.25
    k_cons: float = 1.5
    g_cap: float = 5.0
    # v10: detection capacity
    b_nsc: float = 0.3
    b_data: float = 0.5
    b_reg: float = 0.3
    b_senior: float = 0.5
    h_former: float = 0.5
    # v13 bus_trust
    know: float = 0.4
    k_max: float = 0.03
    k_surge: float = 0.5
    prior_div: float = 0.03
    div_share: float = 0.2
    lr: float = 0.3
    astound: float = 1.5
    q_reveal: float = 0.3
    a_fail: float = 3.0
    a_chain: float = 1.0
    a_gen: float = 1.0
    lookback: float = 12.0
    # v9: fundamentals, age, critics, shield
    b_f: float = 1.0             # intensity response to fundamentals stress
    b_age: float = 1.0           # growth of replaceability threat with leader age
    a_crit: float = 1.5          # mao: weight on voiced criticism
    a_heir: float = 1.0          # mao: weight on heir salience
    a_shield: float = 1.5        # shield for leader's own people not yet visible as heirs


class WorldB:
    def __init__(self, p: PB, seed: int):
        if p.rule not in RULES_B:
            raise ValueError(p.rule)
        self.p = p
        names = ('init', 'choice', 'deliv', 'enforce', 'turnover', 'obs', 'signal', 'talk', 'former', 'trust')
        self.rng = {k: np.random.default_rng(s) for k, s in zip(names, np.random.SeedSequence(seed).spawn(len(names)))}
        r = self.rng['init']; N = p.n
        self.org_sector = r.choice(4, p.orgs, p=SECTOR_SHARE)
        self.org_prominent = r.random(p.orgs) < PROMINENT_SHARE
        self.org = r.integers(0, p.orgs, N)
        self.rank = r.choice(3, N, p=[.06, .24, .70])
        self.height = (2 - self.rank) / 2.0
        self.sector = self.org_sector[self.org]
        self.next_id = 0
        z = lambda dt=float: np.zeros(N, dt)
        self.pid = np.full(N, -1, np.int64); self.patron = np.full(N, -1, np.int64)
        self.faction = z(np.int8); self.theta = z(); self.comp = z(); self.loyal = z(); self.B = z(); self.E = z()
        self.phd = z(bool); self.age = z(); self.entry_year = z(np.int32); self.seat_start = z(np.int32)
        self.talk = z(); self.corrupt = z(bool); self.candour = z()
        fac0 = r.choice(6, N, p=[.12, .12, .12, .12, .12, .40])
        for i in range(N):
            self._appoint(i, p.start, int(fac0[i]), r, initial=True)
        self.rival_initial = max(1, int(((self.faction >= 1) & (self.faction <= 4)).sum()))
        self.deliv = np.full(p.orgs, .7); self.deliv_prev = self.deliv.copy(); self.deliv_obs_prev = self.deliv.copy()
        self.inv_prev = z(bool); self.org_rate = np.zeros(p.orgs); self.fallen = {}; self.patrons_of_fallen = set()
        self.ref = {}
        self.pool = None
        self.defect = np.zeros(p.orgs); self.belief = p.prior_div; self.distrust = 0.0
        self.revealed = np.zeros(p.orgs, bool); self.file = np.zeros(N)

    def _appoint(self, i, year, faction=None, rng=None, initial=False):
        p = self.p; r = rng or self.rng['turnover']
        if faction is None:
            if year >= CAMPAIGN_START and r.random() < p.core_recruit:
                faction = 0
            else:
                mates = np.flatnonzero((self.org == self.org[i]) & (self.pid >= 0)); mates = mates[mates != i]
                faction = int(self.faction[r.choice(mates)]) if len(mates) else 5
        old_B = self.B[i]
        self.pid[i] = self.next_id; self.next_id += 1; self.faction[i] = faction
        self.theta[i] = r.normal(); self.comp[i] = r.uniform(.4, 1.); self.loyal[i] = r.normal()
        self.phd[i] = r.random() < .2 + .2 * self.comp[i]          # education correlates with competence
        lo, hi = [(40, 52), (47, 57), (54, 62)][2 - self.rank[i]]
        self.age[i] = r.uniform(lo, hi) if not initial else r.uniform(lo, hi + 3)
        self.entry_year[i] = year if not initial else year - int(r.integers(0, 15))
        self.seat_start[i] = year if not initial else year - int(r.integers(0, 8))
        if hasattr(self, 'file'): self.file[i] = 0.
        self.E[i] = 0.; self.corrupt[i] = False; self.talk[i] = 0.
        self.candour[i] = r.normal() + 0.5 * (self.comp[i] - .7) / .17
        cand = np.flatnonzero((self.rank < self.rank[i]) & (self.pid >= 0))
        self.patron[i] = -1; ob = 0.
        if len(cand):
            pref = cand[self.faction[cand] == faction] if faction != 5 else cand
            if len(pref) and r.random() < .8: cand = pref
            so = cand[self.org[cand] == self.org[i]]
            if len(so) and r.random() < .6: cand = so
            j = int(r.choice(cand))
            if faction != 5 or r.random() < .5:
                self.patron[i] = self.pid[j]; ob = p.omega * self.B[j]
        self.B[i] = (r.uniform(0, 1) if initial else 0.) + ob + (0. if initial else p.legacy * old_B)

    def _slot(self, pids):
        o = np.argsort(self.pid); sp = self.pid[o]; pos = np.clip(np.searchsorted(sp, pids), 0, len(sp) - 1)
        return np.where((sp[pos] == pids) & (pids >= 0), o[pos], -1)

    def _roots(self):
        slot = self._slot(self.patron); root = np.arange(self.p.n)
        for _ in range(4):
            nxt = slot[root]; root = np.where(nxt >= 0, nxt, root)
        return root

    def _former(self, year, g, clq, root, gap, fell_org_org, served_logw, served_pol):
        """Investigations of former (retired) officials. Each rule uses its own logic and its own timing;
        no new dated shock is added. Weights are scaled against serving officials, times h_former."""
        p = self.p; q = self.pool
        if q is None or not len(q['pid']):
            return None
        q = {k: v[year - q['exit_year'] <= p.lookback] for k, v in q.items()}
        n = len(q['pid']); r = self.rng['former']
        Hr = p.h_pre if year < CAMPAIGN_START else p.h_routine * (0.3 + 0.7 * ramp(year))
        Hr = np.full(n, Hr)
        if p.rule == 'capacity' and year >= CAMPAIGN_START:
            gain = p.b_nsc * (year >= 2018) + p.b_data * float(sig((year - 2023.5) / 0.8)) + p.b_reg * (year >= 2024)
            Hr = Hr * (1 + gain * np.where(q['rank'] <= 1, p.b_senior, 1.0))
        h_rout = np.clip(p.h_former * Hr * np.exp(p.a_c * q['E']) / np.exp(p.a_c * self.E).mean(), 0, .5)
        h_pol = np.zeros(n)
        rival = (q['faction'] >= 1) & (q['faction'] <= 4); core = q['faction'] == 0
        recent = self.fallen.get(year - 1, set()) | self.fallen.get(year - 2, set())
        patron_fell = np.isin(q['patron'], list(recent)) if recent else np.zeros(n, bool)
        if served_logw is not None:
            F = stress(year); temp = np.exp(p.g_trend * max(0, year - CAMPAIGN_START))
            slot = self._slot(q['patron'])
            if p.rule in ('bus_threat', 'bus_shield'):
                s = np.maximum(slot, 0); size = np.bincount(root, minlength=p.n)
                cq = np.where(slot >= 0, clq[root[s]] * (size[root[s]] >= 3), 0.0)
                logw = p.a_clq * cq + p.w_deliv * 4 * gap[q['org']] - (p.a_shield * core if p.rule == 'bus_shield' else 0.0)
            elif p.rule == 'bus_trust':
                sec_fail = np.isin(q['sector'], np.unique(self.org_sector[self.revealed]))
                trusted = (q['entry_year'] >= CAMPAIGN_START) * max(0.0, 1 - self.distrust)
                logw = p.a_fail * self.revealed[q['org']] + p.a_chain * sec_fail * min(1.0, self.distrust) - p.a_shield * trusted
            elif p.rule == 'mao':
                logw = p.a_crit * q['candour'] * (0.5 + F + 2 * gap[q['org']]) - p.a_shield * core
            elif p.rule == 'bus_delivery':
                fail = gap[q['org']] > 0
                logw = p.a_c * q['E'] * (p.tol + (1 - p.tol) * fail) + p.a_d * gap[q['org']] + p.a_pf * patron_fell
            elif p.rule == 'paranoid':
                sigl = -q['loyal'] + r.normal(0, p.sig_noise * temp, n)
                logw = p.a_c_weak * q['E'] + p.a_rank * (q['rank'] == 0) * (1 + p.s_succ * succession(year)) + p.a_sig * sigl / temp
            else:  # stalin
                cons = ((self.faction >= 1) & (self.faction <= 4)).sum() / self.rival_initial
                logw = p.a_f * rival * cons - p.a_core * core + p.a_n * np.log1p(fell_org_org[q['org']] + patron_fell)
            m = served_logw.max()
            h_pol = np.clip(p.h_former * p.pol_rate * g * np.exp(logw - m) / np.exp(served_logw - m).mean(), 0, .6)
        pol = r.random(n) < h_pol
        if p.rule in ('bus_threat', 'bus_shield') and served_pol.any() and p.takedown > 0:
            pol |= np.isin(q['patron'], self.pid[served_pol]) & (r.random(n) < p.takedown)
        inv = pol | (r.random(n) < h_rout)
        if p.rule == 'bus_trust':
            usable = (q['file'] > 0) | self.revealed[q['org']]
            inv &= usable; pol &= usable
        q['_inv'] = inv; q['_pol'] = pol
        return q

    def cv_score(self):
        """Observable-type CV strength: education, prominent post, rank, youth for rank."""
        young = -(self.age - np.array([46, 52, 58])[2 - self.rank]) / 5
        return self.phd * 1.0 + self.org_prominent[self.org] * 1.0 + self.comp + 0.5 * young

    def step(self, year):
        p = self.p; N = p.n
        R = rent_index(year); opp = R[self.sector] * np.array([1.5, 1.2, 1.0])[self.rank]
        # --- shared misconduct (rises with rank) ---
        z = p.c0 + p.alpha * np.log(opp) + p.g_rank * self.height + p.kappa * self.B - self.theta - p.deter * self.org_rate[self.org]
        self.corrupt = self.rng['choice'].random(N) < sig(z / p.tau)
        self.E = .7 * self.E + self.corrupt
        self.B = p.ob_decay * self.B + p.ob_gain * self.corrupt * opp
        short = self.corrupt * np.maximum(0, self.B - p.pay_share * opp)
        w = np.bincount(self.org, minlength=p.orgs).clip(1)
        self.deliv = np.clip(.5 * self.deliv + .5 * (np.bincount(self.org, self.comp, p.orgs) / w - p.drain * np.bincount(self.org, short, p.orgs) / w)
                             + self.rng['deliv'].normal(0, p.deliv_noise, p.orgs), 0, 1)
        deliv_obs = self.deliv + self.rng['obs'].normal(0, p.obs_deliv_noise, p.orgs)
        gap = np.maximum(0, p.deliv_threshold - self.deliv_prev)                 # last year's delivery
        # --- threat quantities (t-1 information) ---
        cv = self.cv_score(); vis = self.org_prominent[self.org] + (self.rank == 0)
        top2 = self.rank <= 1
        cvz = (cv - cv[top2].mean()) / (cv[top2].std() + 1e-9)
        noise = self.rng['talk'].normal(0, .3, N)
        self.talk = p.talk_persist * self.talk + (1 - p.talk_persist) * (np.maximum(cvz, 0) * vis * (1 + p.s_succ * succession(year)) + noise) \
            + p.talk_feedback * (self.talk > np.quantile(self.talk, .95)) * .1
        root = self._roots(); size = np.bincount(root, minlength=N).astype(float)
        base = np.log1p(size[np.arange(N)] * (root == np.arange(N)) + 0.0)          # own base if hub
        succ_threat = top2 * (p.succ_mix * self.talk + (1 - p.succ_mix) * base) * (1 + p.s_succ * succession(year))
        same_org = np.bincount(root, weights=(self.org == self.org[root]).astype(float), minlength=N) / np.maximum(size, 1)
        resource = np.bincount(root, weights=(np.isin(self.sector, [0, 2]) | self.org_prominent[self.org]).astype(float), minlength=N) / np.maximum(size, 1)
        clq = p.w_size * size / size.max() + p.w_cohesion * same_org + p.w_resource * resource
        clq_member = clq[root] * (size[root] >= 3)
        recent = self.fallen.get(year - 1, set()) | self.fallen.get(year - 2, set())
        patron_fell = np.isin(self.patron, list(recent)) if recent else np.zeros(N, bool)
        fell_org = np.bincount(self.org[self.inv_prev], minlength=p.orgs)[self.org]
        ties = fell_org + (np.isin(self.patron, list(self.fallen.get(year - 1, set()))) if self.fallen.get(year - 1) else 0) \
            + (np.isin(self.pid, list(self.patrons_of_fallen)) if self.patrons_of_fallen else 0)
        rival = (self.faction >= 1) & (self.faction <= 4); core = self.faction == 0
        cons = rival.sum() / self.rival_initial
        temp = np.exp(p.g_trend * max(0, year - CAMPAIGN_START))
        if p.rule == 'bus_trust':
            rt = self.rng['trust']
            self.file += self.corrupt & (rt.random(N) < p.know)
            div_o = p.div_share * np.bincount(self.org, self.corrupt.astype(float), p.orgs) / w
            self.defect = 0.85 * self.defect + div_o
            self.revealed = np.zeros(p.orgs, bool)
            if year >= CAMPAIGN_START:
                self.revealed = rt.random(p.orgs) < np.minimum(1, p.q_reveal * self.defect ** 2 / 4)
                if self.revealed.any():
                    seen = float(np.mean(0.15 * self.defect[self.revealed]))       # diverted share visible in the failed work
                    x = max(0.0, seen - p.prior_div) / p.prior_div           # how far it exceeds what he expected
                    self.distrust = float(min(5.0, self.distrust + p.lr * x ** p.astound * 0.5))   # cumulative
                    self.defect[self.revealed] = 0.0
        # --- routine enforcement (shared) ---
        Hr = p.h_pre if year < CAMPAIGN_START else p.h_routine * (0.3 + 0.7 * ramp(year))
        if p.rule == 'capacity' and year >= CAMPAIGN_START:
            Hr = Hr * np.where(self.rank <= 1, p.b_senior, 1.0) * (p.b_nsc * (year >= 2018) + p.b_data * float(sig((year - 2023.5) / 0.8)) + p.b_reg * (year >= 2024)) + Hr  #  * (year >= 2018) + p.b_data * float(sig((year - 2023.5) / 0.8)) + p.b_reg * (year >= 2024)
        wr = np.exp(p.a_c * self.E - (p.a_c * self.E).max())
        h_routine = np.clip(Hr * wr / wr.mean(), 0, .5)
        # --- political layer ---
        h_pol = np.zeros(N); logw = None; g = 0.
        if year >= CAMPAIGN_START and p.rule not in ('null', 'capacity'):
            F = stress(year); A = age_term(year)
            visible_heir = top2 & (self.talk > np.quantile(self.talk[top2], .9))
            shield = core & ~visible_heir
            if p.rule == 'bus_trust':
                sec_fail = np.isin(self.sector, np.unique(self.org_sector[self.revealed]))
                trusted = (self.entry_year >= CAMPAIGN_START) * max(0.0, 1 - self.distrust)
                logw = (p.a_fail * self.revealed[self.org] + p.a_chain * sec_fail * min(1.0, self.distrust)
                        + p.a_succ * succ_threat / max(succ_threat.max(), 1e-9) - p.a_shield * trusted)
                g = self.distrust * (1 + p.a_gen) + float(self.revealed.mean()) * 5
            elif p.rule == 'mao':
                critic = self.candour * (0.5 + F + 2 * gap[self.org])
                logw = p.a_crit * critic + p.a_heir * succ_threat * (0.5 + A) - p.a_shield * shield
                g = (1 + p.b_f * F) * (1 + p.b_age * A) * (1 + p.s_succ * succession(year))
            elif p.rule == 'bus_shield':
                logw = p.a_succ * succ_threat * (1 + p.b_age * A) + p.a_clq * clq_member + p.w_deliv * 4 * gap[self.org] - p.a_shield * shield
                thr = float(np.mean(np.sort(succ_threat + clq_member)[-max(1, N // 50):]))
                g = (1 + p.s_succ * succession(year)) * (1 + p.b_f * F) * thr / max(self.ref.get('thr', thr), 1e-6)
            elif p.rule == 'bus_threat':
                logw = p.a_succ * succ_threat + p.a_clq * clq_member + p.w_deliv * 4 * gap[self.org]
                thr = float(np.mean(np.sort(succ_threat + clq_member)[-max(1, N // 50):]))
                g = (1 + p.s_succ * succession(year)) * thr / max(self.ref.get('thr', thr), 1e-6)
            elif p.rule == 'bus_delivery':
                fail = gap > 0
                logw = p.a_c * self.E * (p.tol + (1 - p.tol) * fail[self.org]) + p.a_d * gap[self.org] + p.a_pf * patron_fell
                g = (fail.mean() + .05) / (self.ref.get('fail', .1) + .05)
            elif p.rule == 'paranoid':
                sigl = -self.loyal + self.rng['signal'].normal(0, p.sig_noise * temp, N)
                logw = p.a_c_weak * self.E + p.a_rank * (self.rank == 0) * (1 + p.s_succ * succession(year)) + p.a_sig * sigl / temp
                g = temp * (1 + p.s_succ * succession(year))
            else:
                logw = p.a_f * rival * cons - p.a_core * core + p.a_n * np.log1p(ties)
                g = p.f_min + (1 - p.f_min) * (cons / max(self.ref.get('cons', 1.), 1e-6)) ** p.k_cons
            g = float(np.clip(g, 0, p.g_cap)) * ramp(year)
            ww = np.exp(logw - logw.max())
            h_pol = np.clip(p.pol_rate * g * ww / ww.mean(), 0, .6)
        u = self.rng['enforce'].random(N)
        pol = u < h_pol
        # clique takedown (bus_threat): members of a purged hub's clique follow
        if p.rule in ('bus_threat', 'bus_shield') and pol.any() and p.takedown > 0:
            hubs = np.unique(root[pol]); member = np.isin(root, hubs) & ~pol
            follow = member & (self.rng['enforce'].random(N) < p.takedown * clq[root] / max(clq.max(), 1e-9))
            pol |= follow
        inv = pol | (self.rng['enforce'].random(N) < h_routine)
        if p.rule == 'bus_trust':
            usable = (self.file > 0) | self.revealed[self.org]        # a case needs a file, or an audit of failed work
            inv &= usable; pol &= usable
        rec = dict(year=year, pid=self.pid.copy(), rank=self.rank.copy(), org=self.org.copy(), sector=self.sector.copy(),
                   event=inv.copy(), political=pol.copy(), phd=self.phd.copy(), prominent=self.org_prominent[self.org].copy(),
                   cv=cv.copy(), post2012=(self.entry_year >= CAMPAIGN_START), months_in_seat=12 * (year - self.seat_start) + 6,
                   fell_org_prev=fell_org.astype(float), appointed_this_year=(self.seat_start == year),
                   _corrupt=self.corrupt.copy(), _faction=self.faction.copy())
        agg = dict(year=year, events=int(inv.sum()), senior=int((inv & (self.rank <= 1)).sum()), political=int(pol.sum()), top_prev=float(self.corrupt[self.rank == 0].mean()),
                   prev=float(self.corrupt.mean()), g=g)
        served_logw = logw if (year >= CAMPAIGN_START and p.rule not in ('null', 'capacity')) else None
        fo = self._former(year, g, clq, root, gap, np.bincount(self.org[self.inv_prev], minlength=p.orgs), served_logw, pol)
        former_ids = set()
        if p.rule == 'bus_trust':
            slots = int(p.k_max * N * (1 + p.k_surge * min(self.distrust, 3.0)))
            nf_inv = int(fo['_inv'].sum()) if fo is not None else 0
            total = int(inv.sum()) + nf_inv
            if total > slots:                                          # manpower limit
                keep = slots / total; rt = self.rng['trust']
                inv &= rt.random(N) < keep; pol &= inv
                if fo is not None:
                    fo['_inv'] &= rt.random(len(fo['_inv'])) < keep; fo['_pol'] &= fo['_inv']
            rec['event'] = inv.copy(); rec['political'] = pol.copy()
            agg.update(events=int(inv.sum()), political=int(pol.sum()), senior=int((inv & (self.rank <= 1)).sum()))
        agg['distrust'] = self.distrust
        if fo is not None:
            fi = fo['_inv']; nf = len(fi); former_ids = set(fo['pid'][fi].tolist())
            former_patrons = set(fo['patron'][fi].tolist()) - {-1}
            add = dict(pid=fo['pid'], rank=fo['rank'], org=fo['org'], sector=fo['sector'], event=fi, political=fo['_pol'],
                       phd=fo['phd'], prominent=self.org_prominent[fo['org']], cv=fo['cv'], post2012=fo['entry_year'] >= CAMPAIGN_START,
                       months_in_seat=12 * (year - fo['seat_start']) + 6,
                       fell_org_prev=np.bincount(self.org[self.inv_prev], minlength=p.orgs)[fo['org']].astype(float),
                       appointed_this_year=np.zeros(nf, bool), _corrupt=fo['E'] > 0, _faction=fo['faction'])
            for k, v in add.items():
                rec[k] = np.concatenate([rec[k], v])
            agg['events'] += int(fi.sum()); agg['political'] += int(fo['_pol'].sum())
            agg['senior'] += int((fi & (fo['rank'] <= 1)).sum()); agg['former'] = int(fi.sum())
            self.pool = {k: v[~fi] for k, v in fo.items() if not k.startswith('_')}
        else:
            former_patrons = set()
        if year == CAMPAIGN_START - 1:
            self.ref = dict(thr=float(np.mean(np.sort(succ_threat + clq_member)[-max(1, N // 50):])) or 1.,
                            fail=max(float((gap > 0).mean()), .02), cons=max(cons, 1e-3))
        # --- turnover ---
        self.fallen[year] = set(self.pid[inv].tolist()); self.patrons_of_fallen = set(self.patron[inv].tolist()) - {-1}
        self.fallen[year] |= former_ids; self.patrons_of_fallen |= former_patrons
        self.org_rate = np.bincount(self.org[inv], minlength=p.orgs) / w
        self.age += 1
        retire = ((self.age >= 65) | (self.rng['turnover'].random(N) < 1 / 20)) & ~inv
        if retire.any():
            new = dict(pid=self.pid, rank=self.rank, org=self.org, sector=self.sector, faction=self.faction, patron=self.patron,
                       E=self.E, loyal=self.loyal, candour=self.candour, phd=self.phd, cv=cv, entry_year=self.entry_year,
                       seat_start=self.seat_start, exit_year=np.full(N, year), file=self.file)
            new = {k: v[retire].copy() for k, v in new.items()}
            self.pool = new if self.pool is None else {k: np.concatenate([self.pool[k], new[k]]) for k in new}
        for i in np.flatnonzero(inv | retire):
            self._appoint(i, year + 1)
        self.inv_prev = inv; self.deliv_prev = self.deliv.copy(); self.deliv_obs_prev = deliv_obs
        return rec, agg


def simulate_b(p: PB, seed: int):
    w = WorldB(p, seed); recs, aggs = [], []
    for y in range(p.start, p.end + 1):
        r, a = w.step(y); recs.append(r); aggs.append(a)
    return recs, aggs


# ---------------- summary statistics (observable; mirror real_targets.py) ----------------
STATS = ('xi_ratio', 'phd_ratio', 'months_median', 'neigh_ratio', 'seq_rr', 'rank_gradient', 'senior_growth', 'senior_surge')


def summarize(recs, aggs) -> dict:
    by = {r['year']: r for r in recs}; ev = {a['year']: a['events'] for a in aggs}
    out = {}
    snap = [by[y] for y in (2025, 2026)]
    inv = np.concatenate([r['event'] for r in snap]); post = np.concatenate([r['post2012'] for r in snap])
    phd = np.concatenate([r['phd'] for r in snap]); rank = np.concatenate([r['rank'] for r in snap])
    out['xi_ratio'] = rate(inv, post) / max(rate(inv, ~post), 1e-9)
    out['phd_ratio'] = rate(phd, inv) / max(rate(phd, ~inv), 1e-9)                 # PhD share, investigated vs not
    out['months_median'] = float(np.median(np.concatenate([r['months_in_seat'][r['event']] for r in snap])))
    # co-org neighbour share among investigated vs non-investigated, 2025-26 (on-stage = event or appointment)
    num = []; den = []
    for r in snap:
        on = r['event'] | r['appointed_this_year']
        cnt = np.bincount(r['org'], weights=r['event'].astype(float), minlength=r['org'].max() + 1)
        size = np.bincount(r['org'], minlength=r['org'].max() + 1)
        share = (cnt[r['org']] - r['event']) / np.maximum(size[r['org']] - 1, 1)
        num.append(share[r['event']]); den.append(share[on & ~r['event']])
    out['neigh_ratio'] = float(np.mean(np.concatenate(num)) / max(np.mean(np.concatenate(den)), 1e-9))
    r26 = by[2026]; exposed = r26['fell_org_prev'] > 0
    out['seq_rr'] = rate(r26['event'], exposed) / max(rate(r26['event'], ~exposed), 1e-9)
    on = (np.concatenate([r['event'] | r['appointed_this_year'] for r in snap]))
    out['rank_gradient'] = rate(inv[on], rank[on] <= 1) / max(rate(inv[on], rank[on] == 2), 1e-9)
    sn = {a['year']: a['senior'] for a in aggs}
    out['senior_growth'] = sn[2025] / max(sn[2019], 1)
    out['senior_surge'] = (sn[2024] + sn[2025]) / max(sn[2021] + sn[2023], 1)
    out['top_prevalence'] = float(np.mean([a['top_prev'] for a in aggs if a['year'] >= 2020]))   # latent, reported only
    out['political_share'] = sum(a['political'] for a in aggs if a['year'] >= 2013) / max(1, sum(a['events'] for a in aggs if a['year'] >= 2013))
    return out


def rate(x, mask):
    return float(x[mask].mean()) if mask.any() else np.nan
