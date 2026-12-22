"""Plot selected historical events and derived scale sensitivity only."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / 'figures'


def scale():
    d = pd.read_csv(HERE / 'recalculated/summary.csv')
    d = d.query('suite == "checkpoint" and duration == 50 and exit_ratio == .8')
    groups = [('Europe', 'baseline'), ('East Asia', 'baseline'), ('Europe', 'local'), ('East Asia', 'local')]
    labels = ['Europe · economic control', 'East Asia · economic control', 'Europe · local autonomy', 'East Asia · local autonomy']
    values = np.array([d[(d.region == region) & (d.arm == arm)].sort_values('rome_fraction').formed.to_numpy() for region, arm in groups])
    fig, ax = plt.subplots(figsize=(9, 3.5), layout='constrained')
    im = ax.imshow(values, cmap='YlGnBu', vmin=0, vmax=24, aspect='auto')
    for i in range(4):
        for j in range(5):
            ax.text(j, i, f'{values[i,j]}/24', ha='center', va='center',
                    color='white' if values[i,j] > 13 else 'black', fontsize=12)
    ax.set_yticks(range(4), labels)
    ax.set_xticks(range(5), ['60%\n1.553m', '70%\n1.812m', '80%\n2.071m', '100%\n2.588m', '200%\n5.176m'])
    ax.set_xlabel('Fraction of Rome’s European-window footprint around 117 CE; threshold km²')
    ax.set_title('Saved histories reaching a 50-year territorial-scale spell\nThese are simulated size outcomes, not historical hegemony estimates', fontsize=12)
    fig.savefig(OUT / 'scale-sensitivity.png', dpi=180)
    fig.savefig(OUT / 'scale-sensitivity.pdf')
    plt.close(fig)


def chronology():
    panels = [
      ('Yuan', [(1260,1264,'Contested accession'),(1271,1272,'Yuan name'),(1276,1279,'Southern conquest'),
                (1304,1304,'Inter-khanate recognition'),(1368,1368,'Court retreat'),(1368,1388,'Post-retreat continuity; endpoint disputed')]),
      ('Byzantium', [(1204,1204,'Capital lost; rival governments'),(1261,1261,'Capital recovered; partial territory'),
                     (1372,1373,'Ottoman dependency documented'),(1453,1453,'Constantinople conquered'),
                     (1460,1460,'Morea/Mystras conquered'),(1461,1461,'Independent Trebizond conquered')]),
      ('Carolingians', [(751,751,'Royal title'),(774,774,'Lombard conquest'),(800,800,'Imperial coronation'),
                       (802,802,'Missi instructions'),(840,843,'Civil war and partition'),(884,887,'Brief common-crown reassembly'),(887,888,'Fragmentation')]),
      ('Habsburgs', [(1526,1526,'Bohemian/Hungarian crown claims'),(1527,1527,'Coordinating offices'),
                     (1556,1556,'War council'),(1555,1564,'Branch and patrimonial divisions'),
                     (1749,1750,'Austrian-Bohemian core reforms'),(1804,1806,'Austrian title; HRE office ends')])]
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), layout='constrained')
    for ax, (name, events) in zip(axes.flat, panels):
        y = np.arange(len(events))
        a = np.array([e[0] for e in events]); b = np.array([e[1] for e in events])
        midpoint = (a + b) / 2
        ax.errorbar(midpoint, y, xerr=(b-a)/2, fmt='o', color='#007f73', capsize=3, lw=2, ms=5)
        ax.set_yticks(y, [e[2] for e in events], fontsize=8)
        ax.invert_yaxis()
        ax.set_title(name)
        ax.set_xlabel('Calendar year CE · each panel has its own time scale')
        ax.grid(axis='x', color='.9', lw=.7)
        width = max(40, b.max() - a.min())
        ax.set_xlim(a.min() - .07*width, b.max() + .07*width)
    fig.suptitle('Selected transitions distinguish titles, territory and authority\nPoints and ranges mark events or dating intervals, not continuous unified-state spells', fontsize=13)
    fig.savefig(OUT / 'historical-transitions.png', dpi=180)
    fig.savefig(OUT / 'historical-transitions.pdf')
    plt.close(fig)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    scale()
    chronology()
