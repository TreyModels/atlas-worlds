"""Unified final run: every result in the paper from one design.

Design = the main model as kept in guangzhou-revision-2.6 (four fit targets + local-demand screen < 0.9; 342 settings).
Each setting's main inputs are rebuilt exactly as the 2.6 sweep built them (fit_reality_v4.setting + arms26 'rev26'),
with the same cohort seed. Extension values reuse their original random streams (24: N_WEIGHT; 25: COMP_INV;
26: QF_CUT, BOARD_LAG), so nothing new is drawn except where noted.
"""
import csv, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
R = HERE.parent
sys.path.insert(0, str(R / 'guangzhou-revision-2.6'))
sys.path.insert(0, str(R / 'guangzhou-revision-2.4' / 'spec'))
from rev26_common import v4, gz_v5, metrics, N_PUPILS, arms26, local_demand  # noqa: E402,F401
from spec_common import draw_extras, draw_spec, extra_seed  # noqa: E402,F401

SRC26 = R / 'guangzhou-revision-2.6' / 'rev26_results_0_20480.csv'


def kept_rows():
    return [r for r in csv.DictReader(SRC26.open()) if r['rev26_accepted4'] == '1' and float(r['local_demand']) < 0.9]


def kept_ids():
    return [int(r['draw']) for r in kept_rows()]


def main_setting(i):
    """(seed, main-model kwargs) for setting i, identical to the 2.6 'rev26' arm."""
    *_, seed, kw = v4.setting(i)
    return seed, arms26(kw, i)['rev26']


def extension_values(i):
    v24, new25 = draw_extras(i)
    s26 = draw_spec(i)
    return {'N_WEIGHT': v24['N_WEIGHT'], 'COMP_INV': new25['COMP_INV'], 'QF_CUT': s26['QF_CUT'], 'BOARD_LAG': s26['BOARD_LAG']}


SECOND_GATE_OFF = dict(TERM_SHARE=0, HOL_SHARE=0, FT_SHARE=0, ART_SHARE=0, HK_SHARE=0)


def arms(i):
    """All paired arms for setting i. Every arm shares the cohort seed."""
    e = extension_values(i)
    return {
        'base': {},
        # where the gap is built (one source switched off at a time)
        'nohome': {'HOME': 0.0}, 'nozone': {'TEACH_ZONE': 0.0}, 'nopre': {'PRE_EFF': 0.0},
        # tutoring
        'notut': {'PRE_EFF': 0.0, 'POST_EFF': 0.0}, 'eff50': {'EFF_SLOPE': 0.5}, 'eff75': {'EFF_SLOPE': 0.75},
        # 2021 restriction removed
        'nored': {'BAN_RED': 0.0},
        # boarding removed (everyone a day pupil; drawn home inputs kept)
        'allday': {'BOARD_SHARE': 0.0},
        # second gate bundle removed
        'nopost': dict(SECOND_GATE_OFF),
        # kindergarten terms removed
        'nokg': {'KG_EFF': 0.0, 'KG_ACC_GAP': 0.0},
        # mechanism extensions (off in the main model)
        'qf_wealth': {'QF_CUT': e['QF_CUT'], 'QF_BASIS': 'wealth'},
        'qf_talent': {'QF_CUT': e['QF_CUT'], 'QF_BASIS': 'talent'},
        'boardlag': {'BOARD_LAG': e['BOARD_LAG']},
        'compinv': {'COMP_INV': e['COMP_INV']},
        'ncog': {'N_WEIGHT': e['N_WEIGHT']},
    }
