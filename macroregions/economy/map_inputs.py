"""Plot model input proxies on each region's equal-area grid."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

root = Path(__file__).resolve().parent
fig, axes = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
for i, region in enumerate(('Europe', 'East Asia')):
    with np.load(root / f'{region}-cells.npz') as d:
        row, col = d['row'], d['col']
        mask = d['inside'] > 0
        density = d['people'] / d['area']
        farm = d['farm']
        print(f'{region}: area {d["inside"].sum():,.0f} km²; '
              f'population {np.sum(d["people"] * d["inside"] / d["area"]):,.0f}; '
              f'density range {density[mask].min():.3g}–{density[mask].max():.3g}; '
              f'farm range {farm[mask].min():.3g}–{farm[mask].max():.3g}')
        for j, (values, title, cmap, norm) in enumerate((
            (density, 'Estimated population density (people/km²)', 'magma', LogNorm(vmin=.1, vmax=100)),
            (farm, 'Climate–terrain suitability (0–1)', 'YlGn', plt.Normalize(0, 1)),
        )):
            arr = np.full((row.max()-row.min()+1, col.max()-col.min()+1), np.nan)
            arr[row[mask]-row.min(), col[mask]-col.min()] = values[mask]
            im = axes[i,j].imshow(arr, origin='lower', cmap=cmap, norm=norm, interpolation='nearest')
            axes[i,j].set_title(f'{region} — {title}')
            axes[i,j].axis('off')
            fig.colorbar(im, ax=axes[i,j], shrink=.75, extend='max' if j == 0 else 'neither')
fig.suptitle('Starting economic inputs, approximately 300 BCE', fontsize=15)
fig.text(.5, .005, 'Population: interpolated HYDE estimates; suitability: modern climate and terrain proxy.\nBoth are uncertain; suitability omits soils, irrigation and historical crops.', ha='center', fontsize=9)
fig.savefig(root / 'input-map.png', dpi=160, bbox_inches='tight')
