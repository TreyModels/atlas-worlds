"""Build nodes / edges / events / person_year tables from cached ccporg.org JSON.
Only reads raw/ (no network). Run: venv python -I build_tables.py
"""
import json, hashlib, re, os, calendar, collections, datetime as dt
import pandas as pd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
RAW = os.path.join(BASE, 'raw'); OUT = os.path.join(BASE, 'data')
SNAP = '2026-12-07'   # site "as of" date of all files
H = lambda u: os.path.join(RAW, hashlib.sha1(u.encode()).hexdigest()[:16] + '.body')
J = lambda u: json.load(open(H(u), encoding='utf8'))

net = J('https://ccporg.org/net.json')
evj = J('https://ccporg.org/events.json')
tk = J('https://ccporg.org/tiaokuai.json')

# ---------- persons from shards ----------
SH = {}
EV = {}
for i in range(256):
    d = J(f'https://ccporg.org/firstscreen/direct-{i:03d}.json')
    for pid, v in d['people'].items():
        best = None
        for ed, x in v.items():
            p = x['person']
            for e in p['events']:
                EV[e['id']] = e
            if best is None or len(p['cv']) > len(best['cv']):
                best = p
        SH[pid] = best
for e in evj['events']:
    EV[e['id']] = e   # events.json version carries rank fields
print('shard persons', len(SH), 'events', len(EV))

# ---------- event ledger (investigation / sanction / judicial kept separate) ----------
rows = []
for e in EV.values():
    rows.append(dict(event_id=e['id'], pid=e['pid'], name=e['name'], date=e['date'], published_date=e['date'],
                     direction=e['dir'], type=e['type'], office=e.get('office', ''), region=e.get('region', ''),
                     rank=e.get('rank', ''), cls=e.get('cls', ''), prev_post=e.get('prev', ''), prev_start=e.get('prevStart', ''),
                     pending_notice=e.get('pending', ''), source_url=e.get('url', '')))
ledger = pd.DataFrame(rows).sort_values(['date', 'event_id'])
ledger.to_csv(f'{OUT}/events_ledger.csv', index=False)
print(ledger.groupby([ledger.date.str[:4], 'type']).size())

# ---------- helpers ----------
PROV = ['北京', '天津', '上海', '重庆', '河北', '山西', '辽宁', '吉林', '黑龙江', '江苏', '浙江', '安徽', '福建', '江西', '山东', '河南', '湖北', '湖南',
        '广东', '海南', '四川', '贵州', '云南', '陕西', '甘肃', '青海', '内蒙古', '广西', '西藏', '宁夏', '新疆']
def province_of(text):
    best = None
    for p in PROV:
        k = text.find(p)
        if k >= 0 and (best is None or k < best[0]): best = (k, p)
    return best[1] if best else ''
def sector_of(text):
    if re.search(r'(?<!退役)军区|战区|武警|部队|军委|(?<![退役])军事|海军|空军|陆军|火箭军|联勤|警备区', text): return 'PLA'
    if re.search(r'政法|公安|法院|检察|司法|国家安全|监狱|信访', text): return 'political_legal'
    if re.search(r'纪委|监委|纪检|监察委|巡视', text): return 'discipline'
    if re.search(r'银行|金融|证券|保险|证监|外汇|信托|基金|财政|财务', text): return 'finance'
    if re.search(r'公司|集团|国资|国有资产|总厂|有限|企业|控股', text): return 'SOE'
    return 'party_state_other'
LADDER = [
    (6, r'政治局|国务院总理|国务院副总理|国务委员|书记处书记'),
    (5, r'(?<![副])省(?:人大常委会主任|政协主席)|(?<![副助])部长|(?<![副])省委书记|(?<![副])省长|(?<![副])自治区(?:党委)?书记|自治区(?:人民政府)?主席|(?:北京|上海|天津|重庆)市(?:委书记|长)'),
    (4, r'省(?:政协|人大常委会)?(?:副主席|副主任)|副部长|副省长|省委副书记|省委常委|自治区(?:党委)?副书记|部长助理|(?:北京|上海|天津|重庆)市(?:副市长|委副书记|委常委)'),
    (3, r'(?<![副])(?:地委书记|市委书记|市长|厅长|巡视员|州长|盟长)|(?<![副])局长'),
    (2, r'副市长|副厅长|副局长|市委副书记|市委常委|副巡视员|副秘书长|县委书记|县长|区长|区委书记|副州长|副主任'),
]
def level_of(text):
    for lv, rx in LADDER:
        if re.search(rx, text): return lv
    return 1
def ym(s):
    return (int(s[:4]), int(s[5:7])) if s and len(s) >= 7 else None

# ---------- latest events per person ----------
ledger['year'] = ledger.date.str[:4].astype(int)
inv = ledger[ledger.type == '被查'].groupby('pid').date.min()
san = ledger[ledger.type == '处分'].groupby('pid').date.min()
jud = ledger[ledger.type == '司法'].groupby('pid').date.min()
lat = ledger.sort_values('date').groupby('pid').tail(1).set_index('pid')
first_app = ledger[ledger.direction == 'in'].sort_values('date').groupby('pid').head(1).set_index('pid')
ev_url = ledger.sort_values('date').groupby('pid').source_url.last()

# tiaokuai system label
sysmap = {pid: v.get('ms', '') for pid, v in tk['people'].items()}
provmap = {pid: v.get('mp', '') for pid, v in tk['people'].items()}

# ---------- node universe ----------
names = {}
for a, l in net['net'].items():
    for e in l: names[e['p']] = e['n']
for pid, p in SH.items(): names[pid] = p['name']
for pid, r in lat.iterrows(): names[pid] = r['name']
onstage = set(net['net'].keys())
allpids = set(names) | set(lat.index)

def cv_rows(pid):
    p = SH.get(pid)
    return p['cv'] if p else []

EDU_RX = re.compile(r'学生|毕业|大学|学院|研究生|党校|学习')
nrows = []
for pid in sorted(allpids):
    cv = cv_rows(pid)
    b = [r for r in cv if r[3] == 'b' and r[0]]
    edu = sorted({re.sub(r'^任', '', r[2])[:60] for r in cv if EDU_RX.search(r[2]) and re.search(r'学生|毕业|研究生', r[2])})[:4]
    posts = [f"{r[0][:7]}~{r[1][:7] if r[1] else ''} {r[2][:70]}" for r in b][-6:]
    L = lat.loc[pid] if pid in lat.index else None
    status = 'no_event_recorded'
    if pid in inv.index: status = 'investigated'
    elif pid in san.index or pid in jud.index: status = 'sanction_or_judicial_only'
    elif L is not None and L['direction'] == 'in': status = 'appointed_no_fall_recorded'
    last_text = b[-1][2] if b else (L['office'] if L is not None else '')
    nrows.append(dict(
        id=pid, name=names.get(pid, ''), type='person',
        rank_latest_event=L['rank'] if L is not None else '', rank_event_date=L['date'] if L is not None else '',
        province=(L['region'] if L is not None and L['region'] else provmap.get(pid, '') or province_of(last_text)),
        system_tiaokuai=sysmap.get(pid, ''), sector_rule=sector_of(last_text),
        latest_post=(L['office'] if L is not None else (b[-1][2][:100] if b else '')),
        recent_posts_with_dates=' | '.join(posts), education_cv=' | '.join(edu),
        birth_year='', faction='', faction_source='',
        investigation_date=inv.get(pid, ''), sanction_date=san.get(pid, ''), judicial_date=jud.get(pid, ''),
        status=status, onstage_in_net=pid in onstage, has_cv=len(cv) > 0, n_cv_rows=len(cv),
        gender=(ledger[ledger.pid == pid].iloc[0:0].shape[0] and '' or ''),
        source_url=ev_url.get(pid, '') or f'https://ccporg.org/?sel={pid}',
        site_person_url=f'https://ccporg.org/?sel={pid}', record_published_date=SNAP, published_basis='site_snapshot_asof'))
nodes = pd.DataFrame(nrows)
g = {}
for e in EV.values(): g[e['pid']] = e.get('g', '')
nodes['gender'] = nodes.id.map(g).fillna('')
nodes.to_csv(f'{OUT}/nodes.csv', index=False)
print('nodes', len(nodes), nodes.status.value_counts().to_dict())

# ---------- edges ----------
UR = re.compile(r'^(.*) (\d{4})\.(\d{2})–(\d{4})\.(\d{2})\((\d+)月\)$')
def explicit_bounds(pid):
    s, e_ = set(), set()
    for r in cv_rows(pid):
        if r[3] != 'b' or not r[0]: continue
        s.add(r[0][:7])
        if r[1]: e_.add(r[1][:7])
    return s, e_
EB = {}
def eb(pid):
    if pid not in EB: EB[pid] = explicit_bounds(pid)
    return EB[pid]

pairs = {}
for a, l in net['net'].items():
    for e in l:
        b = e['p']; k = tuple(sorted([a, b]))
        pairs.setdefault(k, []).append((a, e))
erows, rrows = [], []
for (x, y), lst in pairs.items():
    a, e = lst[0]
    b = e['p']
    base = dict(source=min(a, b), target=max(a, b))
    base['source'], base['target'] = x, y
    url = f'https://ccporg.org/?sel={x}'
    if e.get('rm') or e.get('rc'):
        for r in e.get('rm', []):
            rrows.append(dict(**base, relation_type='rumor', sign=r['s'], rumor_type=r['t'], rumor_source_level=r['lv'], channel=r['ch'], evidence_url=r['url'], quote=r['q']))
        if e.get('rc'): rrows.append(dict(**base, relation_type='rumor_circle', sign='', rumor_type='', rumor_source_level='', channel='', evidence_url=url, quote=str(e['rc'])[:200]))
    has_rumor = bool(e.get('rm') or e.get('rc'))
    if e.get('m', 0) >= 1:
        for u in e.get('u', []):
            mm = UR.match(u)
            if not mm: continue
            unit, y1, m1, y2, m2, n = mm.groups()
            start = f'{y1}-{m1}-01'; end = f'{y2}-{m2}-{calendar.monthrange(int(y2), int(m2))[1]:02d}'
            sx, ex = eb(x); sy, ey = eb(y)
            s_ok = f'{y1}-{m1}' in sx or f'{y1}-{m1}' in sy
            e_ok = f'{y2}-{m2}' in ex or f'{y2}-{m2}' in ey
            ongoing = (int(y2), int(m2)) >= (2026, 11)
            erows.append(dict(**base, person_a=x, person_b=y, relation_type='co_service', unit=unit,
                              service_start=start, service_end=end, months=int(n), end_imputed=not (e_ok and not ongoing),
                              start_explicit=s_ok, end_explicit_in_cv=e_ok, end_open_clipped_to_snapshot=ongoing,
                              level=e.get('lv', ''), grade=e.get('g', ''), concurrent_merged=bool(e.get('jz')),
                              has_rumor_on_pair=has_rumor, derived=True,
                              derivation_rule='site-derived: overlapping tenure in same unit (concurrent posts merged, <3 months ignored); A=same unit both leaders >=12m, B=same superior unit >=12m',
                              verified=bool(s_ok and not has_rumor), source_published=SNAP, published_basis='site_snapshot_asof',
                              source_url=url, evidence_url=url))
    for rel, key in (('succession', 'ho'), ('follow_transfer', 'fo'), ('schoolmate', 'sc'), ('native_place', 'na')):
        if e.get(key):
            erows.append(dict(**base, person_a=x, person_b=y, relation_type=rel, unit=(e.get('u') or [''])[0] if rel in ('succession', 'follow_transfer') else '',
                              service_start='', service_end='', months='', end_imputed='', start_explicit='', end_explicit_in_cv='', end_open_clipped_to_snapshot='',
                              level=e.get('lv', ''), grade=e.get('g', ''), concurrent_merged='', has_rumor_on_pair=has_rumor, derived=True,
                              derivation_rule={'ho': 'site-derived: same post handover within 6 months', 'fo': 'site-derived: entered same unit within 24 months after the other',
                                               'sc': 'site-derived: same school overlapping years', 'na': 'site-derived: same native place'}[key],
                              verified='', source_published=SNAP, published_basis='site_snapshot_asof', source_url=url, evidence_url=url))
    if e.get('m', 0) == 0 and e.get('mr', 0) > 0:
        erows.append(dict(**base, person_a=x, person_b=y, relation_type='brief_overlap', unit='', service_start='', service_end='', months='', end_imputed='', start_explicit='',
                          end_explicit_in_cv='', end_open_clipped_to_snapshot='', level=e.get('lv', ''), grade='', concurrent_merged='', has_rumor_on_pair=has_rumor, derived=True,
                          derivation_rule='site-derived: same unit overlap under 3 months (not counted as co-service)', verified='', source_published=SNAP,
                          published_basis='site_snapshot_asof', source_url=url, evidence_url=url))
edges = pd.DataFrame(erows)
edges.to_csv(f'{OUT}/edges.csv', index=False)
pd.DataFrame(rrows).to_csv(f'{OUT}/edges_rumor_excluded.csv', index=False)
cs = edges[edges.relation_type == 'co_service']
print('edge rows', len(edges), edges.relation_type.value_counts().to_dict(), 'rumor rows', len(rrows))
print('co_service rows', len(cs), 'verified', int(cs.verified.sum()), 'end explicit', int((~cs.end_imputed.astype(bool)).sum()), 'start explicit', int(cs.start_explicit.sum()))
# adapter-compatible export
ad = cs[['person_a', 'person_b', 'relation_type', 'service_start', 'service_end', 'source_published', 'source_url', 'end_imputed', 'verified']]
ad.to_csv(f'{OUT}/edges_adapter_format.csv', index=False)

# ---------- person_year ----------
py = []
inv_year = {p: int(d[:4]) for p, d in inv.items()}
for pid in sorted(allpids):
    cv = cv_rows(pid)
    b = sorted([r for r in cv if r[3] == 'b' and r[0]], key=lambda r: r[0])
    c = sorted([r for r in cv if r[3] == 'c' and r[0]], key=lambda r: r[0])
    if not b and not c: continue
    ever = [r for r in b if not re.search(r'学生|学习|培训|进修', r[2])]
    # level history
    lv_by_start = [(r[0][:4], level_of(r[2])) for r in ever]
    pre = [l for y, l in lv_by_start if int(y) <= 2012]; post = [l for y, l in lv_by_start if int(y) >= 2013]
    if pre and post: promoted = int(max(post) > max(pre))
    elif pre and not post: promoted = 0
    else: promoted = ''
    # last explicit position end (leave observation)
    last_c_end = c[-1][1] if c and c[-1][1] else ''
    first_start = min([r[0] for r in ever], default='')
    L = lat.loc[pid] if pid in lat.index else None
    status = nodes.set_index('id').status.get(pid, '') if False else None
    for yr in range(2012, 2027):
        mid = f'{yr}-07-01'
        cur = [r for r in ever if r[0] <= mid and (not r[1] or r[1] >= mid)]
        cur = sorted(cur, key=lambda r: r[0])
        txt = cur[-1][2] if cur else ''
        txt = re.sub(r'^任', '', txt)
        in_career = bool(first_start) and first_start[:4] <= str(yr)
        rank = ''
        if L is not None and yr >= 2025:
            # rank at the person's event(s) in that year, from site rank field
            ry = ledger[(ledger.pid == pid) & (ledger.year == yr) & (ledger['rank'] != '')]
            if len(ry): rank = ry.sort_values('date').iloc[-1]['rank']
        ev_inv = ''
        if yr >= 2025:
            ev_inv = 1 if inv_year.get(pid) == yr else 0
        cens = ''
        if in_career:
            if pid in inv_year and yr > inv_year[pid]: cens = 1
            elif last_c_end and last_c_end[:4] < str(yr): cens = 1
            else: cens = 0
        py.append(dict(person_id=pid, year=yr, name=names.get(pid, ''), rank=rank, sector=sector_of(txt) if txt else '',
                       province=province_of(txt) if txt else '', org=txt[:90], org_basis='cv_post_covering_1_July' if txt else '',
                       faction='', faction_source='', promoted_after_2012=promoted, promoted_basis='keyword_level_ladder_heuristic' if promoted != '' else '',
                       patron_id='', event_investigated=ev_inv, event_status=('investigated' if ev_inv == 1 else 'no_event_recorded' if ev_inv == 0 else ''),
                       censored=cens, censored_basis=('after_investigation' if cens == 1 and pid in inv_year and yr > inv_year[pid] else 'cv_last_segment_ended' if cens == 1 else ''),
                       in_event_ledger=pid in lat.index, published_basis='site_snapshot_asof', record_published_date=SNAP))
pydf = pd.DataFrame(py)
pydf.to_csv(f'{OUT}/person_year.csv', index=False)
print('person_year rows', len(pydf), 'persons', pydf.person_id.nunique())

# ---------- investigation timing ----------
trows = []
for pid, d in inv.items():
    cv = [r for r in cv_rows(pid) if r[3] == 'b' and r[0] and r[0] <= d and not re.search(r'学生|学习|培训|进修', r[2])]
    if not cv: continue
    r = sorted(cv, key=lambda r: r[0])[-1]
    s = ym(r[0]); t = ym(d)
    trows.append(dict(person_id=pid, name=names.get(pid, ''), investigation_date=d, post_at_fall=r[2][:90], post_start=r[0][:7],
                      months_post_start_to_investigation=(t[0] - s[0]) * 12 + t[1] - s[1],
                      start_is_event_date=bool(r[0][:7] >= '2025-01'),
                      sector=sector_of(r[2]), province=province_of(r[2]), promoted_after_2012=pydf[(pydf.person_id == pid)].promoted_after_2012.iloc[0] if (pydf.person_id == pid).any() else ''))
pd.DataFrame(trows).to_csv(f'{OUT}/appointment_to_investigation.csv', index=False)
print('timing rows', len(trows))
