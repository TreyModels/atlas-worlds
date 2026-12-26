"""Pupil and school-age population growth for the 17 saved stall cases."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

root = Path(__file__).resolve().parent
names = dict(ZWE='Zimbabwe', NAM='Namibia', BGD='Bangladesh', BLZ='Belize', NRU='Nauru',
             MWI='Malawi', PAN='Panama', ERI='Eritrea', GHA='Ghana', YEM='Yemen',
             HND='Honduras', ETH='Ethiopia', TZA='Tanzania', BDI='Burundi',
             LBR='Liberia', BEN='Benin', NGA='Nigeria')
d = pd.read_csv(root / 'paired_headcounts.csv').query("usable and role == 'stall'").sort_values('pupil_growth_pct')
assert set(d.code) == set(names)
fig, ax = plt.subplots(figsize=(9.0, 7.3))
fig.subplots_adjust(left=.30, right=.95, top=.81, bottom=.20)
fig.text(.045,.948,'How many more pupils did a “stalled” system enrol?',fontsize=18, weight='bold')
fig.text(.045,.898,'Five-year growth in 17 countries with little or no gain in the secondary gross enrolment ratio.',fontsize=10.8)
teal, rust = '#006d71','#9b4d19'
for row, v in enumerate(d.itertuples()):
    ax.plot([v.pupil_growth_pct,v.population_growth_pct],[row,row],color='#a4aaad',lw=1.25,zorder=1)
    ax.plot(v.population_growth_pct,row,'D',color=rust,ms=5,mfc='white',mew=1.3)
    ax.plot(v.pupil_growth_pct,row,'o',color=teal,ms=6)
ax.set_yticks(range(len(d)), [f'{names[v.code]}   {v.year}–{str(v.year+5)[-2:]}' for v in d.itertuples()],fontsize=9.5)
ax.axvline(0,color='#555',lw=.9)
ax.set_xticks([-10,0,10,20,30],['−10%','0%','10%','20%','30%'])
ax.set_xlim(-12,31)
ax.grid(axis='x',color='#e2e3e1',lw=.7)
ax.set_axisbelow(True)
ax.spines[['top','right','left']].set_visible(False)
ax.tick_params(axis='y',length=0,pad=9)
legend = [Line2D([],[],marker='o',color=teal,ls='',label='Secondary pupils of all ages'),
          Line2D([],[],marker='D',mfc='white',color=rust,ls='',label='Official secondary-age population')]
fig.legend(handles=legend,ncol=2,loc='upper left',bbox_to_anchor=(.032,.883),frameon=False)
fig.text(.045,.113,'Each row is one previously selected country and period. The gross ratio began at 30% to below 70% and gained at most',fontsize=9)
fig.text(.045,.087,'two percentage points, including declines. Official entry age or stage duration changed in Honduras and Burundi.',fontsize=9)
fig.text(.045,.061,'Tanzania uses the UIS series. The national statistical office reports a different trend for mainland schools.',fontsize=9)
fig.text(.045,.020,'UNESCO Institute for Statistics, February 2026 release. Values are published counts and estimates.',fontsize=8.6,color='#444')
fig.savefig(root/'secondary_stalls.png',dpi=175)
