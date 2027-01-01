"""One-off generator: derive model_v9.py, sweep_v9.py, abc_v9.py from the v8b files."""
from pathlib import Path
H = Path(__file__).resolve().parent

def sub(s, old, new, count=1):
    assert s.count(old) >= 1, old
    return s.replace(old, new, count)

m = (H / 'model_v8b.py').read_text()
m = sub(m, '"""V8b:', '''"""V9 TOY: v8b plus economic fundamentals, leader age, a Mao-style insecurity rule and a shielded bus.

New rules:
  mao          performance insecurity: intensity rises with bad fundamentals, leader age and succession;
               targets are critics (latent candour) and heir-like figures; leader's people are shielded
               until visible as heirs
  bus_shield   owner's bus with: own appointees shielded until visible as heirs, heir threat growing with
               leader age, intensity responding to fundamentals
Fundamentals form was chosen AFTER seeing the 2024-25 surge: calibration, not prediction.

Original v8b docstring follows.
V8b:''')
m = sub(m, "RULES_B = ('null', 'bus_threat', 'bus_delivery', 'paranoid', 'stalin')",
'''RULES_B = ('null', 'bus_threat', 'bus_shield', 'mao', 'bus_delivery', 'paranoid', 'stalin')

# Official real GDP growth, %, approximate (NBS; verify before publication). 2026 is an assumption.
GDP = {2001: 8.3, 2002: 9.1, 2003: 10.0, 2004: 10.1, 2005: 11.4, 2006: 12.7, 2007: 14.2, 2008: 9.7, 2009: 9.4,
       2010: 10.6, 2011: 9.6, 2012: 7.9, 2013: 7.8, 2014: 7.4, 2015: 7.0, 2016: 6.8, 2017: 6.9, 2018: 6.7,
       2019: 6.0, 2020: 2.2, 2021: 8.4, 2022: 3.0, 2023: 5.2, 2024: 5.0, 2025: 5.0, 2026: 4.5}


PROMISE = 7.2   # % a year implied by the 18th Congress goal of doubling 2010 GDP by 2020


def stress(year):
    """Fundamentals gap known at the start of `year`: growth shortfall against the promise + land-receipt drop."""
    t = year - 1
    slow = max(0.0, PROMISE - GDP[t]) / 3.0
    peak = max(LAND[y] for y in range(2008, max(t, 2008) + 1))
    return slow + (peak - LAND[max(t, 2008)]) / peak


def age_term(year):
    return max(0, year - 1953 - 60) / 13.0''')
m = sub(m, "from model import rent_index,", "from model import LAND, rent_index,")
m = sub(m, "    g_cap: float = 5.0\n", '''    g_cap: float = 5.0
    # v9: fundamentals, age, critics, shield
    b_f: float = 1.0             # intensity response to fundamentals stress
    b_age: float = 1.0           # growth of replaceability threat with leader age
    a_crit: float = 1.5          # mao: weight on voiced criticism
    a_heir: float = 1.0          # mao: weight on heir salience
    a_shield: float = 1.5        # shield for leader's own people not yet visible as heirs
''')
m = sub(m, "self.talk = z(); self.corrupt = z(bool)", "self.talk = z(); self.corrupt = z(bool); self.candour = z()")
m = sub(m, "self.E[i] = 0.; self.corrupt[i] = False; self.talk[i] = 0.",
        "self.E[i] = 0.; self.corrupt[i] = False; self.talk[i] = 0.\n        self.candour[i] = r.normal() + 0.5 * (self.comp[i] - .7) / .17")
m = sub(m, "            if p.rule == 'bus_threat':\n", '''            F = stress(year); A = age_term(year)
            visible_heir = top2 & (self.talk > np.quantile(self.talk[top2], .9))
            shield = core & ~visible_heir
            if p.rule == 'mao':
                critic = self.candour * (0.5 + F + 2 * gap[self.org])
                logw = p.a_crit * critic + p.a_heir * succ_threat * (0.5 + A) - p.a_shield * shield
                g = (1 + p.b_f * F) * (1 + p.b_age * A) * (1 + p.s_succ * succession(year))
            elif p.rule == 'bus_shield':
                logw = p.a_succ * succ_threat * (1 + p.b_age * A) + p.a_clq * clq_member + p.w_deliv * 4 * gap[self.org] - p.a_shield * shield
                thr = float(np.mean(np.sort(succ_threat + clq_member)[-max(1, N // 50):]))
                g = (1 + p.s_succ * succession(year)) * (1 + p.b_f * F) * thr / max(self.ref.get('thr', thr), 1e-6)
            elif p.rule == 'bus_threat':
''')
m = sub(m, "if p.rule == 'bus_threat' and pol.any()", "if p.rule in ('bus_threat', 'bus_shield') and pol.any()")
(H / 'model_v9.py').write_text(m)

s = (H / 'sweep.py').read_text()
s = s.replace('from model_v8b import', 'from model_v9 import').replace("'model_v8b.py', 'sweep.py'", "'model_v9.py', 'sweep_v9.py'")
s = sub(s, "    'bus_delivery': dict(", '''    'bus_shield': dict(a_succ=(0.5, 4.0), succ_mix=(0.0, 1.0), s_succ=(0.0, 1.2), a_clq=(0.0, 4.0), w_size=(0.0, 1.0),
                       w_cohesion=(0.0, 1.0), w_resource=(0.0, 1.0), takedown=(0.0, 0.8), w_deliv=(0.0, 1.0),
                       talk_feedback=(0.0, 0.6), b_f=(0.0, 3.0), b_age=(0.0, 2.0), a_shield=(0.0, 3.0)),
    'mao': dict(b_f=(0.0, 3.0), b_age=(0.0, 2.0), s_succ=(0.0, 1.2), a_crit=(0.3, 2.5), a_heir=(0.2, 3.0),
                a_shield=(0.0, 3.0), succ_mix=(0.0, 1.0)),
    'bus_delivery': dict(''')
(H / 'sweep_v9.py').write_text(s)

a = (H / 'abc_fit.py').read_text().replace('from model_v8b import', 'from model_v9 import')
a = a.replace("ap.add_argument('--pseudo', type=int, default=200); a = ap.parse_args()",
              "ap.add_argument('--pseudo', type=int, default=200)\n    ap.add_argument('--drop', default='', help='comma list of statistics to leave out'); a = ap.parse_args()\n    global STATS\n    STATS = tuple(x for x in STATS if x not in a.drop.split(','))")
a = a.replace("(d / 'ABC_REPORT.md')", "suf = '_comparable' if a.drop else ''\n    (d / f'ABC_REPORT{suf}.md')").replace("(d / 'abc_results.json')", "(d / f'abc_results{suf}.json')")
(H / 'abc_v9.py').write_text(a)
print('generated')
