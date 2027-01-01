"""One-off generator: v12 = v11 plus a backlog of former officials whose old files can be reopened."""
from pathlib import Path
H = Path(__file__).resolve().parent

def sub(s, old, new):
    assert old in s, old
    return s.replace(old, new, 1)

FORMER = '''
    def _former(self, year, g, clq, root, gap, fell_org_org, served_logw, served_pol):
        """Investigations of former (retired) officials. Each rule uses its own logic and its own timing;
        no new dated shock is added. Weights are scaled against serving officials, times h_former."""
        p = self.p; q = self.pool
        if q is None or not len(q['pid']):
            return None
        q = {k: v[year - q['exit_year'] <= p.lookback] for k, v in q.items()}
        n = len(q['pid']); r = self.rng['former']
        Hr = p.h_pre if year < CAMPAIGN_START else p.h_routine * (0.3 + 0.7 * ramp(year))
        Hr = np.full(n, Hr)
        if p.rule == 'capacity' and year >= CAMPAIGN_START:
            gain = p.b_nsc * (year >= 2018) + p.b_data * float(sig((year - 2023.5) / 0.8)) + p.b_reg * (year >= 2024)
            Hr = Hr * (1 + gain * np.where(q['rank'] <= 1, p.b_senior, 1.0))
        h_rout = np.clip(p.h_former * Hr * np.exp(p.a_c * q['E']) / np.exp(p.a_c * self.E).mean(), 0, .5)
        h_pol = np.zeros(n)
        rival = (q['faction'] >= 1) & (q['faction'] <= 4); core = q['faction'] == 0
        recent = self.fallen.get(year - 1, set()) | self.fallen.get(year - 2, set())
        patron_fell = np.isin(q['patron'], list(recent)) if recent else np.zeros(n, bool)
        if served_logw is not None:
            F = stress(year); temp = np.exp(p.g_trend * max(0, year - CAMPAIGN_START))
            slot = self._slot(q['patron'])
            if p.rule in ('bus_threat', 'bus_shield'):
                s = np.maximum(slot, 0); size = np.bincount(root, minlength=p.n)
                cq = np.where(slot >= 0, clq[root[s]] * (size[root[s]] >= 3), 0.0)
                logw = p.a_clq * cq + p.w_deliv * 4 * gap[q['org']] - (p.a_shield * core if p.rule == 'bus_shield' else 0.0)
            elif p.rule == 'mao':
                logw = p.a_crit * q['candour'] * (0.5 + F + 2 * gap[q['org']]) - p.a_shield * core
            elif p.rule == 'bus_delivery':
                fail = gap[q['org']] > 0
                logw = p.a_c * q['E'] * (p.tol + (1 - p.tol) * fail) + p.a_d * gap[q['org']] + p.a_pf * patron_fell
            elif p.rule == 'paranoid':
                sigl = -q['loyal'] + r.normal(0, p.sig_noise * temp, n)
                logw = p.a_c_weak * q['E'] + p.a_rank * (q['rank'] == 0) * (1 + p.s_succ * succession(year)) + p.a_sig * sigl / temp
            else:  # stalin
                cons = ((self.faction >= 1) & (self.faction <= 4)).sum() / self.rival_initial
                logw = p.a_f * rival * cons - p.a_core * core + p.a_n * np.log1p(fell_org_org[q['org']] + patron_fell)
            m = served_logw.max()
            h_pol = np.clip(p.h_former * p.pol_rate * g * np.exp(logw - m) / np.exp(served_logw - m).mean(), 0, .6)
        pol = r.random(n) < h_pol
        if p.rule in ('bus_threat', 'bus_shield') and served_pol.any() and p.takedown > 0:
            pol |= np.isin(q['patron'], self.pid[served_pol]) & (r.random(n) < p.takedown)
        inv = pol | (r.random(n) < h_rout)
        q['_inv'] = inv; q['_pol'] = pol
        return q

    def cv_score(self):'''

m = (H / 'model_v11.py').read_text()
m = sub(m, '"""V11 TOY:', '''"""V12 TOY: v11 plus a BACKLOG. Retired officials stay investigable for `lookback` years with their
accumulated exposure; h_former scales their hazard against serving officials.

V11 TOY:''')
m = sub(m, "    b_senior: float = 0.5\n", "    b_senior: float = 0.5\n    h_former: float = 0.5\n    lookback: float = 12.0\n")
m = sub(m, "'signal', 'talk')", "'signal', 'talk', 'former')")
m = sub(m, "        self.ref = {}\n", "        self.ref = {}\n        self.pool = None\n")
m = sub(m, "\n    def cv_score(self):", FORMER)
m = sub(m, "        if year == CAMPAIGN_START - 1:\n", '''        served_logw = logw if (year >= CAMPAIGN_START and p.rule not in ('null', 'capacity')) else None
        fo = self._former(year, g, clq, root, gap, np.bincount(self.org[self.inv_prev], minlength=p.orgs), served_logw, pol)
        former_ids = set()
        if fo is not None:
            fi = fo['_inv']; nf = len(fi); former_ids = set(fo['pid'][fi].tolist())
            former_patrons = set(fo['patron'][fi].tolist()) - {-1}
            add = dict(pid=fo['pid'], rank=fo['rank'], org=fo['org'], sector=fo['sector'], event=fi, political=fo['_pol'],
                       phd=fo['phd'], prominent=self.org_prominent[fo['org']], cv=fo['cv'], post2012=fo['entry_year'] >= CAMPAIGN_START,
                       months_in_seat=12 * (year - fo['seat_start']) + 6,
                       fell_org_prev=np.bincount(self.org[self.inv_prev], minlength=p.orgs)[fo['org']].astype(float),
                       appointed_this_year=np.zeros(nf, bool), _corrupt=fo['E'] > 0, _faction=fo['faction'])
            for k, v in add.items():
                rec[k] = np.concatenate([rec[k], v])
            agg['events'] += int(fi.sum()); agg['political'] += int(fo['_pol'].sum())
            agg['senior'] += int((fi & (fo['rank'] <= 1)).sum()); agg['former'] = int(fi.sum())
            self.pool = {k: v[~fi] for k, v in fo.items() if not k.startswith('_')}
        else:
            former_patrons = set()
        if year == CAMPAIGN_START - 1:
''')
m = sub(m, "        self.org_rate = np.bincount", "        self.fallen[year] |= former_ids; self.patrons_of_fallen |= former_patrons\n        self.org_rate = np.bincount")
m = sub(m, "        for i in np.flatnonzero(inv | retire):\n", '''        if retire.any():
            new = dict(pid=self.pid, rank=self.rank, org=self.org, sector=self.sector, faction=self.faction, patron=self.patron,
                       E=self.E, loyal=self.loyal, candour=self.candour, phd=self.phd, cv=cv, entry_year=self.entry_year,
                       seat_start=self.seat_start, exit_year=np.full(N, year))
            new = {k: v[retire].copy() for k, v in new.items()}
            self.pool = new if self.pool is None else {k: np.concatenate([self.pool[k], new[k]]) for k in new}
        for i in np.flatnonzero(inv | retire):
''')
(H / 'model_v12.py').write_text(m)
s = (H / 'sweep_v11.py').read_text()
s = s.replace('from model_v11 import', 'from model_v12 import').replace("'model_v11.py', 'sweep_v11.py'", "'model_v12.py', 'sweep_v12.py'")
s = sub(s, "SHARED = dict(", "SHARED = dict(h_former=(0.1, 1.5), lookback=(5.0, 20.0), ")
(H / 'sweep_v12.py').write_text(s)
(H / 'abc_v12.py').write_text((H / 'abc_v11.py').read_text().replace('from model_v11 import', 'from model_v12 import'))
(H / 'summarize_v12.py').write_text((H / 'summarize_v11.py').read_text().replace('abc_v11', 'abc_v12').replace('v11toy', 'v12toy').replace("'a_shield','succ_mix')", "'a_shield','succ_mix','h_former','lookback')"))
print('generated')
