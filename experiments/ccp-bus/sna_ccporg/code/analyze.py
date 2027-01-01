"""Network analysis of the ccporg.org co-service graph. Reads data/*.csv, writes data/analysis_*.{json,csv}, figs/, GraphML."""
import json, os, random, collections, math
import numpy as np, pandas as pd, networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif']=['PingFang SC','Arial Unicode MS','Heiti TC','DejaVu Sans']; plt.rcParams['axes.unicode_minus']=False

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = f'{BASE}/data'; FIG = f'{BASE}/figs'; os.makedirs(FIG, exist_ok=True)
rng = random.Random(20261208); nrng = np.random.default_rng(20261208)
nodes = pd.read_csv(D + '/nodes.csv', dtype=str, keep_default_na=False)
edges = pd.read_csv(D + '/edges.csv', dtype=str, keep_default_na=False)
N = nodes.set_index('id')
R = {}

def collapse(df):
    df = df.copy(); df['months'] = df.months.astype(float)
    g = df.groupby(['person_a', 'person_b']).agg(w=('months', 'sum'), n_units=('unit', 'count'), first_start=('service_start', 'min'),
                                                 last_end=('service_end', 'max'), levels=('level', lambda s: ','.join(sorted(set(s)))),
                                                 any_end_imputed=('end_imputed', lambda s: (s == 'True').any())).reset_index()
    return g
cs = edges[(edges.relation_type == 'co_service') & (edges.verified == 'True')]
strict = cs[cs.end_imputed == 'False']
def mk(df):
    c = collapse(df); G = nx.Graph()
    for r in c.itertuples():
        G.add_edge(r.person_a, r.person_b, w=r.w, n_units=r.n_units, first_start=r.first_start, last_end=r.last_end, levels=r.levels, any_end_imputed=bool(r.any_end_imputed))
    return G
G_s = mk(strict); G_l = mk(cs)   # strict (explicit end only) ; lenient (verified, imputed ends allowed)
for G in (G_s, G_l):
    for n in G: G.nodes[n]['name'] = N.name.get(n, '')

def desc(G, label):
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    deg = np.array([d for _, d in G.degree()])
    on = [n for n in G if N.onstage_in_net.get(n) == 'True']
    return dict(label=label, nodes=G.number_of_nodes(), edges=G.number_of_edges(), density=nx.density(G), components=len(comps),
                giant=len(comps[0]), giant_share=len(comps[0]) / G.number_of_nodes(), second=len(comps[1]) if len(comps) > 1 else 0,
                mean_degree=float(deg.mean()), median_degree=float(np.median(deg)), max_degree=int(deg.max()),
                degree_quantiles={q: float(np.quantile(deg, q / 100)) for q in (50, 75, 90, 99)}, onstage_nodes=len(on),
                transitivity=nx.transitivity(G), degree_assortativity=nx.degree_assortativity_coefficient(G))
R['descriptives'] = [desc(G_s, 'strict_explicit_end'), desc(G_l, 'lenient_imputed_ends_allowed')]
print(json.dumps(R['descriptives'], indent=1))
G = G_s   # primary graph

# ---- centrality
deg_c = nx.degree_centrality(G)
btw = nx.betweenness_centrality(G, k=600, weight=None, seed=1)
giant = G.subgraph(max(nx.connected_components(G), key=len))
eig_g = nx.eigenvector_centrality_numpy(giant, weight='w'); eig = {n: eig_g.get(n, 0.0) for n in G}
cent = pd.DataFrame({'id': list(G), 'degree': [G.degree(n) for n in G], 'degree_c': [deg_c[n] for n in G], 'betweenness_approx': [btw[n] for n in G], 'eigenvector_giant': [eig[n] for n in G]})
cent['name'] = cent.id.map(N.name); cent['status'] = cent.id.map(N.status); cent['province'] = cent.id.map(N.province); cent['rank_latest_event'] = cent.id.map(N.rank_latest_event)
cent['system'] = cent.id.map(N.system_tiaokuai); cent['investigation_date'] = cent.id.map(N.investigation_date)
cent.to_csv(D + '/analysis_centrality.csv', index=False)
top = {m: cent.sort_values(m, ascending=False).head(20)[['name', 'id', m, 'status', 'province', 'rank_latest_event']].to_dict('records') for m in ('degree', 'betweenness_approx', 'eigenvector_giant')}
R['top20'] = top

# ---- communities
comm = nx.community.louvain_communities(G, weight='w', seed=1)
cid = {n: i for i, c in enumerate(sorted(comm, key=len, reverse=True)) for n in c}
nx.set_node_attributes(G, cid, 'louvain')
R['louvain'] = dict(n_communities=len(comm), modularity=nx.community.modularity(G, comm, weight='w'), sizes_top10=sorted((len(c) for c in comm), reverse=True)[:10])
def nmi(a, b):
    t = pd.crosstab(pd.Series(a), pd.Series(b)).values.astype(float); n = t.sum(); pa = t.sum(1) / n; pb = t.sum(0) / n; p = t / n
    mi = sum(p[i, j] * math.log(p[i, j] / (pa[i] * pb[j])) for i in range(p.shape[0]) for j in range(p.shape[1]) if p[i, j] > 0)
    ha = -sum(x * math.log(x) for x in pa if x > 0); hb = -sum(x * math.log(x) for x in pb if x > 0)
    return mi / ((ha + hb) / 2) if ha + hb > 0 else float('nan')
def nmi_perm(lab_a, lab_b, B=200):
    obs = nmi(lab_a, lab_b); lb = list(lab_b); null = []
    for _ in range(B): rng.shuffle(lb); null.append(nmi(lab_a, lb))
    return dict(nmi=obs, null_mean=float(np.mean(null)), null_p95=float(np.quantile(null, .95)), n=len(lab_a))
cmp = {}
for col in ('province', 'system_tiaokuai', 'sector_rule'):
    ids = [n for n in G if N[col].get(n, '') != '']
    cmp[col] = nmi_perm([cid[n] for n in ids], [N[col][n] for n in ids])
# site-reported networks (net.json 'nets': the site's own Louvain-type clusters, include rumour lines -> not independent)
netj = json.load(open(os.path.join(BASE, 'raw', __import__('hashlib').sha1(b'https://ccporg.org/net.json').hexdigest()[:16] + '.body'), encoding='utf8'))
site = {}
for i, nt in enumerate(netj['nets']):
    for p in nt['people']: site.setdefault(p, f"{nt['kind']}-{i}")
ids = [n for n in G if n in site]
cmp['site_reported_nets(contains_rumour_inputs)'] = nmi_perm([cid[n] for n in ids], [site[n] for n in ids]) if len(ids) > 20 else {}
R['louvain_vs_labels'] = cmp
print(json.dumps(R['louvain'], indent=1), json.dumps(cmp, indent=1))

# ---- investigation clustering (window: investigations announced 2025-01-01 to 2026-12-07)
fall = {n: pd.Timestamp(N.investigation_date[n]) for n in G if N.investigation_date.get(n, '') != ''}
onst = [n for n in G if N.onstage_in_net.get(n) == 'True']
Fset = set(fall)
def ff_edges(G, F): return sum(1 for u, v in G.edges() if u in F and v in F)
def share_nbr(G, F, pool):
    xs = [sum(1 for m in G[n] if m in F) / G.degree(n) for n in F if n in pool and G.degree(n) > 0]
    return float(np.mean(xs)) if xs else float('nan')
obs_ff = ff_edges(G, Fset); obs_sh = share_nbr(G, Fset, set(G))
# null 1: shuffle labels among nodes within degree bins (graph fixed) restricted to on-stage nodes
def dbin(d): return 0 if d == 0 else 1 if d <= 2 else 2 if d <= 5 else 3 if d <= 10 else 4
bins = collections.defaultdict(list)
for n in onst: bins[dbin(G.degree(n))].append(n)
Fon = {n for n in Fset if n in set(onst)}
cnt = {k: sum(1 for n in v if n in Fon) for k, v in bins.items()}
B = 1000; null1 = []
for _ in range(B):
    S = set()
    for k, v in bins.items(): S.update(rng.sample(v, cnt[k]))
    null1.append((ff_edges(G, S), share_nbr(G, S, set(G))))
# null 1b: shuffle within province x degree bin (controls for regional campaigns)
pbins = collections.defaultdict(list)
for n in onst: pbins[(N.province.get(n, ''), dbin(G.degree(n)))].append(n)
pc = {k: sum(1 for n in v if n in Fon) for k, v in pbins.items()}
null1b = []
for _ in range(B):
    S = set()
    for k, v in pbins.items(): S.update(rng.sample(v, pc[k]))
    null1b.append((ff_edges(G, S), share_nbr(G, S, set(G))))
# null 2: degree-preserving edge swaps (labels fixed)
null2 = []
for _ in range(300):
    H = G.copy(); nx.double_edge_swap(H, nswap=5 * H.number_of_edges(), max_tries=50 * H.number_of_edges(), seed=rng.randint(0, 10**9))
    null2.append((ff_edges(H, Fset), share_nbr(H, Fset, set(H))))
def pv(obs, arr): a = np.array(arr); return float((1 + (a >= obs).sum()) / (1 + len(a)))
R['investigated_clustering'] = dict(n_investigated_in_graph=len(Fset), n_onstage_investigated=len(Fon), obs_FF_edges=obs_ff, obs_mean_share_investigated_nbrs=obs_sh,
    null_label_shuffle_within_degree_bins_onstage=dict(FF_mean=float(np.mean([a for a, b in null1])), FF_sd=float(np.std([a for a, b in null1])), p_FF_ge_obs=pv(obs_ff, [a for a, b in null1]),
                                                     share_mean=float(np.nanmean([b for a, b in null1])), p_share_ge_obs=pv(obs_sh, [b for a, b in null1]), B=B),
    null_label_shuffle_within_province_x_degree_bins_onstage=dict(FF_mean=float(np.mean([x for x, y in null1b])), FF_sd=float(np.std([x for x, y in null1b])), p_FF_ge_obs=pv(obs_ff, [x for x, y in null1b]),
                                                     share_mean=float(np.nanmean([y for x, y in null1b])), p_share_ge_obs=pv(obs_sh, [y for x, y in null1b]), B=B),
    null_degree_preserving_edge_swap=dict(FF_mean=float(np.mean([a for a, b in null2])), FF_sd=float(np.std([a for a, b in null2])), p_FF_ge_obs=pv(obs_ff, [a for a, b in null2]),
                                          share_mean=float(np.nanmean([b for a, b in null2])), p_share_ge_obs=pv(obs_sh, [b for a, b in null2]), B=len(null2)))
print(json.dumps(R['investigated_clustering'], indent=1))

# ---- fallen-co-service-neighbour hazard test (risk sets)
def hazard(G, pool, B=1000, lag_days=0, label=''):
    pool = [n for n in pool if n in G]
    dd = {n: fall.get(n) for n in pool}
    F = [n for n in pool if dd[n] is not None]
    if len(F) < 20: return {}
    base_dates = np.array([dd[n].value / 86400e9 for n in F])
    idx = {n: i for i, n in enumerate(pool)}
    binv = np.array([dbin(G.degree(n)) for n in pool])
    nbrs = [[idx[m] for m in G[n] if m in idx] for n in pool]
    # also neighbours outside pool matter for exposure only if they fell; restrict to pool neighbours (documented)
    Fi = np.array([idx[n] for n in F])
    def stat(dates):
        fd = np.full(len(pool), np.inf); fd[Fi] = dates
        mnf = np.array([min((fd[j] for j in nb), default=np.inf) for nb in nbrs])
        T = 0.0; X = 0; EXP = 0.0
        for k, i in enumerate(Fi):
            t = fd[i]; x = float(mnf[i] < t - lag_days)
            ctrl = (binv == binv[i]) & (fd > t); ctrl[i] = False
            if ctrl.sum() == 0: continue
            p = float((mnf[ctrl] < t - lag_days).mean()); T += x - p; X += x; EXP += p
        return T, X, EXP
    T0, X0, E0 = stat(base_dates)
    null = []
    for _ in range(B):
        null.append(stat(nrng.permutation(base_dates))[0])
    null = np.array(null)
    return dict(label=label, pool_size=len(pool), n_cases=len(F), cases_with_earlier_fallen_neighbour=int(X0), expected_under_riskset=float(E0), excess=float(T0),
                perm_null_mean=float(null.mean()), perm_null_sd=float(null.std()), p_one_sided=float((1 + (null >= T0).sum()) / (1 + B)), lag_days=lag_days, B=B)
onstage_pool = [n for n in onst]
R['hazard_onstage_pool'] = hazard(G, onstage_pool, label='risk set = on-stage persons (appointed/investigated in 2025-26) not yet investigated; degree-bin matched')
R['hazard_onstage_pool_lag90'] = hazard(G, onstage_pool, lag_days=90, label='as above, partner must have fallen >=90 days earlier')
R['hazard_all_nodes_pool'] = hazard(G, list(G), B=300, label='risk set = all graph nodes incl. off-stage neighbours (off-stage nodes only linked to on-stage persons: degree artefact)')
# lenient graph sensitivity
Gl = G_l
R['hazard_onstage_pool_lenient_graph'] = hazard(Gl, [n for n in Gl if N.onstage_in_net.get(n) == 'True'], B=500, label='lenient graph (imputed ends allowed)')
print(json.dumps({k: v for k, v in R.items() if k.startswith('hazard')}, indent=1))

# ---- patron-protection style descriptive: investigated nodes' connection to earlier-fallen partners by system
inv_df = pd.DataFrame([dict(id=n, name=N.name[n], date=fall[n], system=N.system_tiaokuai[n], sector=N.sector_rule[n], province=N.province[n]) for n in fall])
R['investigated_by_sector_rule'] = inv_df.sector.value_counts().to_dict()
R['investigated_by_system'] = inv_df.system.value_counts().head(10).to_dict()
R['status_counts_all_nodes'] = nodes.status.value_counts().to_dict()
R['investigated_share_by_onstage'] = dict(onstage_investigated=len(Fon), onstage_total=len(onst))

# ---- GraphML (strings only)
def clean(H, extra=None):
    H = H.copy()
    for n in H.nodes:
        r = N.loc[n] if n in N.index else None
        H.nodes[n].update({c: (str(r[c]) if r is not None else '') for c in ('name', 'type', 'rank_latest_event', 'province', 'system_tiaokuai', 'sector_rule', 'status', 'investigation_date', 'sanction_date', 'judicial_date', 'site_person_url')})
        H.nodes[n]['louvain'] = int(cid.get(n, -1))
    for u, v, d in H.edges(data=True):
        for k in list(d): d[k] = str(d[k]) if not isinstance(d[k], (int, float, bool)) else d[k]
    return H
nx.write_graphml(clean(G), D + '/ccporg_cosservice_strict.graphml')
M = nx.MultiGraph()
for r in edges.itertuples():
    M.add_edge(r.person_a, r.person_b, key=f'{r.relation_type}-{len(M.edges)}', relation_type=r.relation_type, service_start=r.service_start, service_end=r.service_end,
               end_imputed=str(r.end_imputed), derived='true', rule=r.derivation_rule, evidence_url=r.evidence_url)
for n in M:
    if n in N.index: M.nodes[n].update({c: str(N.loc[n, c]) for c in ('name', 'type', 'rank_latest_event', 'province', 'status', 'investigation_date', 'source_url')})
nx.write_graphml(M, D + '/ccporg_all_relations_derived.graphml')

# ---- figures
Gg = G.subgraph(max(nx.connected_components(G), key=len))
pos = nx.spring_layout(Gg, k=0.03, iterations=40, seed=3, weight=None)
ncom = 12; cmap = plt.get_cmap('tab20')
fig, ax = plt.subplots(figsize=(11, 11))
nx.draw_networkx_edges(Gg, pos, ax=ax, alpha=0.05, width=0.3)
cols = [cmap(cid[n] % 20) if cid[n] < ncom else (0.8, 0.8, 0.8, 1) for n in Gg]
sz = [4 + 2.5 * Gg.degree(n) ** 0.7 for n in Gg]
ax.scatter([pos[n][0] for n in Gg], [pos[n][1] for n in Gg], s=sz, c=cols, linewidths=0)
fx = [n for n in Gg if n in fall]
ax.scatter([pos[n][0] for n in fx], [pos[n][1] for n in fx], s=14, facecolors='none', edgecolors='k', linewidths=0.5, label=f'investigated 2025-26 (n={len(fx)})')
ax.legend(loc='lower left'); ax.set_axis_off(); ax.set_title(f'ccporg.org strict co-service network, giant component ({Gg.number_of_nodes()} nodes); colour = Louvain community (top {ncom})')
fig.savefig(FIG + '/fig1_network_louvain.png', dpi=140, bbox_inches='tight'); plt.close(fig)

# fig2: community composition by province
ct = pd.crosstab([cid[n] for n in G if cid[n] < 12 and N.province.get(n, '') != ''], [N.province[n] for n in G if cid[n] < 12 and N.province.get(n, '') != ''])
topprov = ct.sum().sort_values(ascending=False).head(14).index
(ct[topprov].div(ct.sum(1), axis=0)).plot(kind='bar', stacked=True, figsize=(11, 5), colormap='tab20', width=0.85)
plt.ylabel('share of community'); plt.xlabel('Louvain community (largest first)'); plt.title('Community composition by province of latest event (top 14 provinces)'); plt.legend(fontsize=7, ncol=2, bbox_to_anchor=(1, 1))
plt.savefig(FIG + '/fig2_community_by_province.png', dpi=140, bbox_inches='tight'); plt.close()

# fig3: ego networks of top-3 eigenvector figures
fig, axs = plt.subplots(1, 3, figsize=(18, 6))
for ax, hub in zip(axs, cent.sort_values('eigenvector_giant', ascending=False).id.head(3)):
    E = nx.ego_graph(G, hub, radius=1); p = nx.spring_layout(E, seed=2, k=0.4)
    nx.draw_networkx_edges(E, p, ax=ax, alpha=0.2)
    c = ['crimson' if n in fall else ('gold' if n == hub else 'steelblue') for n in E]
    nx.draw_networkx_nodes(E, p, ax=ax, node_color=c, node_size=[120 if n == hub else 25 for n in E], linewidths=0)
    ax.set_title(f"{N.name[hub]} ({N.province[hub]}), degree {G.degree(hub)}; red = investigated 2025-26", fontsize=9); ax.set_axis_off()
fig.savefig(FIG + '/fig3_ego_networks.png', dpi=140, bbox_inches='tight'); plt.close(fig)

json.dump(R, open(D + '/analysis_results.json', 'w'), ensure_ascii=False, indent=1, default=str)
print('done')
