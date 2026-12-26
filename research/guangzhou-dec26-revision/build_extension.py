"""Build the experimental version of the frozen simulator, retaining its streams and defaults."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORIGINAL = ROOT / "frozen/guangzhou-revision-1.6-home-input/gz_v5.py"
CODE = ORIGINAL.read_text()


def replace(old, new):
    global CODE
    assert CODE.count(old) == 1, old
    CODE = CODE.replace(old, new)


# Use the archived F14r purchase specification for the remedial junior-high arm.
f14r = (ROOT / "frozen/f14r/gz_v5r.py").read_text()
start = f14r.index("    # F14r: pre-exam demand")
end = f14r.index("    pre = rng_jr.random(n) < pre_p", start)
replace(
    "    pre = rng_jr.random(n) < pre_p",
    f14r[start:end] + "    pre = rng_jr.random(n) < pre_p",
)
replace(
    "    wr = (np.argsort(np.argsort(logw))",
    """    if p.get('migrant_arm', False):
        operator_key, eligibility_key = np.random.default_rng(
            np.random.SeedSequence([p['seed'], 917603])).random((2,n))
        in_public_junior = (~hukou) & (operator_key < p['public_junior'])
        jteach[in_public_junior] = tq_j[jr[in_public_junior], jcls[in_public_junior]]
    wr = (np.argsort(np.argsort(logw))""",
)
old = "    public = np.zeros(n, bool); public[order[allowed][:seats]] = True\n    line = zk[public].min()"
replace(
    old,
    """    if p.get('migrant_arm', False):
        eligible = hukou | (eligibility_key < p['senior_eligible'])
        eligible_nh = nh & eligible[order]
        allowed = eligible[order] & (~nh | (np.cumsum(eligible_nh) <= int(p['QUOTA'] * seats)))
    public = np.zeros(n, bool); public[order[allowed][:seats]] = True
    line = zk[public].min()""",
)
replace(
    "    S = p['SCHOOLS']",
    """    if p.get('fee_offers') is not None:
        # One offer per above-line displaced non-local, in mark order, without replacement.
        fees, counts = p['fee_offers']
        end = np.rint(np.cumsum(counts)*n/149479).astype(int)
        inventory = np.repeat(fees, np.diff(np.r_[0,end]))
        offer_rng = np.random.default_rng(np.random.SeedSequence([p['seed'], 917605]))
        prices = offer_rng.permutation(inventory)
        candidates = order[shut[order]][:len(prices)]
        private[:] = False
        private[candidates] = prices[:len(candidates)] < p['AFFORD']*income[candidates]
    S = p['SCHOOLS']""",
)
replace(
    "    kg_term = 0.0",
    """    if p.get('pre_mean') is not None and pre.any():
        pre_term *= p['pre_mean'] / (pre_term[pre].mean()/s_pre)
    kg_term = 0.0""",
)
replace(
    "    if p['QF_CUT'] is not None:\n        post_gain",
    """    if p.get('post_mean') is not None:
        recipients = acad & (term | hol)
        post_gain *= p['post_mean'] / (post_gain[recipients].mean()/s_post)
    if p['QF_CUT'] is not None:
        post_gain""",
)
replace(
    "    return dict(sd_zk0=",
    "    return dict(pre_term=pre_term,post_gain=post_gain,sd_zk0=",
)
(ROOT / "experimental_model.py").write_text(CODE)
