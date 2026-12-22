"""Standalone figures from saved experiment outputs; never reruns a simulation."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from engine import ROOT

OUT = ROOT / 'figures'
COLORS = {'undisturbed': '#555555', 'retain_no_network': '#007f73', 'reset_no_network': '#c76534',
          'retain_network': '#397cc1', 'reset_network': '#914c9e'}
LABELS = {'undisturbed': 'Undisturbed', 'retain_no_network': 'Capacity retained',
          'reset_no_network': 'Capacity reset', 'retain_network': 'Capacity + records retained',
          'reset_network': 'Capacity reset; records retained'}


def measurement():
    data = pd.read_csv(ROOT / 'measurement' / 'summary.csv')
    data = data.query('arm == "local" and threshold_km2 == 1000000')
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), layout='constrained')
    for ax, region in zip(axes, ('Europe', 'East Asia')):
        d = data[data.region == region]
        x = np.arange(4)
        for offset, ratio, color in [(-.19, 1., '#8c9da8'), (.19, .8, '#007f73')]:
            z = d[d.exit_ratio == ratio].sort_values('duration')
            ax.bar(x + offset, z.runs_with_loss, width=.36, color=color, alpha=.45)
            ax.bar(x + offset, z.runs_with_return, width=.36, color=color,
                   label=f'Exit at {ratio:g}m km²')
            for pos, row in zip(x + offset, z.itertuples()):
                ax.text(pos, row.runs_with_loss + .15, f'{row.runs_with_return}/{row.runs_with_loss}',
                        ha='center', fontsize=8)
        ax.set_xticks(x, ['0', '10', '25', '50'])
        ax.set_xlabel('Minimum high spell (years)')
        ax.set_title(region)
        ax.set_ylim(0, 12)
        ax.set_ylabel('Runs with a loss; solid portion returned')
    axes[0].legend(fontsize=8)
    fig.suptitle('Million-km² recurrence depends on how a collapse is defined · 24 histories per region')
    fig.savefig(OUT / 'measurement.png', dpi=180)
    fig.savefig(OUT / 'measurement.pdf')
    plt.close(fig)


def initialization():
    d = pd.read_csv(ROOT / 'initialization' / 'summary.csv')
    configs = [('control', 0, 'Original map'), ('fill', 20000, 'Fill unknown · 20k target'),
               ('fill', 60000, 'Fill unknown · 60k target'), ('hide', .25, 'Hide 25% of known area'),
               ('hide', .5, 'Hide 50% of known area'), ('synthetic', 20000, 'Replace all · 20k target'),
               ('synthetic', 60000, 'Replace all · 60k target')]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.3), sharex=True, sharey=True, layout='constrained')
    for ax, region in zip(axes, ('Europe', 'East Asia')):
        for i, (family, level, label) in enumerate(configs):
            z = d[(d.region == region) & (d.family == family) & (d.level == level)]
            x = z.median_largest_km2.to_numpy() / 1e6
            ax.plot([min(x), max(x)], [i, i], color='#007f73', lw=2)
            ax.scatter(x, np.full(len(x), i), color='#007f73', s=25)
        ax.axvline(1, color='.7', ls=':', lw=1)
        ax.set_title(region)
        ax.set_yticks(range(len(configs)), [c[2] for c in configs])
        ax.set_xlabel('Median endpoint largest state (million km²)')
        ax.set_xlim(0, 4.5)
    axes[0].invert_yaxis()
    fig.suptitle('Starting political assignments change the result\nEach point: one map realization, median of the same eight fresh dynamic seeds')
    fig.savefig(OUT / 'initialization.png', dpi=180)
    fig.savefig(OUT / 'initialization.pdf')
    plt.close(fig)


def collapse():
    rows = []
    for p in sorted((ROOT / 'collapse' / 'runs').glob('*.csv')):
        d = pd.read_csv(p)
        branch = p.stem.split('-seed')[1].split('-', 1)[1]
        d['branch'] = branch
        rows.append(d)
    data = pd.concat(rows, ignore_index=True)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout='constrained')
    for branch in COLORS:
        g = data[data.branch == branch].groupby('relative_year')
        for ax, metric in zip(axes, ('largest_footprint_share', 'footprint_collection_ratio')):
            z = g[metric].median()
            ax.plot(z.index, z, label=LABELS[branch], color=COLORS[branch], lw=1.8,
                    ls='--' if branch == 'undisturbed' else '-')
    axes[0].axhline(.8, color='.5', ls=':', lw=1)
    axes[0].set_ylabel('Largest single-government share of former territory')
    axes[1].set_ylabel('Direct collection / full-authority potential')
    for ax in axes:
        ax.set_xlabel('Years after branch')
        ax.set_ylim(0, 1.02)
    axes[1].legend(fontsize=7, loc='lower right')
    fig.suptitle('Administrative inheritance helps collection, with little territorial effect\nMedians of eight East Asian saved states; no European state qualified by year 1,500')
    fig.savefig(OUT / 'collapse.png', dpi=180)
    fig.savefig(OUT / 'collapse.pdf')
    plt.close(fig)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    measurement()
    initialization()
    collapse()
