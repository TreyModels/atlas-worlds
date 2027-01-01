"""One-off generator: v10 = v9 plus a detection-capacity rival (no politics, no economy)."""
from pathlib import Path
H = Path(__file__).resolve().parent

def sub(s, old, new):
    assert old in s, old
    return s.replace(old, new, 1)

m = (H / 'model_v9.py').read_text()
m = sub(m, '"""V9 TOY:', '''"""V10 TOY: v9 plus rule 'capacity': purges are routine evidence-based discipline whose DETECTION capacity
rises (2018 National Supervisory Commission, big-data supervision from ~2023, 2024 revised disciplinary
regulation). No political layer and no economic driver. Dates chosen knowing the 2024-25 surge, the same
after-the-fact freedom the fundamentals rules had.

V9 TOY:''')
m = sub(m, "'stalin')\n", "'stalin', 'capacity')\n")
m = sub(m, "    # v9: fundamentals", '''    # v10: detection capacity
    b_nsc: float = 0.3
    b_data: float = 0.5
    b_reg: float = 0.3
    # v9: fundamentals''')
m = sub(m, "        wr = np.exp(p.a_c", '''        if p.rule == 'capacity' and year >= CAMPAIGN_START:
            Hr *= 1 + p.b_nsc * (year >= 2018) + p.b_data * float(sig((year - 2023.5) / 0.8)) + p.b_reg * (year >= 2024)
        wr = np.exp(p.a_c''')
m = sub(m, "year >= CAMPAIGN_START and p.rule != 'null':", "year >= CAMPAIGN_START and p.rule not in ('null', 'capacity'):")
(H / 'model_v10.py').write_text(m)

s = (H / 'sweep_v9.py').read_text()
s = s.replace('from model_v9 import', 'from model_v10 import').replace("'model_v9.py', 'sweep_v9.py'", "'model_v10.py', 'sweep_v10.py'")
s = sub(s, "    'bus_delivery': dict(", "    'capacity': dict(b_nsc=(0.0, 0.8), b_data=(0.0, 1.5), b_reg=(0.0, 1.0)),\n    'bus_delivery': dict(")
(H / 'sweep_v10.py').write_text(s)
(H / 'abc_v10.py').write_text((H / 'abc_v9.py').read_text().replace('from model_v9 import', 'from model_v10 import'))
print('generated')
