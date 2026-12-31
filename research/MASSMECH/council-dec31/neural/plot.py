"""Relative forecast errors using the joint country and time holdout."""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
root=Path(__file__).resolve().parent
data=pd.read_csv(root/'transfer.csv').query("scope=='all'").set_index('outcome')
fields=['primary_pupils','upper_pupils','wage_emp','tertiary_gross','upper_teachers','y_youth_u','age_high_25','jobs_skill_INT','upper_skilled','upper_completion']
labels=['Primary pupil count','Upper-secondary pupil count','Wage share of employment','Tertiary enrolment ratio','Upper-secondary teachers','Youth unemployment','High-skilled work, ages 25–29','High-skilled work, intermediate education','High-skilled work, upper secondary','Upper-secondary completion']
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False})
ink,grey,blue,orange='#152c43','#536475','#17638c','#b74d1f'
fig=plt.figure(figsize=(10.2,6.6))
fig.text(.055,.915,'How much did the neural network improve forecasts?',fontsize=17,weight='bold',color=ink)
fig.text(.055,.854,'Three-year changes in countries and later years held out of training',fontsize=11.5,color=grey)
ax=fig.add_axes([.395,.22,.54,.55])
ax.set_yticks(range(len(fields)),labels)
ax.invert_yaxis()
ax.tick_params(axis='y',length=0,pad=9)
ax.set_axisbelow(True)
ax.grid(axis='x',color='#e3e7eb')
ax.axvline(0,color=grey,lw=1)
for j,(key,color,marker,title) in enumerate([('flat',blue,'o','Compared with no change'),('ridge',orange,'s','Compared with ridge regression')]):
    ratio=100*(1-data.loc[fields,'network']/data.loc[fields,key])
    ax.scatter(ratio,[i+(j-.5)*.3 for i in range(len(fields))],s=36,color=color,marker=marker,label=title)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),frameon=False,ncol=2,fontsize=9.5)
ax.set_xlabel('Reduction in mean absolute error (%)',labelpad=9,color=ink)
fig.text(.055,.093,'Positive values favour the network. The three outcomes at the top passed the multiple-testing checks against both',fontsize=9,color=grey)
fig.text(.055,.061,'benchmarks and a forecast carrying recent growth forward. The ten outcomes shown are a subset of 59.',fontsize=9,color=grey)
fig.text(.055,.028,'Source  MASSMECH national panel. Training outcomes end in 2016. Test periods start in 2017–21.',fontsize=9,color=grey)
for s in ['png','pdf']:
    fig.savefig(root/('accuracy.'+s),dpi=170,metadata={'CreationDate':None,'ModDate':None} if s=='pdf' else None)
