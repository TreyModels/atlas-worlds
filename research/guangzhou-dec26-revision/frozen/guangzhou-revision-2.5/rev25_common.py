"""Shared setup for the Revision 2.5 run. Same 20,480 settings, cohort seeds and screen as Revision 2.4.

Streams 24, 25 and 26 are not used here, so nothing from 2.4 changes. Stream 27 is new and only for the 2.5 switches.
"""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'guangzhou-revision-2.4' / 'full'))
from common import v4, gz_v5, metrics, N_PUPILS, SCREEN, OUTCOMES, local_demand, accepted, extra_seed  # noqa: E402,F401

# Ranges are guesses unless noted. See README.md for the evidence behind each.
SPEC27 = {
    'INC_SIGMA': (0.48, 0.58),   # official Guangzhou Gini ~0.29 (survey lower bound; 0.30-0.33 plausible) -> lognormal sigma 0.53
    'KG_EFF': (0.0, 0.10),       # 0 = no lasting effect (Shanghai/Guizhou 2025); 0.05 = assumed age-12/18 ceiling; up to 0.10 allows lock-in
    'KG_ACC_GAP': (0.0, 0.05),   # poor-child channel; Open guess
}
MED_INCOME_25 = 163_000          # 2026 household median implied by official per-capita income and household size 2.22
KG_ACC_SHARE_25 = 0.10           # Open guess: bottom-wealth share without a quality preschool


def draw_rev25(i):
    """Stream 27, drawn in the order INC_SIGMA, KG_EFF, KG_ACC_GAP."""
    rng = np.random.default_rng(np.random.SeedSequence([v4.SEED, i, 27]))
    return {k: rng.uniform(*b) for k, b in SPEC27.items()}


def rev25_arms(kw, s27):
    inc = {'MED_INCOME': MED_INCOME_25, 'INC_SIGMA': s27['INC_SIGMA']}
    kg = {'KG_EFF': s27['KG_EFF']}
    kgp = {'KG_ACC_SHARE': KG_ACC_SHARE_25, 'KG_ACC_GAP': s27['KG_ACC_GAP']}
    return {
        'baseline': kw,
        'income': {**kw, **inc},
        'kg': {**kw, **kg},
        'kg_poor': {**kw, **kgp},
        'rev25': {**kw, **inc, **kg, **kgp},
    }
