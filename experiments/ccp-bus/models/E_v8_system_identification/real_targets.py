"""Observed target patterns for ABC, computed from ccporg (2025-26 snapshot) and CCDI filings.

Every target was KNOWN while the model was built: these are calibration patterns, not tests.
Writes results/real_targets.json. Mirrors model_v8b.summarize() as closely as the data allow;
mismatches in definition are listed in 'definition_notes'.
"""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SNA = HERE.parent.parent / 'sna_ccporg' / 'data'
V7 = HERE.parent / 'D_chatgpt_v7_identification' / 'data'
TOP_RANKS = {'副國', '正部', '副部'}     # sim ranks 0-1 analogue; 正廳/副廳 ~ sim rank 2


def main():
    py = pd.read_csv(SNA / 'person_year.csv', low_memory=False)
    q = py[py.year.isin([2025, 2026])].copy()
    q['inv'] = q.event_investigated.fillna(0).astype(float)
    t = {}
    a = q[q.promoted_after_2012 == 1].inv.mean(); b = q[q.promoted_after_2012 == 0].inv.mean()
    t['xi_ratio'] = a / b
    n = pd.read_csv(SNA / 'nodes.csv', low_memory=False)
    ed = n[n.education_cv.notna()].copy()
    ed['phd'] = ed.education_cv.astype(str).str.contains('博士')
    ed['inv'] = ed.investigation_date.notna()
    t['phd_ratio'] = ed[ed.inv].phd.mean() / max(ed[~ed.inv].phd.mean(), 1e-9)
    ai = pd.read_csv(SNA / 'appointment_to_investigation.csv')
    t['months_median'] = float(ai.months_post_start_to_investigation.median())
    res = json.loads((SNA / 'analysis_results.json').read_text())
    c = res['investigated_clustering']
    t['neigh_ratio'] = c['obs_mean_share_investigated_nbrs'] / c['null_label_shuffle_within_degree_bins_onstage']['share_mean']
    h = res['hazard_onstage_pool']
    t['seq_rr'] = h['cases_with_earlier_fallen_neighbour'] / h['expected_under_riskset']
    rk = q[q['rank'].notna()]
    top = rk['rank'].isin(TOP_RANKS)
    t['rank_gradient'] = rk[top].inv.mean() / max(rk[~top].inv.mean(), 1e-9)
    cases = pd.concat([pd.read_csv(V7 / 'train_cases.csv'), pd.read_csv(V7 / 'holdout_cases.csv')]).set_index('year').value
    t['growth_25_19'] = cases[2025] / cases[2019]
    t['surge'] = (cases[2024] + cases[2025]) / (cases[2022] + cases[2023])
    t = {k: float(v) for k, v in t.items()}
    out = dict(targets=t, n_phd_known=int(len(ed)), n_phd=int(ed.phd.sum()),
               label='Calibration patterns, all known during model building. Not a test.',
               definition_notes={
                   'xi_ratio': 'real: keyword-heuristic promoted_after_2012; sim: entered after 2012',
                   'phd_ratio': f'real: 博士 in CV text, only {int(ed.phd.sum())} of {len(ed)} with education text; weak',
                   'months_median': 'real: months from start of post held at fall; sim: months in seat',
                   'neigh_ratio': 'real: co-service graph share vs degree-binned label shuffle; sim: same-org share vs on-stage non-investigated',
                   'seq_rr': 'real: observed/expected earlier-fallen neighbour (risk set); sim: 2026 relative risk given org colleague fell 2025',
                   'rank_gradient': 'real: ranks known only for event persons (on-stage), 2025-26; sim: same on-stage conditioning',
                   'growth_25_19, surge': 'real: national CCDI filings (mostly low-level); sim: all events'})
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'real_targets.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(t, indent=1))


if __name__ == '__main__':
    main()
