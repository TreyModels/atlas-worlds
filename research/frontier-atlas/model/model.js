const WIDTH = 16;
const HEIGHT = 9;
const THETA = 1.5;
const TAX = 0.7;

function reference(lambda, alpha = 1, beta = 1, delta = 0.6, theta = THETA) {
  const low = alpha * (1 - delta) / 2;
  const distance = Math.cbrt(TAX / (4 * theta * beta ** 2));
  return {
    one: Math.max(0, lambda - 2 * low),
    competition: TAX / (4 * beta * theta * distance),
    distance,
    low
  };
}

function world(seed, landscape) {
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  const cells = [];
  const alpha = 0.55 + 0.55 * random();
  const beta = 0.8 + 0.55 * random();
  const delta = 0.5 + 0.19 * random();
  for (let row = 0; row < HEIGHT; row++) {
    for (let col = 0; col < WIDTH; col++) {
      const x = (col + 0.5) / WIDTH;
      const y = (row + 0.5) / HEIGHT;
      const ridge = Math.exp(-((x - (0.48 + 0.17 * Math.sin(y * 6))) ** 2) / 0.019);
      const terrain = (landscape === 'ridge' ? 1.5 * ridge : 0.12 * ridge) + random() * 0.27;
      const population = (0.25 + Math.sin(Math.PI * y) * (0.7 + 0.3 * Math.cos(x * 13))) *
        (0.7 + 0.6 * random()) / (1 + terrain);
      cells.push({ row, col, x, y, terrain, population });
    }
  }
  const total = cells.reduce((sum, cell) => sum + cell.population, 0);
  const domains = [
    cells,
    cells.filter(cell => cell.col < WIDTH / 2),
    cells.filter(cell => cell.col >= WIDTH / 2)
  ].map(domain => {
    const weight = domain.reduce((sum, cell) => sum + cell.population / total, 0);
    const candidates = domain.filter(cell => cell.row % 2 === 0 && cell.col % 2 === 1)
      .map(capital => ({
        capital,
        penalties: cells.map(cell => beta * ((capital.x - cell.x) ** 2 +
          0.24 * (capital.y - cell.y) ** 2) * (1 + (capital.terrain + cell.terrain) / 2))
      }));
    return { cells: domain, weight, candidates, first: domain[0].col, last: domain.at(-1).col };
  });
  return { cells, domains, alpha, beta, delta };
}

function evaluate(world, intensity, concentration, details = false) {
  const { cells, domains, alpha, beta, delta } = world;
  // Concentration redistributes a fixed total between the two edges.
  const west = intensity * (1 + concentration) / 2;
  const east = intensity * (1 - concentration) / 2;
  const westLoad = cells.map(cell => west - alpha * cell.x * (1 + 0.3 * cell.terrain));
  const eastLoad = cells.map(cell => east - alpha * (1 - cell.x) * (1 + 0.3 * cell.terrain));
  const floor = reference(0, alpha, beta, delta).competition;

  function solve(domain, minimum) {
    let best;
    const required = delta * domain.cells.reduce((sum, cell) => sum + cell.population, 0);
    for (const { capital, penalties } of domain.candidates) {
      // A barrier stops pressure farther along the same transect. Each side must be blocked.
      const thresholds = new Float64Array(cells.length);
      for (let row = 0; row < HEIGHT; row++) {
        let right = Infinity;
        for (let col = WIDTH - 1; col >= 0; col--) {
          const i = row * WIDTH + col;
          if (col < domain.first || col > domain.last) {
            thresholds[i] = eastLoad[i] <= 0 ? 0 : right;
            if (eastLoad[i] <= 0) right = 0;
            continue;
          }
          right = Math.min(right, eastLoad[i] > 0 ? eastLoad[i] + penalties[i] : 0);
          thresholds[i] = right;
        }
        let left = Infinity;
        for (let col = 0; col < WIDTH; col++) {
          const i = row * WIDTH + col;
          if (westLoad[i] <= 0) left = 0;
          else if (col >= domain.first && col <= domain.last) left = Math.min(left, westLoad[i] + penalties[i]);
          thresholds[i] = Math.max(left, thresholds[i]);
        }
      }
      const ranked = domain.cells.map(cell => ({
        cell, threshold: thresholds[cell.row * WIDTH + cell.col]
      })).sort((a, b) => a.threshold - b.threshold);
      let weight = 0;
      let need = 0;
      for (const { cell, threshold } of ranked) {
        weight += cell.population;
        need = threshold;
        if (weight >= required) break;
      }
      const investment = Math.max(minimum, need);
      const cost = THETA * investment ** 2;
      const supported = ranked.reduce((sum, entry) => sum +
        (entry.threshold <= investment ? entry.cell.population : 0), 0);
      if (!best || cost < best.cost - 1e-10 ||
          (Math.abs(cost - best.cost) <= 1e-10 && supported > best.supported)) {
        best = { capital, cost, supported, ranked, investment, surplus: TAX * domain.weight - cost };
      }
    }
    return best;
  }

  const united = [solve(domains[0], 0)];
  const divided = [solve(domains[1], floor), solve(domains[2], floor)];
  const total = cells.reduce((sum, cell) => sum + cell.population, 0);
  function summarize(regimes) {
    const result = {
      viable: regimes.every(regime => regime.surplus >= 0),
      cost: regimes.reduce((sum, regime) => sum + regime.cost, 0),
      protected: regimes.reduce((sum, regime) => sum + regime.supported, 0) / total
    };
    if (details) result.regimes = regimes;
    return result;
  }
  return { united: summarize(united), divided: summarize(divided) };
}

if (typeof module !== 'undefined') module.exports = { reference, world, evaluate, WIDTH, HEIGHT };
