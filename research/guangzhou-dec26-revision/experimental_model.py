#!/usr/bin/env python3
"""Illustrative Guangzhou education model.

TOP_TEACH and PEER are cumulative two-stage top-band premiums, applied at half
their value per stage. BAN_GRAD controls a hypothesized wealth gradient in
effective tutoring restrictions. Alternative-route bonuses are mutually exclusive.
Each stage draws from its own SeedSequence child, so paired runs on one seed
share the same draws even when a switch skips or resizes a step.
See ASSUMPTIONS.md for evidence, units, and limitations.
"""
import numpy as np

P = dict(n=60_000, seed=0, TAL_WEALTH=0.10, SEG=0.6, HOME=0.15,
         N_JUNIOR=300, JR_CLASSES=6, TEACH_SD=0.20, TEACH_ZONE=0.10,
         ACAD=0.65, ELITE=0.10, ZHIBIAO=0.5, N_HS=60, HS_CLASS=50,
         SCHOOL_VA=0.10, TOP_BAND=1 / 8, TOP_TEACH=0.15, PEER=0.29, HS_TEACH_SD=0.20,
         GROW=0.5, DECAY=0.5, REBAND=True, NOISE=0.35,
         # stylized hukou and cost inputs; see ASSUMPTIONS.md
         NONHUKOU=0.20,     # share of cohort without local hukou (assumption; author saw 10-20% non-locals in an elite school)
         NH_WEALTH=-0.3,    # mean log-wealth shift of non-hukou families (assumption)
         MINBAN_PEN=0.15,   # junior teacher-quality penalty in minban / purchased places (assumed penalty)
         QUOTA=0.15,        # max share of PUBLIC academic seats for non-hukou [D 8-15% core, 8-18% outer; 8-20% from 2027]
         PRIVATE_COST=75_000, AFFORD=0.40, MED_INCOME=200_000,
         N_PRIV=12, ZB_FLOOR=0.30,
         # tutoring and alternative-route assumptions
         PRE_SHARE=0.4,    # share of families buying pre-gate tutoring with no ban (wealth-weighted)
         BAN_RED=0.4,      # central effective reduction in pre-gate tutoring
         BAN_GRAD=0.5,     # assumed wealth gradient in the effective reduction
         PRE_EFF=0.075,    # skill gain (SD) for a pre-gate tutoring taker
         REBAND_PERF=0.3,  # weight on current rank in the senior-2 composite ranking
         BOARD=True,       # boarding: term tutoring only at weekends; False = day schools, evenings open
         TERM_SHARE=0.10,  # share of academic pupils tutoring in term when boarding (both tails); x3 when not boarding
         HOL_SHARE=0.40,   # share of academic pupils tutoring in holidays (both tails, wealth-weighted)
         POST_EFF=0.05,    # gaokao gain (SD) for a term or holiday tutoring taker (each)
         FT_SHARE=0.03,    # share of cohort in full-time institution study (keeps school place) [practitioner check; assumption]
         FT_COST=140_000,  # yuan/yr, small class [assumption: 60-80k/semester]; one-to-one ~1.2m/yr
         FT_EFF=0.0,
         INSURE=1.0,       # take-up rises with (family wealth rank - child's skill rank): fear of falling below the family
         RHO_DEMAND=0.5,   # take-up rises with classmates' take-up (peer escalation of demand)
         ART_SHARE=0.04,   # share of cohort on the art-exam route (wealth-weighted, weaker academically)
         ART_BONUS=0.8,    # SD by which the art route lowers the academic score needed for the same university
         HK_SHARE=0.01,    # share of cohort sitting as Hong Kong/Macau/Taiwan residents (wealth top 30%)
         HK_BONUS=1.0,
         # stylised Hong Kong regime levers (0 in Guangzhou scenarios)
         ELITE_BUY=0.0,    # share of elite seats obtained by paying (fee-paying direct-subsidy schools), by wealth among academic pupils
         ZONE_ADMIT=0.0,    # weight of neighbourhood (school net) in elite admission ranking, SD per SD
         # minimal non-cognitive extension (inert while N_WEIGHT = 0; swept in cn_extension.py)
         CN_CORR=0.25,      # correlation of cognitive (C = tal) and non-cognitive (N) skill
         N_WEALTH=0.15,     # correlation of N with log wealth
         N_WEIGHT=0.0,      # senior-high learning gain per SD of N
         # real school structure (see calibrated.py); None keeps the stylised 60 + 12 schools
         SCHOOLS=None,      # dict of arrays: plan, beds, cutoff, private
         COHORT=151_000,    # zhongkao candidates, 2026
         ACAD_PLAN=101_720, # reported academic-track places, used to rescale school plans
         # policy controls (dr_experiment.py); defaults leave results unchanged
         BLOCK_ABOVE=None,  # local wealth quantile at or above which families buy no tutoring (rank_bands.py)
         EFF_SLOPE=0.0,     # tutoring-effect multiplier 1 + EFF_SLOPE*(2*wealth rank - 1); >0 favours richer pupils
         BAN_TARGET=None,   # target cut in expected pre-gate take-up; solves the multiplier for each gradient
         POST_RED_TERM=0.0, # proportional cut in term-time take-up probability
         POST_RED_HOL=0.0,  # proportional cut in holiday take-up probability
         BED_SCALE=1.0,     # multiplies each school's boarding rate (eras.py)
         PRIV_FILL=0.8,     # share of private places filled (2025 completion reported 60.4%)
         # Revision 1.6: family input during senior high (0 reproduces Revision 1.4 exactly)
         HOME_HS=0.0,       # share of the faded home advantage that continuing family input restores (day pupils)
         BOARD_HOME=0.25,   # boarders' continuing home input as a fraction of day pupils'
         BOARD_SHARE=0.846, # share of academic pupils boarding; 2026 public inventory beds / plan
         # Revision 1.7 extensions (defaults reproduce Revision 1.6 exactly)
         DECAY_HOME=None,   # fade of the home part of the head start in senior 1; None = DECAY
         NH_TALENT=True,    # True: talent uses log wealth incl. the NH_WEALTH shift; False: talent ignores the shift
         TUT_TAL_SLOPE=0.0, # tutoring-effect multiplier 1 + slope*(2*talent rank - 1); >0 favours abler pupils
         # Revision 2.2 extensions (defaults reproduce Revision 1.7 exactly)
         TUT_STD=False,     # True: PRE_EFF is in SD of zhongkao score zk, POST_EFF and FT_EFF in SD of gaokao score gk among
                            #   academic pupils, each measured in the no-tutoring version of the same cohort
         REASSIGN_CLASS=None, TEACHER_PERSIST=None, # Revision 1.5 switches; None = follow REBAND (see REASSIGNMENT_SWITCHES.md)
         # Revision 2.3 extensions (defaults reproduce Revision 2.2 exactly)
         BOARD_LINK=False,  # True (SCHOOLS None): term-tutoring demand follows each pupil's boarder flag (boarder_hs): x1 boarders, x3 day pupils
         ROUTE_STD=False,   # True: ART_BONUS and HK_BONUS are in gaokao-SD units (multiplied by sd_gk0, the SD used for post-gate tutoring)
         DYN_COMP=0.0,      # self-productivity, w in [0,1]: senior-high growth = GROW*((1-w)*tal + w*z15), z15 = skill at 15 standardized to tal's mean and SD
         # Revision 2.4 full-run extensions (defaults reproduce Revision 2.3 exactly; none of them draws random numbers)
         TUT_FLOOR=None,    # minimum tutoring-effect multiplier: no tutored pupil gets less than TUT_FLOOR x the standard gain
         BOARD_TAL=0.0,     # extra senior-1 gain for academic boarders: BOARD_TAL*(2*talent rank - 1)
         COMP_INV=0.0,      # dynamic complementarity: senior-2 school inputs and post-gate tutoring scaled by 1 + COMP_INV*clip(z, -2, 2), z = standardized skill at 15 among academic pupils
                            #   (distinct from DYN_COMP, which is self-productivity: skill at 15 feeding its own growth)
         # Revision 2.4 spec switches (Trey's spec, bridge d77ea0c6; defaults reproduce Revision 2.3 exactly; none draws random numbers)
         QF_CUT=None,       # quality floor (Loyalka & Zakharov 2016): post-gate term/holiday tutoring gives NO BENEFIT (harm kept) to pupils whose
         QF_BASIS='wealth', #   quality index (wealth rank 'wealth' = spend/tier proxy, or talent rank 'talent' = low achievers) is below QF_CUT
         BOARD_LAG=0.0,     # lagged boarding x ability (Behaghel et al. 2017): senior-2/3 gain for academic boarders,
                            #   BOARD_LAG * max(0, 2*talent rank - 1) * (1 - wealth rank); nothing in senior 1, no loss for weaker pupils
         # Revision 2.5 switches (defaults reproduce Revision 2.4 exactly; none draws random numbers)
         INC_SIGMA=0.7,     # log-income spread: income = MED_INCOME * exp(INC_SIGMA * logw); 0.7 = Revision 2.4. Official Guangzhou data imply ~0.53
                            #   (range 0.48-0.58) with MED_INCOME ~163,000 (research/guangzhou-income/MODEL_CHECK.md)
         KG_SHARE=0.0874,   # share of families (top of wealth rank) buying a premium kindergarten; non-inclusive kindergartens held 8.74% of Guangzhou
                            #   children in 2025 (Guangzhou Education Bureau; verify before citing). Inert while KG_EFF = 0
         KG_EFF=0.0,        # early advantage still present at 15 for premium-kindergarten pupils, SD of skill. Literature: ~0 by Grade 2 (Shanghai/Guizhou),
                            #   0-0.05 SD at ages 12-18 (assumed schedule, not measured). Enters the head start (fades at DECAY; feeds DYN_COMP via skill at 15)
         KG_ACC_SHARE=0.0,  # share of families (bottom of wealth rank) without a quality preschool
         KG_ACC_GAP=0.0,    # SD of skill at 15 those families lose relative to a competent ordinary kindergarten (poor-child channel; Open guess)
         PRE_SLOPE=1.0,     # Revision 2.6: wealth slope of pre-gate demand; 1.0 = Revision 2.5 (demand proportional to 2*wealth rank)
         # Revision 2.7 switches (defaults reproduce Revision 2.6 exactly; none draws random numbers)
         BOARD_FADE=False,  # True: a boarder's home head start fades at least as fast as school/tutoring gains, max(DECAY_HOME, DECAY),
                            #   because boarders live at school Sunday evening to Friday (Trey, fieldwork, 4 Dec 2026)
         COMP_EFF=0.0,      # compensating channel after 15 (striver effort, school or teacher support): senior-high gain of
                            #   COMP_EFF * (1 - wealth rank) SD for academic pupils; favours poorer pupils at equal score and ability. Open guess
         BOARD_PEER=0.0,    # boarders' top-band peer premium is multiplied by (1 + BOARD_PEER): living at school means more time with peers
                            #   (Trey, fieldwork, 4 Dec 2026). Applies to rich and poor boarders alike. Open guess
         )


def run(**kw):
    p = {**P, **kw}; n = p['n']
    # The first seven children are the model stages; the eighth serves the C/N extension.
    (rng_pop, rng_jr, rng_zk, rng_hs1, rng_hs2, rng_post, rng_gk,
     rng_cn) = [np.random.default_rng(s) for s in np.random.SeedSequence(p['seed']).spawn(8)]
    J = p['N_JUNIOR']
    zone_j = rng_pop.normal(size=J)                               # neighbourhood wealth of each junior school zone
    jr = rng_pop.integers(0, J, n)
    hukou = rng_pop.random(n) >= p['NONHUKOU']
    logw = p['SEG'] * zone_j[jr] + np.sqrt(1 - p['SEG'] ** 2) * rng_pop.normal(size=n) + p['NH_WEALTH'] * (~hukou)
    income = p['MED_INCOME'] * np.exp(p['INC_SIGMA'] * logw)
    a = p['TAL_WEALTH']; e_tal = rng_pop.normal(size=n)
    logw_t = logw if p['NH_TALENT'] else logw - p['NH_WEALTH'] * (~hukou)
    tal = a * logw_t + np.sqrt(1 - a ** 2) * e_tal
    tr = (np.argsort(np.argsort(tal)) + .5) / n                    # starting-ability rank
    mult_tal = 1.0 + p['TUT_TAL_SLOPE'] * (2.0 * tr - 1.0)
    # N shares the C residual so that corr(C, N) and corr(N, log wealth) match their targets (unit-variance wealth).
    b = p['N_WEALTH']; load = (p['CN_CORR'] - a * b) / np.sqrt(1 - a ** 2)
    free = 1 - b ** 2 - load ** 2
    assert free > 0, 'CN_CORR, N_WEALTH and TAL_WEALTH are jointly infeasible'
    ncog = b * logw + load * e_tal + np.sqrt(free) * rng_cn.normal(size=n)
    # junior teachers: each junior school has JR_CLASSES teachers; quality = zone gradient + noise
    tq_j = p['TEACH_ZONE'] * zone_j[:, None] + p['TEACH_SD'] * rng_jr.normal(size=(J, p['JR_CLASSES']))
    jcls = rng_jr.integers(0, p['JR_CLASSES'], n)                    # random assignment within junior school (balanced classes rule)
    jteach = np.where(hukou, tq_j[jr, jcls], -p['MINBAN_PEN'] + p['TEACH_SD'] * rng_jr.normal(size=n))
    if p.get('migrant_arm', False):
        operator_key, eligibility_key = np.random.default_rng(
            np.random.SeedSequence([p['seed'], 917603])).random((2,n))
        in_public_junior = (~hukou) & (operator_key < p['public_junior'])
        jteach[in_public_junior] = tq_j[jr[in_public_junior], jcls[in_public_junior]]
    wr = (np.argsort(np.argsort(logw)) + .5) / n                  # wealth rank
    ban_eff = np.clip(p['BAN_RED'] * (1.0 + p['BAN_GRAD'] * (1.0 - 2.0 * wr)), 0.0, 1.0)
    # Revision 2.6: PRE_SLOPE sets how steeply no-ban demand rises with wealth rank; 1.0 is the old 2*wr (exactly)
    pre_base = np.clip(p['PRE_SHARE'] * (1.0 + p['PRE_SLOPE'] * (2 * wr - 1.0)), 0, 1)
    if p['BAN_TARGET'] is not None:
        shape = np.clip(1.0 + p['BAN_GRAD'] * (1.0 - 2.0 * wr), 0, None)
        cut = lambda k: (pre_base * np.clip(k * shape, 0, 1)).mean() / pre_base.mean()
        lo, hi = 0.0, 1.0
        while cut(hi) < p['BAN_TARGET']:
            hi *= 2; assert hi < 1e9, 'BAN_TARGET unreachable'
        for _ in range(60):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if cut(mid) < p['BAN_TARGET'] else (lo, mid)
        ban_eff = np.clip(hi * shape, 0, 1)
    pre_p = pre_base * (1.0 - ban_eff)
    # F14r: pre-exam demand may depend on prior performance (within-class percentile of the no-tutoring score).
    # PRE_PERF in [-1, 1]: multiplier 1 + PRE_PERF * (2 * prior pct - 1); negative = remedial (weaker pupils buy more).
    # PRE_BOTTOM in [0, 1]: multiplier (1 - PRE_BOTTOM) for pupils below BOTTOM_CUT of their class (bottom suppression).
    # Overall expected take-up is held at its frozen value by rescaling; draws from model streams are unchanged.
    if p.get('PRE_PERF', 0.0) != 0.0 or p.get('PRE_BOTTOM', 0.0) != 0.0:
        if p.get('PRIOR_INDEP', False):     # independent prior noise: families do not foresee exam-day noise
            eps0 = np.random.default_rng(np.random.SeedSequence(p['seed']).spawn(9)[8]).normal(size=n)
        else:                               # optimistic bound: prior noise = the zhongkao noise eps_zk drawn below
            eps0 = np.random.default_rng(np.random.SeedSequence(p['seed']).spawn(8)[2]).normal(size=n)
        kg0 = 0.0
        if p['KG_EFF'] != 0.0 or p['KG_ACC_GAP'] != 0.0:
            kg0 = p['KG_EFF'] * (wr >= 1.0 - p['KG_SHARE']) - p['KG_ACC_GAP'] * (wr < p['KG_ACC_SHARE'])
        prior = tal + jteach + p['HOME'] * logw + kg0 + p['NOISE'] * eps0
        unit = jr * p['JR_CLASSES'] + jcls
        o = np.lexsort((prior, unit)); u = unit[o]
        st_ = np.r_[0, np.flatnonzero(np.diff(u)) + 1]; sz = np.diff(np.r_[st_, n])
        ppct = np.empty(n); ppct[o] = (np.arange(n) - np.repeat(st_, sz) + 0.5) / np.repeat(sz, sz)
        adj = np.clip(1.0 + p.get('PRE_PERF', 0.0) * (2.0 * ppct - 1.0), 0.0, None)
        adj = adj * np.where(ppct < p.get('BOTTOM_CUT', 0.0969), 1.0 - p.get('PRE_BOTTOM', 0.0), 1.0)
        target = pre_p.mean(); k = 1.0
        for _ in range(50):
            k *= target / max(np.clip(pre_p * adj * k, 0, 1).mean(), 1e-12)
        pre_p = np.clip(pre_p * adj * k, 0, 1)
        p['F14R_K'] = float(k); p['F14R_CLIPPED'] = float((pre_p >= 1).mean())
    pre = rng_jr.random(n) < pre_p
    blocked = (np.zeros(n, bool) if p['BLOCK_ABOVE'] is None
               else logw >= np.quantile(logw[hukou], p['BLOCK_ABOVE']))
    pre = pre & ~blocked
    eff_mult = (1.0 + p['EFF_SLOPE'] * (2.0 * wr - 1.0)) * mult_tal
    if p['TUT_FLOOR'] is not None:
        eff_mult = np.maximum(eff_mult, p['TUT_FLOOR'])
    dh = p['DECAY'] if p['DECAY_HOME'] is None else p['DECAY_HOME']
    head_home = p['HOME'] * logw
    # SD of zk with no tutoring effect, from the same draws (noise is drawn once, below, from rng_zk)
    eps_zk = rng_zk.normal(size=n)
    sd_zk0 = float(np.std(tal + jteach + p['HOME'] * logw + p['NOISE'] * eps_zk))
    s_pre = sd_zk0 if p['TUT_STD'] else 1.0
    pre_term = p['PRE_EFF'] * pre * eff_mult * s_pre
    if p.get('pre_mean') is not None and pre.any():
        pre_term *= p['pre_mean'] / (pre_term[pre].mean()/s_pre)
    kg_term = 0.0
    if p['KG_EFF'] != 0.0 or p['KG_ACC_GAP'] != 0.0:
        # Revision 2.5: kindergarten head start. Deterministic by wealth rank (no random draws), so paired runs stay paired.
        kg_term = p['KG_EFF'] * (wr >= 1.0 - p['KG_SHARE']) - p['KG_ACC_GAP'] * (wr < p['KG_ACC_SHARE'])
    head_other = jteach + pre_term + kg_term
    head = head_other + head_home
    skill15 = tal + head
    zk = skill15 + p['NOISE'] * eps_zk

    # --- gate: academic seats; elite seats half by open ranking, half by each junior school's quota (zhibiao)
    seats = int(p['ACAD'] * n); order = np.argsort(-zk); nh = ~hukou[order]
    allowed = ~nh | (np.cumsum(nh) <= int(p['QUOTA'] * seats))
    if p.get('migrant_arm', False):
        eligible = hukou | (eligibility_key < p['senior_eligible'])
        eligible_nh = nh & eligible[order]
        allowed = eligible[order] & (~nh | (np.cumsum(eligible_nh) <= int(p['QUOTA'] * seats)))
    public = np.zeros(n, bool); public[order[allowed][:seats]] = True
    line = zk[public].min()
    shut = (~hukou) & (~public) & (zk >= line)
    private = shut & (p['PRIVATE_COST'] < p['AFFORD'] * income)
    if p.get('fee_offers') is not None:
        # One offer per above-line displaced non-local, in mark order, without replacement.
        fees, counts = p['fee_offers']
        end = np.rint(np.cumsum(counts)*n/149479).astype(int)
        inventory = np.repeat(fees, np.diff(np.r_[0,end]))
        offer_rng = np.random.default_rng(np.random.SeedSequence([p['seed'], 917605]))
        prices = offer_rng.permutation(inventory)
        candidates = order[shut[order]][:len(prices)]
        private[:] = False
        private[candidates] = prices[:len(candidates)] < p['AFFORD']*income[candidates]
    S = p['SCHOOLS']
    if S is not None:
        # Real plans: public places by score; any family that can pay may take an unfilled private place.
        scale = p['ACAD_PLAN'] / S['plan'].sum() * n / p['COHORT']
        seats = int(round(S['plan'][~S['private']].sum() * scale))
        allowed = ~nh | (np.cumsum(nh) <= int(p['QUOTA'] * seats))
        public = np.zeros(n, bool); public[order[allowed][:seats]] = True
        payers = order[(~public & (p['PRIVATE_COST'] < p['AFFORD'] * income))[order]]
        private = np.zeros(n, bool)
        private[payers[:int(round(S['plan'][S['private']].sum() * scale * p['PRIV_FILL']))]] = True
        line = zk[public].min(); shut = (~hukou) & (~public) & (zk >= line)
    exitp = shut & ~private
    acad = public
    # Simplified 2026 rules: zhibiao only for Guangzhou-hukou pupils; seats per junior school in proportion to
    # its ELIGIBLE pupils; a minimum score (top ZB_FLOOR of the cohort); unused seats revert to open admission.
    # Open elite admission caps non-hukou at QUOTA of elite seats (school-specific cap applied to the elite tier).
    n_el = int(p['ELITE'] * n); elite = np.zeros(n, bool)
    q_seats = int(p['ZHIBIAO'] * n_el)
    floor = np.quantile(zk, 1 - p['ZB_FLOOR'])
    elig = acad & hukou
    if q_seats and elig.any():
        cnt = np.bincount(jr[elig], minlength=J); tot = cnt.sum()
        for j in np.flatnonzero(cnt):
            k = int(round(q_seats * cnt[j] / tot))
            idx = np.flatnonzero(elig & (jr == j) & (zk >= floor))
            if k and idx.size: elite[idx[np.argsort(-zk[idx])[:k]]] = True
    zhib = elite.copy()
    if p['ELITE_BUY'] > 0:
        cand_b = np.flatnonzero(acad & ~elite); kb = int(p['ELITE_BUY'] * n_el)
        elite[cand_b[np.argsort(-logw[cand_b])[:kb]]] = True
    rest = np.flatnonzero(acad & ~elite); rest = rest[np.argsort(-(zk[rest] + p['ZONE_ADMIT'] * zone_j[jr][rest]))]
    nh_cap = int(p['QUOTA'] * n_el) - int((elite & ~hukou).sum())
    nhr = ~hukou[rest]; ok = ~nhr | (np.cumsum(nhr) <= nh_cap)
    elite[rest[ok][:max(n_el - elite.sum(), 0)]] = True
    # high schools: elite pupils spread over elite schools (first 10% of N_HS), regular over the rest, by score order
    H = p['N_HS']; n_elite_hs = max(1, int(round(H * p['ELITE'] / p['ACAD'])))
    hs = np.full(n, -1)
    def assign(mask, lo, hi):
        idx = np.flatnonzero(mask); idx = idx[np.argsort(-zk[idx])]
        for c, part in enumerate(np.array_split(idx, hi - lo)): hs[part] = lo + c
    n_priv = p['N_PRIV']
    if S is None:
        assign(elite, 0, n_elite_hs); assign(acad & ~elite, n_elite_hs, H)
        if private.any(): assign(private, H, H + n_priv)
    else:
        # Schools in observed cutoff order, with capacities proportional to real plans; elite pupils fill the top.
        by_cut = np.argsort(-S['cutoff'], kind='stable')
        pub_s, priv_s = by_cut[~S['private'][by_cut]], by_cut[S['private'][by_cut]]
        H, n_priv = len(pub_s), len(priv_s)
        def fill(idx, schools, first):
            edges = np.rint(np.cumsum(S['plan'][schools]) / S['plan'][schools].sum() * len(idx)).astype(int)
            for c, part in enumerate(np.split(idx, edges[:-1])): hs[part] = first + c
        idx = np.flatnonzero(public); fill(idx[np.lexsort((-zk[idx], ~elite[idx]))], pub_s, 0)
        idx = np.flatnonzero(private); fill(idx[np.argsort(-zk[idx])], priv_s, H)
        n_elite_hs = int(hs[elite].max()) + 1
        bed_rate = p['BED_SCALE'] * np.minimum(1, S['beds'] / S['plan'])[np.concatenate([pub_s, priv_s])]
    acad = public | private
    school_va = np.where((hs >= 0) & (hs < H), np.where(hs < n_elite_hs, 2, 1) * p['SCHOOL_VA'], 0.0)

    def band_and_class(score):
        band = np.zeros(n, bool); cls = np.full(n, -1)
        for s in range(H + n_priv):
            idx = np.flatnonzero(hs == s)
            if not idx.size: continue
            idx = idx[np.argsort(-score[idx])]
            ntop = max(1, int(round(p['TOP_BAND'] * idx.size)))
            band[idx[:ntop]] = True
            for c, part in enumerate(np.array_split(idx, max(1, idx.size // p['HS_CLASS']))): cls[part] = s * 1000 + c
        return band, cls
    band1, cls1 = band_and_class(zk)
    def teacher_table(rng):
        # Fixed (school, class) table: a class keeps its draw even if class counts elsewhere change.
        return p['HS_TEACH_SD'] * rng.normal(size=(H + n_priv, 1000))
    def teacher_effects(table, cls):
        assert (cls % 1000).max() < 1000
        return np.where(cls >= 0, table[np.maximum(cls, 0) // 1000, np.maximum(cls, 0) % 1000], 0.0)
    # Half the cumulative top-band premium is applied at each stage.
    e16 = rng_hs1.normal(size=n)
    teacher1 = teacher_table(rng_hs1)
    hteach1 = teacher_effects(teacher1, cls1) + band1 * (0.5 * p['TOP_TEACH'])
    peer1 = band1 * (0.5 * p['PEER'])
    # Revision 1.6: boarding status from its own stream so Revision 1.4 draws are unchanged.
    # Drawn for every pupil, before the post-gate step that BOARD_LINK needs it in.
    rng_board = np.random.default_rng(np.random.SeedSequence(p['seed']).spawn(9)[8])
    boarder_hs = rng_board.random(n) < p['BOARD_SHARE']
    if p['BOARD_PEER'] != 0.0:
        peer1 = peer1 * np.where(boarder_hs, 1.0 + p['BOARD_PEER'], 1.0)   # Revision 2.7
    # Revision 2.3 DYN_COMP (self-productivity, in Heckman et al.'s terms): growth builds on accumulated skill at 15 (family and school head start included), not only on talent.
    if p['DYN_COMP'] == 0.0:
        grow_base = tal
    else:
        z15 = (skill15 - skill15.mean()) / skill15.std() * tal.std() + tal.mean()
        grow_base = (1 - p['DYN_COMP']) * tal + p['DYN_COMP'] * z15
    # HOME_HS = 1 means a day pupil's home advantage does not fade at all; 0 is Revision 1.4.
    # Teacher and early-tutoring components of the head start still fade at DECAY.
    if p['BOARD_FADE']:
        dh = np.where(boarder_hs, max(dh, p['DECAY']), dh)   # Revision 2.7: boarders' home head start fades at least at DECAY
    home_hs = p['HOME_HS'] * dh * p['HOME'] * logw * np.where(boarder_hs, p['BOARD_HOME'], 1.0)
    skill16 = home_hs + tal + (1 - p['DECAY']) * head_other + (1 - dh) * head_home + p['GROW'] * grow_base + p['N_WEIGHT'] * ncog + school_va + hteach1 + peer1
    if p['BOARD_TAL'] != 0.0:
        skill16 = skill16 + p['BOARD_TAL'] * (boarder_hs & acad) * (2.0 * tr - 1.0)
    obs16 = skill16 + p['NOISE'] * e16
    reassign_class = p['REBAND'] if p['REASSIGN_CLASS'] is None else p['REASSIGN_CLASS']
    persist_teacher = (not p['REBAND']) if p['TEACHER_PERSIST'] is None else p['TEACHER_PERSIST']
    if reassign_class:
        # Composite ranking preserves each school’s top-band size
        r16 = (np.argsort(np.argsort(obs16)) + .5) / n; r15 = (np.argsort(np.argsort(zk)) + .5) / n
        band2, cls2 = band_and_class(p['REBAND_PERF'] * r16 + (1 - p['REBAND_PERF']) * r15)
        teacher2 = teacher1 if persist_teacher else teacher_table(rng_hs2)
        hteach2 = teacher_effects(teacher2, cls2) + band2 * (0.5 * p['TOP_TEACH'])
    else:
        band2, cls2 = band1, cls1
        teacher2 = teacher1 if persist_teacher else teacher_table(rng_hs2)
        hteach2 = teacher_effects(teacher2, cls2) + band2 * (0.5 * p['TOP_TEACH'])
    peer2 = band2 * (0.5 * p['PEER'])
    if p['BOARD_PEER'] != 0.0:
        peer2 = peer2 * np.where(boarder_hs, 1.0 + p['BOARD_PEER'], 1.0)   # Revision 2.7
    # post-gate tutoring: both tails of the academic skill distribution, wealth-weighted
    a_idx = acad
    sr = np.full(n, .5); sr[a_idx] = (np.argsort(np.argsort(skill16[a_idx])) + .5) / a_idx.sum()
    tail = np.where((sr < .2) | (sr > .8), 2.0, 0.5)
    tw = tail * (0.5 + wr)                                          # mean about 1
    if S is None and p['BOARD_LINK']:
        term_share = p['TERM_SHARE'] * np.where(boarder_hs, 1, 3)   # same per-pupil boarder flag as continuing home input
    elif S is None:
        term_share = p['TERM_SHARE'] * (1 if p['BOARD'] else 3)
    else:
        # Boarding follows each school's beds (capacity, not measured occupancy); day pupils have 3x term demand.
        boarder = (hs >= 0) & (rng_post.random(n) < bed_rate[np.maximum(hs, 0)])
        term_share = p['TERM_SHARE'] * np.where(boarder, 1, 3)
    gap = np.clip(wr - sr, 0, None)                                 # fear of falling: richer family, weaker child
    base_t = np.clip(term_share * tw / tw[a_idx].mean() + p['INSURE'] * term_share * gap, 0, 1)
    base_h = np.clip(p['HOL_SHARE'] * tw / tw[a_idx].mean() + p['INSURE'] * p['HOL_SHARE'] * gap, 0, 1)
    # peer escalation: one round of classmates' take-up
    c2 = np.where(cls2 >= 0, cls2, -1); ok = a_idx & (c2 >= 0)
    uc, inv = np.unique(c2[ok], return_inverse=True)
    def peer_mean(x):
        m = np.zeros(n); sums = np.bincount(inv, weights=x[ok]); cnt = np.bincount(inv); m[ok] = (sums / cnt)[inv]; return m
    pm_t, pm_h = peer_mean(base_t), peer_mean(base_h)
    # Per-pupil draws: selection is by random key, so a changed candidate set cannot shift other pupils' draws.
    u_term, u_hol, key_ft, key_hk = rng_post.random((4, n))
    key_art = rng_post.exponential(size=n)
    def smallest(candidates, key, k):
        out = np.zeros(n, bool); out[candidates[np.argsort(key[candidates])[:k]]] = True
        return out
    p_term = np.where(a_idx, np.clip(base_t * (1 + p['RHO_DEMAND'] * pm_t / np.maximum(term_share, 1e-9)), 0, 1), 0.0) * (1.0 - p['POST_RED_TERM'])
    term = a_idx & (u_term < p_term)
    p_hol = np.where(a_idx, np.clip(base_h * (1 + p['RHO_DEMAND'] * pm_h / max(p['HOL_SHARE'], 1e-9)), 0, 1), 0.0) * (1.0 - p['POST_RED_HOL'])
    hol = a_idx & (u_hol < p_hol)
    # full-time institution route: affordable (cost < 50% income), weaker half, chosen to reach FT_SHARE of cohort
    cand = a_idx & (p['FT_COST'] < 0.5 * income) & (sr < .5)
    ft = np.zeros(n, bool)
    if p['FT_SHARE'] > 0 and cand.any():
        ft = smallest(np.flatnonzero(cand), key_ft, int(p['FT_SHARE'] * n))
    # Blocking removes only the blocked families' own purchases; other pupils keep their draws.
    term, hol, ft = term & ~blocked, hol & ~blocked, ft & ~blocked
    in_school = np.where(ft, 0.0, hteach2 + peer2)
    if p['COMP_INV'] != 0.0:
        z_inv = (skill15 - skill15[acad].mean()) / skill15[acad].std()
        comp_mult = np.clip(1.0 + p['COMP_INV'] * np.clip(z_inv, -2.0, 2.0), 0.0, None)
    else:
        comp_mult = 1.0
    in_school = in_school * comp_mult
    # Revision 2.4 spec: lagged boarding gain in senior 2/3. Kept out of gk0 so it does not rescale tutoring or route units (TUT_STD, ROUTE_STD).
    board_lag = (p['BOARD_LAG'] * (boarder_hs & acad) * np.maximum(0.0, 2.0 * tr - 1.0) * (1.0 - wr)
                 if p['BOARD_LAG'] != 0.0 else 0.0)
    # Revision 2.4 spec: quality floor. Below the cut, post-gate term/holiday tutoring gives no benefit; any harm
    # (POST_EFF < 0: fatigue, "waiting time") is kept, so the floor never raises anyone's skill.
    if p['QF_CUT'] is not None:
        assert p['QF_BASIS'] in ('wealth', 'talent'), 'QF_BASIS must be wealth or talent'
        qf_low = (wr if p['QF_BASIS'] == 'wealth' else tr) < p['QF_CUT']
    eps_gk = rng_gk.normal(size=n)
    # SD of gk among academic pupils with every tutoring term removed (pre-gate carry-over, term/holiday, full-time)
    gk0 = skill16 - (1 - p['DECAY']) * pre_term + in_school + p['NOISE'] * eps_gk
    sd_gk0 = float(np.std(gk0[acad]))
    s_post = sd_gk0 if p['TUT_STD'] else 1.0
    post_gain = p['POST_EFF'] * (term.astype(float) + hol) * eff_mult * comp_mult * s_post
    if p.get('post_mean') is not None:
        recipients = acad & (term | hol)
        post_gain *= p['post_mean'] / (post_gain[recipients].mean()/s_post)
    if p['QF_CUT'] is not None:
        post_gain = np.where(qf_low, np.minimum(post_gain, 0.0), post_gain)
    # Revision 2.7: compensating channel, deterministic in wealth rank (no draws), kept out of gk0 like board_lag
    comp = p['COMP_EFF'] * acad * (1.0 - wr) if p['COMP_EFF'] != 0.0 else 0.0
    skill18 = skill16 + in_school + board_lag + post_gain + ft * p['FT_EFF'] * s_post + comp
    gk = skill18 + p['NOISE'] * eps_gk
    # alternative gates bought by wealth: art-exam route and Hong Kong-status route (seats fixed; ranking on effective score)
    # Joint-exam eligibility proxy is sampled first. Art-route pupils are distinct.
    hkr = np.zeros(n, bool)
    rich = np.flatnonzero(a_idx & (wr > .7))
    if p['HK_SHARE'] > 0 and rich.size:
        hkr = smallest(rich, key_hk, int(p['HK_SHARE'] * n))
    w_art = np.where(a_idx & ~hkr, (wr ** 2) * (1.5 - sr), 0)
    art = np.zeros(n, bool)
    if p['ART_SHARE'] > 0 and w_art.sum() > 0:
        # Smallest Exp(1)/weight keys sample without replacement in proportion to weight (Efraimidis-Spirakis).
        art = smallest(np.flatnonzero(w_art > 0), key_art / np.maximum(w_art, 1e-300), int(p['ART_SHARE'] * n))
    s_route = sd_gk0 if p['ROUTE_STD'] else 1.0
    gk_eff = gk + p['ART_BONUS'] * s_route * art + p['HK_BONUS'] * s_route * hkr
    gk_acad = np.where(acad, gk_eff, -np.inf)
    uni = gk_acad >= np.sort(gk_acad)[::-1][int(.10 * n) - 1]
    sub = (np.where(hukou, 19_600, 5_000) * 6 + np.where(hukou, 32_100, 6_000) * 3
           + np.where(public, 41_500, np.where(private | exitp, 0, 38_400)) * 3.0)
    return dict(pre_term=pre_term,post_gain=post_gain,sd_zk0=sd_zk0, sd_gk0=sd_gk0, boarder_hs=boarder_hs, home_hs=home_hs, blocked=blocked, pre_p=pre_p, pre_base=pre_base, p_term=p_term, p_hol=p_hol, ncog=ncog, art=art, hkr=hkr, gk_eff=gk_eff, wr=wr, sr=sr, pre=pre, term=term, hol=hol, ft=ft, ft_cand=cand, hukou=hukou, public=public, private=private, exitp=exitp, income=income, subsidy=sub, zhib=zhib, p=p, tal=tal, logw=logw, zone=zone_j[jr], jr=jr, jteach=jteach, head=head, skill15=skill15, zk=zk,
                acad=acad, elite=elite, hs=hs, school_va=school_va, band1=band1, cls1=cls1, band2=band2, cls2=cls2,
                hteach1=hteach1, hteach2=hteach2, peer2=peer2, skill18=skill18, gk=gk, uni=uni, n_elite_hs=n_elite_hs)
