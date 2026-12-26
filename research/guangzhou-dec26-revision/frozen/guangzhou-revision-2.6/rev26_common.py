"""Revision 2.6: tutoring demand by income, calibrated to CIEFR 2025 (Wei Yi 2026, figure 3, p. 8).

Same 20,480 settings, cohort seeds and screen as Revision 2.5. Stream 28 is new and only for PRE_SLOPE.
Arms: rev25 (Revision 2.5 inputs, reproduced) and rev26 (rev25 + PRE_SLOPE drawn from its range).
"""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'guangzhou-revision-2.5'))
from rev25_common import v4, gz_v5, metrics, N_PUPILS, local_demand, accepted, draw_rev25, rev25_arms  # noqa: E402,F401

# PRE_SLOPE: no-ban pre-gate demand = PRE_SHARE * (1 + PRE_SLOPE * (2 * wealth rank - 1)). 1.0 = Revision 2.5.
# With no ban, top-to-bottom quartile ratio = (1 + 0.75 s) / (1 - 0.75 s): s = 0.6 -> 2.6, 0.8 -> 4.0, 1.0 -> 7.0.
# The Double Reduction gradient (BAN_GRAD > 0: poorer families comply more) steepens it, so the range starts low.
PRE_SLOPE_RANGE = (0.2, 1.0)
# Fourth fit target: pre-gate participation, top wealth quartile / bottom wealth quartile.
# CIEFR-HS 2025, national, primary to senior high, household-consumption quartiles: academic tutoring 36.9% vs 9.3% = 3.97.
# Window 2.5-6.0 allows for Guangzhou differing from the national figure and for wealth vs consumption ranking.
GRAD_TARGET = (2.5, 6.0)


def draw_rev26(i):
    rng = np.random.default_rng(np.random.SeedSequence([v4.SEED, i, 28]))
    return {'PRE_SLOPE': rng.uniform(*PRE_SLOPE_RANGE)}


def arms26(kw, i):
    a = rev25_arms(kw, draw_rev25(i))['rev25']
    return {'rev25': a, 'rev26': {**a, **draw_rev26(i)}}


def quartile_ratios(d):
    """Top/bottom wealth-quartile ratios of pre-gate take-up (whole cohort) and post-gate take-up (academic pupils)."""
    q = np.minimum((np.argsort(np.argsort(d['logw'])) * 4) // len(d['logw']), 3)
    pre = d['pre']; post = (d['term'] > 0) | (d['hol'] > 0); a = d['acad']
    lo, hi = pre[q == 0].mean(), pre[q == 3].mean()
    plo, phi = post[a & (q == 0)].mean(), post[a & (q == 3)].mean()
    return {'pre_q1': lo, 'pre_q4': hi, 'pre_ratio': hi / lo if lo > 0 else np.inf,
            'post_q1': plo, 'post_q4': phi, 'post_ratio': phi / plo if plo > 0 else np.inf}
