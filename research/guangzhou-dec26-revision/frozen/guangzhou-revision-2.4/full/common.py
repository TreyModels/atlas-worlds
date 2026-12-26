"""Shared setup for the Revision 2.4 full run. Do not change seeds or ranges without recording it."""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
V24 = HERE.parent
SOURCE = V24.parent / 'guangzhou-revision-1.6-home-input'
sys.path.insert(0, str(SOURCE))
import fit_reality_v4 as v4          # noqa: E402
import gz_v5                          # noqa: E402
from sweep_calibrated import metrics  # noqa: E402

N_PUPILS = 40000
SCREEN = 0.90                         # the existing 2.4 local-admission screen; other thresholds are applied afterwards
NEW25 = {'TUT_FLOOR': (0.25, 1.0), 'BOARD_TAL': (0.0, 0.15), 'COMP_INV': (0.0, 0.25)}
OUTCOMES = ('S', 'Sstar', 'T', 'poor40', 'rich40', 'pre_share', 'post_share', 'R2zk')


def local_demand(p):
    return p['ACAD'] * (1 - p['QUOTA']) / (1 - p['NONHUKOU'])


def draw_extras(i):
    """Stream 24 is identical to pilot.py. Stream 25 is new for this run."""
    rng24 = np.random.default_rng(np.random.SeedSequence([v4.SEED, i, 24]))
    v24 = {'N_WEIGHT': rng24.uniform(0, .2), 'POST_EFF': rng24.uniform(-.05, .1)}
    rng25 = np.random.default_rng(np.random.SeedSequence([v4.SEED, i, 25]))
    new = {k: rng25.uniform(*b) for k, b in NEW25.items()}
    return v24, new


def arms(kw, v24, new):
    return {
        'baseline': kw,
        'v24': {**kw, **v24},
        'floor_only': {**kw, 'TUT_FLOOR': new['TUT_FLOOR']},
        'boardtal_only': {**kw, 'BOARD_TAL': new['BOARD_TAL']},
        'compinv_only': {**kw, 'COMP_INV': new['COMP_INV']},
        'full': {**kw, **v24, **new},
    }


def accepted(out, tag):
    return int(all(lo <= out[f'{tag}_{k}'] <= hi for k, (lo, hi) in v4.TARGETS.items()))


def extra_seed(i, k):
    """Cohort seed number k (k = 1..5) for setting i, for the repeated-cohort check."""
    return int(np.random.SeedSequence([v4.SEED, i, 900 + k]).generate_state(1)[0])
