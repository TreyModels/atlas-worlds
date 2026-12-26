'use strict';

/* "Set the dials yourself": a look-up over runs we already computed. Nothing is simulated here.
   Each of the 20,480 saved runs is weighted by how close it is to the dials the reader has set
   (a Gaussian bell on the normalized distance, using only the dials that are set; unset dials are averaged over).
   Each number shown is the weighted median of the runs' outcomes. Data: dials.json (see export_dials.py). */
(function () {
  const M = window.GZ_MOTION;
  const BANDWIDTH = 0.2;        // 1 standard deviation of the bell = 20% of a dial's range
  const FEW = 25, VERY_FEW = 8; // effective-run warning thresholds

  /* Plain-English copy lives in i18n.js (dials block). Code names below are only data keys. */
  const DEFS = [
    { key: 'DECAY', group: 'main', unit: { scale: 100, dec: 0 } },
    { key: 'DYN_COMP', group: 'main', unit: { scale: 100, dec: 0 } },
    { key: 'HOME', group: 'main' },
    { key: 'HOME_FADE_RATIO', group: 'main', unit: { scale: 100, dec: 0 } },
    { key: 'TEACH_SD', group: 'main' },
    { key: 'TEACH_ZONE', group: 'main' },
    { key: 'NOISE', group: 'main' },
    { key: 'TUT_EFF', group: 'ask' },
    { key: 'TUT_TAL_SLOPE', group: 'ask' },
    { key: 'GROW', group: 'ask' },
    { key: 'BOARD_HOME', group: 'ask', unit: { scale: 100, dec: 0 } },
    { key: 'BAN_RED', group: 'ask', unit: { scale: 100, dec: 0 } },
    { key: 'NONHUKOU', group: 'ask', unit: { scale: 100, dec: 0 } },
    { key: 'ART_SHARE', group: 'ask', unit: { scale: 100, dec: 1 } }
  ];
  const ROWS = [
    { id: 'poor', kind: 'pct', max: 100, tone: 'poor' },
    { id: 'rich', kind: 'pct', max: 100, tone: 'rich' },
    { id: 'gap', kind: 'pts', max: 40 },
    { id: 'S', kind: 'ratio', max: 2, mark: 1 },
    { id: 'Sstar', kind: 'ratio', max: 2, mark: 1 },
    { id: 'T', kind: 'ratio', max: 2, mark: 1 },
    { id: 'tut', kind: 'share', max: 40 }
  ];
  const PRESETS = {
    tutoring: { TUT_EFF: 0.9 },
    family: { DECAY: 0.2, HOME_FADE_RATIO: 0.15, HOME: 0.75 },
    luck: { NOISE: 0.95 },
    compound: { DYN_COMP: 0.9 },
    fade: { DYN_COMP: 0.1, DECAY: 0.8 }
  };

  /* Shareable scenarios: the dials ride in the URL hash as  #dials=decay:0.2,home:0.75,fit:0
     Each value is the dial position from 0 (low end) to 1 (high end). fit:0 means "all runs"; leaving fit out
     keeps the default "only versions that match real survey data". Unknown keys and out-of-range values are ignored. */
  const URL_KEYS = {
    DECAY: 'decay', DYN_COMP: 'comp', GROW: 'grow', HOME: 'home', HOME_FADE_RATIO: 'fade', TEACH_SD: 'teachers', TEACH_ZONE: 'zone', NOISE: 'luck',
    TUT_EFF: 'tutor', TUT_TAL_SLOPE: 'skew', BOARD_HOME: 'boarders', BAN_RED: 'ban', NONHUKOU: 'nonlocal', ART_SHARE: 'art'
  };
  const KEY_BY_URL = Object.fromEntries(Object.entries(URL_KEYS).map(([k, v]) => [v, k]));
  function parseHash(hash) {
    const m = /^#dials=(.*)$/.exec(hash || '');
    if (!m) return null;
    let raw = m[1];
    try { raw = decodeURIComponent(raw); } catch { /* keep the raw text */ }
    const set = {};
    let fit;
    for (const part of raw.split(/[,;]/)) {
      const [k, v] = part.split(':');
      if (!k || v === undefined || v.trim() === '') continue;
      const num = Number(v);
      if (!Number.isFinite(num)) continue;
      if (k === 'fit') { if (num === 0 || num === 1) fit = num === 1; continue; }
      const key = Object.hasOwn(KEY_BY_URL, k) ? KEY_BY_URL[k] : null;
      if (key && num >= 0 && num <= 1) set[key] = Math.round(num * 100) / 100;
    }
    return { set, fit };
  }
  function toHash() {
    const parts = Object.entries(state.set)
      .filter(([k, v]) => URL_KEYS[k] && Number.isFinite(v))
      .map(([k, v]) => `${URL_KEYS[k]}:${Math.round(v * 100) / 100}`);
    if (!state.onlyMatching) parts.push('fit:0');
    return parts.length ? '#dials=' + parts.join(',') : '';
  }
  let onChange = null;
  let urlTimer = 0;
  function syncURL(now) {
    clearTimeout(urlTimer);
    const run = () => { urlTimer = 0; try { onChange ? onChange() : history.replaceState(null, '', location.pathname + location.search + toHash()); } catch { /* sandboxed or throttled */ } };
    if (now) run(); else urlTimer = setTimeout(run, 200);
  }
  function scenarioLink() {
    const u = new URL(location.href);
    u.hash = toHash();
    return u.toString();
  }

  let lang = 'en';
  let root = null;           // #dials-mount
  let data = null;           // prepared arrays
  let loading = null;
  let loadFailed = false;
  const state = { set: {}, onlyMatching: true };
  let refs = {};
  let shown = null;          // values currently painted (tweened)
  let target = null;
  let cancelTween = () => {};
  let summaryTimer = 0;
  let restored = false;
  let lastWarn = '';
  const baselines = {};

  const T = () => (window.GZ_I18N[lang] || window.GZ_I18N.en);
  const D = () => T().dials;
  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  };
  const nf = (x, d = 0) => Intl.NumberFormat(lang === 'zh' ? 'zh-CN' : 'en', { maximumFractionDigits: d, minimumFractionDigits: d }).format(x);

  /* ---------- data ---------- */
  function prepare(doc) {
    const N = doc.runs, S = doc.scale, c = doc.cols;
    const U = {};
    for (const key of doc.dials) {
      const [lo, hi] = doc.ranges[key];
      const a = new Float32Array(N);
      for (let i = 0; i < N; i++) a[i] = Math.min(1, Math.max(0, (c[key][i] / S - lo) / (hi - lo)));
      U[key] = a;
    }
    const acc = Uint8Array.from(c.accepted);
    const val = { poor: new Float32Array(N), rich: new Float32Array(N), gap: new Float32Array(N), S: new Float32Array(N),
      Sstar: new Float32Array(N), T: new Float32Array(N), tut: new Float32Array(N) };
    for (let i = 0; i < N; i++) {
      const p = c.poor40[i] / S, r = c.rich40[i] / S;
      const gapFit = r - p, gapNo = (c.notut_rich40[i] - c.notut_poor40[i]) / S;
      val.poor[i] = p * 100; val.rich[i] = r * 100; val.gap[i] = gapFit * 100;
      val.S[i] = c.S[i] / S; val.Sstar[i] = c.Sstar[i] / S; val.T[i] = c.T[i] / S;
      val.tut[i] = Math.abs(gapFit) > 0.005 ? ((gapFit - gapNo) / gapFit) * 100 : 0;
    }
    const idx = Uint32Array.from({ length: N }, (_, i) => i);
    const order = {};
    for (const r of ROWS) {
      const v = val[r.id];
      order[r.id] = Uint32Array.from(idx).sort((a, b) => v[a] - v[b]);
    }
    const accList = idx.filter((i) => acc[i] === 1);
    const lean = {};
    for (const key of doc.dials) {
      const m = Array.from(accList, (i) => U[key][i]).sort((a, b) => a - b);
      lean[key] = m[Math.floor(m.length / 2)];
    }
    return { N, nAcc: accList.length, U, acc, val, order, idx, accList, lean, w: new Float32Array(N) };
  }

  function wmedian(order, vals, w, total) {
    if (!(total > 0)) return NaN;
    const half = total / 2;
    let c = 0, prev = NaN;
    for (let k = 0; k < order.length; k++) {
      const i = order[k], wi = w[i];
      if (wi <= 0) continue;
      const v = vals[i];
      if (c + wi >= half) return Number.isNaN(prev) ? v : prev + (v - prev) * ((half - c) / wi);
      c += wi; prev = v;
    }
    return prev;
  }

  /* weights for the dials set, then weighted medians and the effective number of runs */
  function compute(setMap, onlyMatching) {
    const { w, U, idx, accList, val, order } = data;
    w.fill(0);
    const list = onlyMatching ? accList : idx;
    const keys = Object.keys(setMap);
    let sum = 0, sum2 = 0;
    for (let k = 0; k < list.length; k++) {
      const i = list[k];
      let d2 = 0;
      for (const key of keys) { const z = (U[key][i] - setMap[key]) / BANDWIDTH; d2 += z * z; }
      const wi = Math.exp(-0.5 * d2);
      w[i] = wi; sum += wi; sum2 += wi * wi;
    }
    const out = {};
    for (const r of ROWS) out[r.id] = wmedian(order[r.id], val[r.id], w, sum);
    out.ess = sum2 > 0 ? (sum * sum) / sum2 : 0;
    out.pool = list.length;
    return out;
  }
  function baseline(onlyMatching) {
    const k = onlyMatching ? 'm' : 'a';
    if (!baselines[k]) baselines[k] = compute({}, onlyMatching);
    return baselines[k];
  }

  /* ---------- formatting ---------- */
  function fmtRow(r, v) {
    if (!Number.isFinite(v)) return '–';
    if (r.kind === 'pct') return D().rows[r.id].fmt(Math.round(v));
    if (r.kind === 'pts') return D().rows[r.id].fmt(Math.round(v));
    if (r.kind === 'ratio') return v.toFixed(2);
    return D().rows[r.id].fmt(Math.round(v));
  }
  function fmtDelta(r, v, b) {
    const d = D();
    if (!Number.isFinite(v) || !Number.isFinite(b)) return '';
    const diff = r.kind === 'ratio' ? v - b : Math.round(v) - Math.round(b);
    const mag = Math.abs(diff);
    const quiet = r.kind === 'ratio' ? mag < 0.005 : mag < 1;
    if (quiet) return '';
    const sign = diff > 0 ? '+' : '−';
    const unit = r.kind === 'ratio' ? mag.toFixed(2) : String(mag);
    return `${sign}${unit} ${d.vs}`;
  }
  const levelWord = (t) => {
    const L = D().levels;
    return t < 0.1 ? L[0] : t < 0.35 ? L[1] : t < 0.65 ? L[2] : t < 0.9 ? L[3] : L[4];
  };
  function dialValueText(def, t) {
    const item = D().items[def.key];
    let txt = levelWord(t);
    if (def.unit && item.fmt) {
      const [lo, hi] = data.doc.ranges[def.key];
      const v = (lo + t * (hi - lo)) * def.unit.scale;
      txt += ' · ' + item.fmt.replace('{v}', nf(v, def.unit.dec));
    }
    return txt;
  }

  /* ---------- build the interface ---------- */
  function build() {
    if (!root) return;
    const d = D();
    root.replaceChildren();
    refs = { dials: {}, rows: {} };

    const layout = el('div', 'dials-layout');
    const left = el('div', 'dials-controls');
    const right = el('div', 'dials-results');
    right.id = 'dials-results';

    // presets
    const pre = el('div', 'dials-presets');
    pre.setAttribute('role', 'group');
    pre.setAttribute('aria-label', d.presetsLabel);
    pre.append(el('span', 'dials-presets-label', d.presetsLabel));
    const preRow = el('div', 'dials-preset-row');
    d.presets.forEach((p) => {
      const b = el('button', 'preset-btn', p.label);
      b.type = 'button';
      b.dataset.preset = p.id;
      b.title = p.desc;
      b.addEventListener('click', () => { applyPreset(p.id); });
      preRow.append(b);
      (refs.presets = refs.presets || {})[p.id] = b;
    });
    const reset = el('button', 'ghost small-btn', d.reset);
    reset.type = 'button';
    reset.id = 'dials-reset';
    reset.addEventListener('click', () => { state.set = {}; state.onlyMatching = true; syncControls(); update(); syncURL(true); });
    refs.reset = reset;
    preRow.append(reset);
    pre.append(preRow);
    left.append(pre);

    // dial groups
    for (const group of ['main', 'ask']) {
      const fs = el('fieldset', 'dial-group');
      fs.append(el('legend', null, group === 'main' ? d.groupMain : d.groupAsk));
      DEFS.filter((x) => x.group === group).forEach((def) => fs.append(buildDial(def)));
      left.append(fs);
    }

    // toggle
    const tg = el('label', 'toggle-check dials-toggle');
    const cb = document.createElement('input');
    cb.type = 'checkbox';
    cb.id = 'dials-only-matching';
    cb.checked = state.onlyMatching;
    cb.addEventListener('change', () => { state.onlyMatching = cb.checked; update(); syncURL(true); });
    tg.append(cb, el('span', null, d.toggle));
    refs.toggle = cb;
    left.append(tg);
    const hint = el('p', 'fine dials-toggle-hint');
    hint.textContent = data ? d.toggleHint(data.nAcc, data.N) : d.loading;
    left.append(hint);

    // share
    const share = el('div', 'dials-share');
    const copyBtn = el('button', 'secondary small-btn', d.copyLink);
    copyBtn.type = 'button';
    copyBtn.id = 'dials-copy-link';
    const copyMsg = el('span', 'fine dials-copy-msg');
    copyMsg.id = 'dials-copy-msg';
    copyMsg.setAttribute('role', 'status');
    copyBtn.addEventListener('click', async () => {
      const link = scenarioLink();
      let ok = false;
      try { await navigator.clipboard.writeText(link); ok = true; } catch { /* fall back below */ }
      if (!ok) { try { window.prompt(D().copyPrompt, link); ok = true; } catch { /* ignore */ } }
      copyMsg.textContent = ok ? D().copied : '';
      clearTimeout(copyMsg._t);
      copyMsg._t = setTimeout(() => { copyMsg.textContent = ''; }, 2500);
    });
    share.append(copyBtn, copyMsg);
    left.append(share);

    // results
    right.append(el('h3', 'dials-results-title', d.resultsTitle));
    const status = el('p', 'dials-status');
    status.id = 'dials-status';
    refs.status = status;
    right.append(status);
    const summary = el('p', 'dials-summary');
    summary.id = 'dials-summary';
    summary.setAttribute('aria-live', 'polite');
    refs.summary = summary;
    right.append(summary);

    const rowsBox = el('div', 'dial-rows');
    for (const r of ROWS) {
      const spec = d.rows[r.id];
      const box = el('div', 'dial-result' + (r.tone ? ' tone-' + r.tone : ''));
      box.dataset.row = r.id;
      const top = el('div', 'dr-top');
      top.append(el('span', 'dr-label', spec.label));
      const right = el('span', 'dr-right');
      const val = el('strong', 'dr-val', '–');
      const delta = el('span', 'dr-delta');
      right.append(val, delta);
      top.append(right);
      const track = el('div', 'dr-track');
      track.setAttribute('aria-hidden', 'true');
      const fill = el('span', 'dr-fill');
      const base = el('i', 'dr-base');
      track.append(fill, base);
      if (r.mark) { const mk = el('i', 'dr-equal'); mk.style.left = (r.mark / r.max) * 100 + '%'; track.append(mk); }
      const help = el('p', 'dr-help fine', spec.help);
      box.append(top, track, help);
      rowsBox.append(box);
      refs.rows[r.id] = { box, val, fill, base, delta };
    }
    right.append(rowsBox);
    right.append(el('p', 'fine dials-legend', d.legend));

    const ess = el('p', 'dials-ess');
    ess.id = 'dials-ess';
    refs.ess = ess;
    const warn = el('p', 'dials-warn');
    warn.id = 'dials-warn';
    warn.setAttribute('role', 'status');
    warn.hidden = true;
    refs.warn = warn;
    right.append(ess, warn);

    const how = el('details', 'dials-how');
    how.append(el('summary', null, d.how.summary));
    d.how.body.forEach((p) => how.append(el('p', 'fine', p)));
    right.append(how);

    layout.append(left, right);
    root.append(layout);

    const mini = el('div', 'dials-mini');
    mini.setAttribute('aria-hidden', 'true');
    refs.mini = {
      poor: el('b', null, '–'), rich: el('b', null, '–'), gap: el('b', null, '–'), ess: el('b', null, '–')
    };
    const mi = (label, node) => { const s = el('span', 'mini-item'); s.append(el('small', null, label), node); return s; };
    mini.append(mi(d.mini.poor, refs.mini.poor), mi(d.mini.rich, refs.mini.rich), mi(d.mini.gap, refs.mini.gap), mi(d.mini.runs, refs.mini.ess));
    root.append(mini);
    refs.miniBox = mini;

    syncControls();
    shown = null;
    update(true);
  }

  function buildDial(def) {
    const d = D();
    const item = d.items[def.key];
    const wrap = el('div', 'dial unset');
    wrap.dataset.dial = def.key;
    const id = 'dial-' + def.key.toLowerCase().replace(/_/g, '-');
    const top = el('div', 'dial-top');
    const lab = el('label', 'dial-name', item.name);
    lab.htmlFor = id;
    const out = el('output', 'dial-out', d.notSet);
    out.htmlFor = id;
    top.append(lab, out);
    const help = el('p', 'dial-help', item.help);
    const slide = el('div', 'dial-slide');
    const input = document.createElement('input');
    input.type = 'range';
    input.id = id;
    input.min = '0'; input.max = '100'; input.step = '1'; input.value = '50';
    input.setAttribute('aria-describedby', id + '-note');
    input.setAttribute('aria-valuetext', d.notSet);
    input.addEventListener('input', () => {
      state.set[def.key] = Number(input.value) / 100;
      syncDial(def.key);
      scheduleUpdate();
      syncURL(false);
    });
    slide.append(input);
    const ends = el('div', 'dial-ends');
    ends.append(el('span', null, item.lo), el('span', null, item.hi));
    const foot = el('div', 'dial-foot');
    const note = el('span', 'dial-range fine');
    note.id = id + '-note';
    note.textContent = plausible(def, item);
    const clear = el('button', 'dial-clear', d.clear);
    clear.type = 'button';
    clear.setAttribute('aria-label', `${d.clear}: ${item.name}`);
    clear.addEventListener('click', () => { delete state.set[def.key]; syncDial(def.key); scheduleUpdate(); syncURL(true); });
    foot.append(note, clear);
    wrap.append(top, help, slide, ends, foot);
    refs.dials[def.key] = { wrap, input, out, clear };
    return wrap;
  }

  function plausible(def, item) {
    const d = D();
    let lean = '';
    if (data) {
      const m = data.lean[def.key];
      lean = m < 0.4 ? d.lean.low : m > 0.6 ? d.lean.high : d.lean.mid;
    }
    return [d.plausible + ':', item.evidence, lean].filter(Boolean).join(' ');
  }

  function syncDial(key) {
    const r = refs.dials[key];
    if (!r) return;
    const def = DEFS.find((x) => x.key === key);
    const t = state.set[key];
    const isSet = t !== undefined;
    r.wrap.classList.toggle('unset', !isSet);
    r.clear.hidden = !isSet;
    if (isSet) {
      r.input.value = String(Math.round(t * 100));
      const txt = data ? dialValueText(def, t) : levelWord(t);
      r.out.textContent = txt;
      r.input.setAttribute('aria-valuetext', txt);
    } else {
      r.input.value = '50';
      r.out.textContent = D().notSet;
      r.input.setAttribute('aria-valuetext', D().notSet);
    }
  }
  function syncControls() {
    for (const def of DEFS) syncDial(def.key);
    if (refs.toggle) refs.toggle.checked = state.onlyMatching;
    markPresets();
  }
  function markPresets() {
    if (!refs.presets) return;
    for (const [id, set] of Object.entries(PRESETS)) {
      const keys = Object.keys(state.set);
      const on = keys.length === Object.keys(set).length && keys.every((k) => set[k] !== undefined && Math.abs(set[k] - state.set[k]) < 0.005);
      refs.presets[id].setAttribute('aria-pressed', String(on));
    }
  }
  function applyPreset(id) {
    state.set = { ...PRESETS[id] };
    syncControls();
    update();
    syncURL(true);
  }

  /* ---------- results ---------- */
  let pending = 0;
  function scheduleUpdate() {
    if (pending) return;
    pending = requestAnimationFrame(() => { pending = 0; update(); });
  }

  function update(first) {
    if (!refs.rows) return;
    markPresets();
    const d = D();
    const nSet = Object.keys(state.set).length;
    refs.status.textContent = nSet ? d.setCount(nSet, DEFS.length) : d.noneSet;
    if (!data) {
      refs.summary.textContent = loadFailed ? d.error : d.loading;
      refs.ess.textContent = '';
      return;
    }
    const res = compute(state.set, state.onlyMatching);
    const base = baseline(state.onlyMatching);
    target = { res, base };
    refs.ess.textContent = d.ess(Math.round(res.ess), res.pool);
    const warn = res.ess < VERY_FEW ? d.warnVeryFew : res.ess < FEW ? d.warnFew : '';
    refs.warn.hidden = !warn;
    if (warn !== lastWarn || refs.warn.textContent !== warn) refs.warn.textContent = warn;
    lastWarn = warn;
    refs.warn.classList.toggle('severe', res.ess < VERY_FEW);
    refs.miniBox.classList.toggle('low', res.ess < FEW);

    const keys = [...ROWS.map((r) => r.id), 'ess'];
    const from = shown || { res: { ...Object.fromEntries(keys.map((k) => [k, base[k]])) }, base: { ...base } };
    cancelTween();
    const start = { res: {}, base: {} };
    for (const k of keys) { start.res[k] = Number.isFinite(from.res[k]) ? from.res[k] : res[k]; start.base[k] = Number.isFinite(from.base[k]) ? from.base[k] : base[k]; }
    cancelTween = M.tween(first ? 700 : 420, (e) => {
      const cur = { res: {}, base: {} };
      for (const k of keys) {
        cur.res[k] = Number.isFinite(res[k]) ? start.res[k] + (res[k] - start.res[k]) * e : res[k];
        cur.base[k] = start.base[k] + (base[k] - start.base[k]) * e;
      }
      shown = cur;
      paint(cur);
    });
    // the screen-reader summary changes only after the reader pauses
    clearTimeout(summaryTimer);
    const text = d.summary(res, base, nSet);
    summaryTimer = setTimeout(() => { refs.summary.textContent = text; }, first ? 0 : 350);
  }

  function paint(cur) {
    for (const r of ROWS) {
      const ref = refs.rows[r.id];
      const v = cur.res[r.id], b = cur.base[r.id];
      ref.val.textContent = fmtRow(r, v);
      ref.fill.style.width = Math.max(0, Math.min(100, (v / r.max) * 100)) + '%';
      ref.base.style.left = Math.max(0, Math.min(100, (b / r.max) * 100)) + '%';
      const t = target;
      ref.delta.textContent = t ? fmtDelta(r, t.res[r.id], t.base[r.id]) : '';
    }
    const whole = (x) => (Number.isFinite(x) ? String(Math.round(x)) : '–');
    refs.mini.poor.textContent = whole(cur.res.poor);
    refs.mini.rich.textContent = whole(cur.res.rich);
    refs.mini.gap.textContent = whole(cur.res.gap);
    refs.mini.ess.textContent = whole(cur.res.ess);
  }

  /* ---------- loading ---------- */
  function ensureLoaded() {
    if (data || loading) return loading;
    loading = fetch('dials.json').then((r) => { if (!r.ok) throw new Error('dials.json ' + r.status); return r.json(); })
      .then((doc) => {
        data = prepare(doc);
        data.doc = doc;
        build();
      })
      .catch((e) => { loadFailed = true; loading = null; console.error(e); update(); });
    return loading;
  }

  window.GZ_DIALS = {
    init(cfg) {
      lang = cfg.lang || 'en';
      onChange = typeof cfg.onChange === 'function' ? cfg.onChange : null;
      root = document.getElementById('dials-mount');
      if (!root) return;
      const fromURL = parseHash(location.hash);
      if (fromURL) {
        state.set = fromURL.set;
        if (fromURL.fit !== undefined) state.onlyMatching = fromURL.fit;
        restored = Object.keys(fromURL.set).length > 0 || fromURL.fit === false;
      }
      window.addEventListener('hashchange', () => {
        const next = parseHash(location.hash);
        if (!next) return;
        state.set = next.set;
        state.onlyMatching = next.fit !== undefined ? next.fit : true;
        syncControls();
        update();
      });
      build();
      if (restored) ensureLoaded();
      const section = document.getElementById('dials');
      const start = () => ensureLoaded();
      if ('IntersectionObserver' in window) {
        const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); start(); } }, { rootMargin: '900px' });
        io.observe(section);
      } else start();
      const idle = () => { const sd = navigator.connection && navigator.connection.saveData; if (!sd) start(); };
      const later = () => ('requestIdleCallback' in window ? requestIdleCallback(idle, { timeout: 4000 }) : setTimeout(idle, 2500));
      if (document.readyState === 'complete') setTimeout(later, 1500); else window.addEventListener('load', () => setTimeout(later, 1500));
    },
    setLang(next) { lang = next === 'zh' ? 'zh' : 'en'; if (root) build(); },
    ensureLoaded,
    hash: toHash,
    get restored() { return restored; },
    /* for tests and for researchers: current answer without touching the DOM */
    query(setMap, onlyMatching = true) { return data ? compute(setMap, onlyMatching) : null; },
    get ready() { return !!data; }
  };
})();
