const byId = id => document.getElementById(id);
const pressure = byId('pressure');
const concentration = byId('concentration');
const seedInput = byId('seed');
const landscape = byId('landscape');
const metric = byId('metric');
const intensities = [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.6];
const concentrations = [0, 0.25, 0.5, 0.75, 1];
const pct = value => Math.round(value * 100) + '%';
const number = value => value.toFixed(2);
let sweep = [];
let timer;

function seed() {
  return Math.min(999999, Math.max(1, Math.trunc(Number(seedInput.value)) || 1));
}

function mapCard(name, result) {
  const figure = document.createElement('figure');
  const heading = document.createElement('h3');
  heading.textContent = name;
  const canvas = document.createElement('canvas');
  canvas.width = WIDTH * 28;
  canvas.height = HEIGHT * 28;
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', name + ', ' + pct(result.protected) + ' of the population protected');
  const ctx = canvas.getContext('2d');
  for (const regime of result.regimes) {
    for (const { cell, threshold } of regime.ranked) {
      const lightness = 61 - cell.terrain * 14;
      const hue = threshold <= regime.investment ? 152 : 20;
      ctx.fillStyle = `hsl(${hue} 30% ${lightness}%)`;
      ctx.fillRect(cell.col * 28, cell.row * 28, 27, 27);
    }
  }
  if (result.regimes.length > 1) {
    ctx.fillStyle = '#252b24';
    ctx.fillRect(canvas.width / 2 - 1, 0, 2, canvas.height);
  }
  for (const { capital } of result.regimes) {
    ctx.save();
    ctx.translate(capital.x * canvas.width, capital.y * canvas.height);
    ctx.rotate(Math.PI / 4);
    ctx.fillStyle = '#252b24';
    ctx.fillRect(-6, -6, 12, 12);
    ctx.strokeStyle = '#fff';
    ctx.strokeRect(-6, -6, 12, 12);
    ctx.restore();
  }
  const caption = document.createElement('figcaption');
  caption.innerHTML = `<strong>${result.viable ? 'Viable' : 'Over budget'}</strong> · ${pct(result.protected)} protected · ${number(result.cost)} spending`;
  figure.append(heading, canvas, caption);
  return figure;
}

function renderWorld() {
  const intensity = Number(pressure.value);
  const share = Number(concentration.value);
  byId('pressure-value').value = number(intensity);
  byId('concentration-value').value = pct(share);
  byId('split').textContent = `Frontier pressure · West ${number(intensity * (1 + share) / 2)} · East ${number(intensity * (1 - share) / 2)}`;
  const sample = world(seed(), landscape.value);
  const { united, divided } = evaluate(sample, intensity, share, true);
  byId('maps').replaceChildren(mapCard('One empire', united), mapCard('Two states', divided));

  const values = reference(intensity);
  byId('reference').innerHTML = `<div><strong>${number(values.one)}</strong>Empire investment, one-sided</div>
    <div><strong>${number(2 * values.low)}</strong>One-sided investment threshold</div>
    <div><strong>${number(values.competition)}</strong>Investment per state, no threat</div>
    <div><strong>${number(values.distance)}</strong>Capital separation, no threat</div>`;
}

function buildSweep() {
  const worlds = Array.from({ length: 24 }, (_, i) => world(seed() + i * 101, landscape.value));
  sweep = concentrations.map(share => intensities.map(intensity => {
    let viability = 0;
    let coverage = 0;
    let cost = 0;
    for (const sample of worlds) {
      const { united, divided } = evaluate(sample, intensity, share);
      viability += Number(united.viable) - Number(divided.viable);
      coverage += united.protected - divided.protected;
      cost += divided.cost - united.cost;
    }
    return { viability: viability / worlds.length, coverage: coverage / worlds.length, cost: cost / worlds.length };
  }));
  renderGrid();
}

function renderGrid() {
  if (!sweep.length) return;
  const table = document.createElement('table');
  table.setAttribute('aria-label', 'Paired-world comparison by pressure and western concentration');
  table.innerHTML = '<thead><tr><th scope="col">West bias</th>' +
    intensities.map(x => `<th scope="col">${number(x)}</th>`).join('') + '</tr></thead>';
  const body = table.createTBody();
  const mode = metric.value;
  const scale = Math.max(0.01, ...sweep.flat().map(cell => Math.abs(cell[mode])));
  const perPoint = mode !== 'cost';
  byId('matrix-caption').textContent = 'Green favors one empire. Rust favors two states. ' +
    (mode === 'viability' ? 'Values are differences in viability rates, in percentage points.'
      : mode === 'coverage' ? 'Values are differences in protected population share, in percentage points.'
        : 'Values are differences in spending, in model revenue units. Lower spending is favored.');
  concentrations.forEach((share, row) => {
    const tr = body.insertRow();
    const label = document.createElement('th');
    label.scope = 'row';
    label.textContent = pct(share);
    tr.append(label);
    intensities.forEach((intensity, col) => {
      const value = sweep[row][col][mode];
      const display = perPoint ? Math.round(value * 100) : Number(value.toFixed(2));
      const button = document.createElement('button');
      button.textContent = (display > 0 ? '+' : '') + display;
      button.style.background = display === 0 ? '#eae8da' :
        `hsl(${value > 0 ? 150 : 19} 32% ${92 - 34 * Math.abs(value) / scale}%)`;
      button.setAttribute('aria-label', `Pressure ${number(intensity)}, west bias ${pct(share)}, difference ${button.textContent}`);
      button.setAttribute('aria-pressed', intensity === Number(pressure.value) && share === Number(concentration.value));
      button.onclick = () => {
        pressure.value = intensity;
        concentration.value = share;
        renderWorld();
        renderGrid();
        byId('matrix').querySelector('[aria-pressed="true"]').focus();
      };
      tr.insertCell().append(button);
    });
  });
  byId('matrix').replaceChildren(table);
}

function scheduleSweep() {
  renderWorld();
  clearTimeout(timer);
  byId('matrix').replaceChildren();
  byId('matrix-caption').textContent = 'Running paired worlds…';
  timer = setTimeout(buildSweep, 20);
}

for (const slider of [pressure, concentration]) slider.addEventListener('input', () => {
  renderWorld();
  renderGrid();
});
seedInput.addEventListener('change', () => {
  seedInput.value = seed();
  scheduleSweep();
});
landscape.addEventListener('change', scheduleSweep);
metric.addEventListener('change', renderGrid);
scheduleSweep();
