"""One-off generator: v11 = v10 with SENIOR timing statistics in place of national case totals."""
from pathlib import Path
import json
H = Path(__file__).resolve().parent

def sub(s, old, new):
    assert old in s, old
    return s.replace(old, new, 1)

m = (H / 'model_v10.py').read_text()
m = sub(m, '"""V10 TOY:', '''"""V11 TOY: v10 with timing measured on SENIOR officials (sim ranks 0-1 ~ centrally managed cadres), and
b_senior = how much of the detection-capacity gain reaches senior ranks (0 = none, 1 = as much as others).

V10 TOY:''')
m = sub(m, "    b_reg: float = 0.3\n", "    b_reg: float = 0.3\n    b_senior: float = 0.5\n")
m = sub(m, "            Hr *= 1 + p.b_nsc", "            Hr = Hr * np.where(self.rank <= 1, p.b_senior, 1.0) * (p.b_nsc * (year >= 2018) + p.b_data * float(sig((year - 2023.5) / 0.8)) + p.b_reg * (year >= 2024)) + Hr  # ")
m = sub(m, "agg = dict(year=year, events=int(inv.sum()),", "agg = dict(year=year, events=int(inv.sum()), senior=int((inv & (self.rank <= 1)).sum()),")
m = sub(m, "'rank_gradient', 'growth_25_19', 'surge')", "'rank_gradient', 'senior_growth', 'senior_surge')")
m = sub(m, "    out['growth_25_19'] = ev[2025] / max(ev[2019], 1)\n    out['surge'] = (ev[2024] + ev[2025]) / max(ev[2022] + ev[2023], 1)\n",
        "    sn = {a['year']: a['senior'] for a in aggs}\n    out['senior_growth'] = sn[2025] / max(sn[2019], 1)\n    out['senior_surge'] = (sn[2024] + sn[2025]) / max(sn[2021] + sn[2023], 1)\n")
(H / 'model_v11.py').write_text(m)
s = (H / 'sweep_v10.py').read_text()
s = s.replace('from model_v10 import', 'from model_v11 import').replace("'model_v10.py', 'sweep_v10.py'", "'model_v11.py', 'sweep_v11.py'")
s = sub(s, "b_reg=(0.0, 1.0)),", "b_reg=(0.0, 1.0), b_senior=(0.0, 1.0)),")
(H / 'sweep_v11.py').write_text(s)
a = (H / 'abc_v10.py').read_text().replace('from model_v10 import', 'from model_v11 import').replace("'real_targets.json'", "'real_targets_senior.json'")
(H / 'abc_v11.py').write_text(a)
t = json.loads((H / 'results' / 'real_targets.json').read_text())['targets']
t.pop('growth_25_19'); t.pop('surge')
t['senior_growth'] = 181 / 45; t['senior_surge'] = (92 + 181) / (63 + 87)
(H / 'results' / 'real_targets_senior.json').write_text(json.dumps(dict(targets=t, label='Calibration; senior timing from data/senior_filings.csv'), indent=1))
print('generated', {k: round(v, 2) for k, v in t.items()})
