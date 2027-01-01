import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib, numpy as np
M = importlib.import_module(sys.argv[1])
from sweep_v13 import lhs
v = []
for i, th in enumerate(lhs('bus_trust', 2000)[::20]):
    _, ag = M.simulate_b(M.PB(rule='bus_trust', **th), i)
    d = {a['year']: a['distrust'] for a in ag}
    v.append((d[2019], d[2025]))
v = np.array(v)
print('distrust 2025 quantiles 10/50/90', np.quantile(v[:, 1], [.1, .5, .9]).round(2), ' share >1:', round(float((v[:, 1] > 1).mean()), 2), ' median rise 2019-25:', round(float(np.median(v[:, 1] - v[:, 0])), 2))
