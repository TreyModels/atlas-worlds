"""One-off generator: v13 = v12 plus rule 'bus_trust' (owner, 8 Dec 2026): good-faith trust, hidden defects,
discoveries that astound, and a CCDI with limited knowledge and manpower. No dated inputs in the new rule."""
from pathlib import Path
H = Path(__file__).resolve().parent

def sub(s, old, new):
    assert old in s, old
    return s.replace(old, new, 1)

m = (H / 'model_v12.py').read_text()
m = sub(m, '"""V12 TOY:', '''"""V13 TOY: adds 'bus_trust'. The leader extends good-faith trust to the replaced cohort. Corruption diverts a
share of each unit's work into hidden defects, which surface by chance and in proportion to their size. When
the diverted share he sees exceeds what he expected, trust falls (more than proportionally if it astounds),
and the eye opens on the failed unit, its system, then everyone, including former officials. CCDI holds a
file on a corrupt act only with probability `know` and can run at most `k_max` of officials a year (more as
distrust rises). Nothing in this rule is dated.

V12 TOY:''')
m = sub(m, "'stalin', 'capacity')", "'stalin', 'capacity', 'bus_trust')")
m = sub(m, "    h_former: float = 0.5\n", '''    h_former: float = 0.5
    # v13 bus_trust
    know: float = 0.4
    k_max: float = 0.03
    k_surge: float = 0.5
    prior_div: float = 0.03
    div_share: float = 0.2
    lr: float = 0.3
    astound: float = 1.5
    q_reveal: float = 0.3
    a_fail: float = 3.0
    a_chain: float = 1.0
    a_gen: float = 1.0
''')
m = sub(m, "'talk', 'former')", "'talk', 'former', 'trust')")
m = sub(m, "        self.pool = None\n", '''        self.pool = None
        self.defect = np.zeros(p.orgs); self.belief = p.prior_div; self.distrust = 0.0
        self.revealed = np.zeros(p.orgs, bool); self.file = np.zeros(N)
''') if "N = p.n\n" in m else m
m = sub(m, "        self.E[i] = 0.; self.corrupt[i] = False;", "        if hasattr(self, 'file'): self.file[i] = 0.\n        self.E[i] = 0.; self.corrupt[i] = False;")
m = sub(m, "        # --- routine enforcement (shared) ---\n", '''        if p.rule == 'bus_trust':
            rt = self.rng['trust']
            self.file += self.corrupt & (rt.random(N) < p.know)
            div_o = p.div_share * np.bincount(self.org, self.corrupt.astype(float), p.orgs) / w
            self.defect = 0.85 * self.defect + div_o
            self.revealed = np.zeros(p.orgs, bool)
            if year >= CAMPAIGN_START:
                self.revealed = rt.random(p.orgs) < np.minimum(1, p.q_reveal * self.defect ** 2 / 4)
                if self.revealed.any():
                    seen = float(np.mean(0.15 * self.defect[self.revealed]))       # diverted share visible in the failed work
                    x = max(0.0, seen - p.prior_div) / p.prior_div           # how far it exceeds what he expected
                    self.distrust = float(min(5.0, self.distrust + p.lr * x ** p.astound * 0.5))   # cumulative
                    self.defect[self.revealed] = 0.0
        # --- routine enforcement (shared) ---
''')
m = sub(m, "            if p.rule == 'mao':\n", '''            if p.rule == 'bus_trust':
                sec_fail = np.isin(self.sector, np.unique(self.org_sector[self.revealed]))
                trusted = (self.entry_year >= CAMPAIGN_START) * max(0.0, 1 - self.distrust)
                logw = (p.a_fail * self.revealed[self.org] + p.a_chain * sec_fail * min(1.0, self.distrust)
                        + p.a_succ * succ_threat / max(succ_threat.max(), 1e-9) - p.a_shield * trusted)
                g = self.distrust * (1 + p.a_gen) + float(self.revealed.mean()) * 5
            elif p.rule == 'mao':
''')
m = sub(m, "        inv = pol | (self.rng['enforce'].random(N) < h_routine)\n", '''        inv = pol | (self.rng['enforce'].random(N) < h_routine)
        if p.rule == 'bus_trust':
            usable = (self.file > 0) | self.revealed[self.org]        # a case needs a file, or an audit of failed work
            inv &= usable; pol &= usable
''')
m = sub(m, "        former_ids = set()\n        if fo is not None:\n", '''        former_ids = set()
        if p.rule == 'bus_trust':
            slots = int(p.k_max * N * (1 + p.k_surge * min(self.distrust, 3.0)))
            nf_inv = int(fo['_inv'].sum()) if fo is not None else 0
            total = int(inv.sum()) + nf_inv
            if total > slots:                                          # manpower limit
                keep = slots / total; rt = self.rng['trust']
                inv &= rt.random(N) < keep; pol &= inv
                if fo is not None:
                    fo['_inv'] &= rt.random(len(fo['_inv'])) < keep; fo['_pol'] &= fo['_inv']
            rec['event'] = inv.copy(); rec['political'] = pol.copy()
            agg.update(events=int(inv.sum()), political=int(pol.sum()), senior=int((inv & (self.rank <= 1)).sum()))
        agg['distrust'] = self.distrust
        if fo is not None:
''')
m = sub(m, "            elif p.rule == 'mao':\n                logw = p.a_crit * q['candour']", '''            elif p.rule == 'bus_trust':
                sec_fail = np.isin(q['sector'], np.unique(self.org_sector[self.revealed]))
                trusted = (q['entry_year'] >= CAMPAIGN_START) * max(0.0, 1 - self.distrust)
                logw = p.a_fail * self.revealed[q['org']] + p.a_chain * sec_fail * min(1.0, self.distrust) - p.a_shield * trusted
            elif p.rule == 'mao':
                logw = p.a_crit * q['candour']''')
m = sub(m, "        inv = pol | (r.random(n) < h_rout)\n", '''        inv = pol | (r.random(n) < h_rout)
        if p.rule == 'bus_trust':
            usable = (q['file'] > 0) | self.revealed[q['org']]
            inv &= usable; pol &= usable
''')
m = sub(m, "seat_start=self.seat_start, exit_year=np.full(N, year))", "seat_start=self.seat_start, exit_year=np.full(N, year), file=self.file)")
(H / 'model_v13.py').write_text(m)

s = (H / 'sweep_v12.py').read_text()
s = s.replace('from model_v12 import', 'from model_v13 import').replace("'model_v12.py', 'sweep_v12.py'", "'model_v13.py', 'sweep_v13.py'")
s = sub(s, "    'bus_delivery': dict(", '''    'bus_trust': dict(know=(0.05, 0.9), k_max=(0.01, 0.06), k_surge=(0.0, 2.0), prior_div=(0.01, 0.06), div_share=(0.1, 0.35),
                      lr=(0.05, 0.8), astound=(1.0, 3.0), q_reveal=(0.02, 0.8), a_fail=(1.0, 5.0), a_chain=(0.0, 2.0),
                      a_gen=(0.0, 2.0), a_shield=(0.0, 3.0), a_succ=(0.0, 3.0)),
    'bus_delivery': dict(''')
(H / 'sweep_v13.py').write_text(s)
(H / 'abc_v13.py').write_text((H / 'abc_v12.py').read_text().replace('from model_v12 import', 'from model_v13 import'))
(H / 'summarize_v13.py').write_text((H / 'summarize_v12.py').read_text().replace('abc_v12', 'abc_v13').replace('v12toy', 'v13toy')
    .replace("for x in ('capacity',", "for x in ('bus_trust','capacity',").replace("'h_former','lookback')", "'h_former','lookback','know','k_max','k_surge','prior_div','div_share','lr','astound','q_reveal')"))
print('generated')
