"""Shared setup for the Revision 2.4 spec runs (Trey's spec, bridge d77ea0c6).

Reuses ../full/common.py unchanged: same 20,480 settings, cohort seeds, stream-24 draws (v24 arm),
stream-25 draws (COMP_INV), screen and targets. Stream 26 is new and only for the spec switches.
"""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'full'))
from common import v4, gz_v5, metrics, N_PUPILS, SCREEN, OUTCOMES, local_demand, draw_extras, accepted, extra_seed  # noqa: E402,F401

SPEC26 = {'QF_CUT': (0.0, 0.4), 'BOARD_LAG': (0.0, 0.15)}   # guessed ranges; see spec/README.md


def draw_spec(i):
    """Stream 26, drawn in the order QF_CUT, BOARD_LAG. Streams 24 and 25 are reused unchanged."""
    rng26 = np.random.default_rng(np.random.SeedSequence([v4.SEED, i, 26]))
    return {k: rng26.uniform(*b) for k, b in SPEC26.items()}


def spec_arms(kw, v24, new25, s26):
    """Seven paired arms. COMP_INV comes from stream 25 (as in ../full); TUT_FLOOR and BOARD_TAL are never used."""
    qfw = {'QF_CUT': s26['QF_CUT'], 'QF_BASIS': 'wealth'}
    return {
        'baseline': kw,
        'v24': {**kw, **v24},
        'qf_wealth': {**kw, **qfw},
        'qf_talent': {**kw, 'QF_CUT': s26['QF_CUT'], 'QF_BASIS': 'talent'},
        'boardlag': {**kw, 'BOARD_LAG': s26['BOARD_LAG']},
        'compinv': {**kw, 'COMP_INV': new25['COMP_INV']},
        'spec_full': {**kw, **v24, **qfw, 'BOARD_LAG': s26['BOARD_LAG'], 'COMP_INV': new25['COMP_INV']},
    }
