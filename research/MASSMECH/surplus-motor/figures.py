"""Draw all manuscript exhibits as searchable vector PDFs from the Atlas archive."""
import argparse
import json
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("repo", type=Path)
research = parser.parse_args().repo / "research"
base = research / "overnight-research-2026-12-23"
archive = research / "MASSMECH/reader-revision"
figdata = base / "mass-schooling-figures"
root = Path(__file__).resolve().parent
out = root / "figures"
out.mkdir(exist_ok=True)
blue, rust, teal, ink, grey = "#175684", "#AB4722", "#097568", "#192F42", "#596978"
mpl.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.titlesize":9.4,
    "axes.titleweight":"bold","axes.titlelocation":"left","axes.labelcolor":ink,
    "axes.edgecolor":"#bfcbd2","text.color":ink,"ytick.color":ink,"xtick.color":ink,
    "axes.spines.top":False,"axes.spines.left":False,"axes.spines.right":False,
    "axes.axisbelow":True,"ytick.major.size":0,"xtick.major.size":2.5,"grid.color":"#dce3e7",
    "grid.linewidth":.55,"svg.fonttype":"none","svg.hashsalt":"massmech","pdf.fonttype":42,"legend.frameon":False,"legend.fontsize":8.6})

descriptions = json.loads((out/"alt-text.json").read_text())

def save(fig, name):
    fig.savefig(out / (name+".pdf"),bbox_inches="tight",pad_inches=.055,metadata={"CreationDate":None,"Subject":descriptions[name]})
    fig.savefig(out / (name+".svg"),bbox_inches="tight",pad_inches=.055,
                metadata={"Date":None,"Title":name,"Description":descriptions[name]})
    svg = out / (name+".svg")
    markup = svg.read_text().replace("<metadata>", "<desc>"+descriptions[name]+"</desc>\n <metadata>", 1)
    svg.write_text(markup)
    plt.close(fig)

def legend(fig, items, columns):
    keys = [Line2D([],[],ls="",color=c,marker=m,ms=5,label=s) for c,m,s in items]
    fig.legend(handles=keys,ncol=columns,loc="upper center",handletextpad=.3,columnspacing=1.35)

def horizontal(ax):
    ax.grid(axis="x")
    ax.axvline(0,color="#7e8a93",lw=.85,zorder=1)

def interval(ax, x, low, high, y, color, marker):
    ax.hlines(y,low,high,color=color,lw=1.3)
    ax.scatter(x,y,s=25,marker=marker,c=color,edgecolors="white",linewidths=.55,zorder=4)

def histories():
    cells = pd.read_csv(base/"global-history-dec26/historical_cells.csv").query("1950 <= year <= 2010")
    assert cells.groupby(["year","stage"]).size().eq(111).all()
    names = ["Eastern Asia","South-eastern Asia","Southern Asia","Middle East and North Africa",
             "Sub-Saharan Africa","Latin America and the Caribbean","Europe","Northern America","Oceania"]
    fig,axes = plt.subplots(3,3,figsize=(7.35,5.85),sharex=True,sharey=True)
    for ax,region in zip(axes.flat,names):
        rows = cells[cells.region==region]
        n = rows.code.nunique()
        for stage,color,style,label in [("pri",blue,"-","Primary"),("sec",rust,"--","Secondary"),("ter",teal,":","Tertiary")]:
            q = rows[rows.stage==stage].groupby("year").enrolment.quantile([.25,.5,.75]).unstack()
            ax.plot(q.index,q[.5],color=color,ls=style,label=label,lw=1.9)
            if n>=5:
                ax.fill_between(q.index.to_numpy(),q[.25].to_numpy(),q[.75].to_numpy(),color=color,alpha=.12,lw=0)
        short = region.replace(" and North Africa"," / N. Africa").replace(" and the Caribbean"," / Caribbean")
        ax.set_title(f"{short} ({n})",fontsize=8.4)
        ax.set_xticks([1950,1980,2010])
        ax.set_yticks([0,50,100])
        ax.grid(axis="y")
    fig.legend(*axes.flat[0].get_legend_handles_labels(),loc="upper center",ncol=3)
    fig.subplots_adjust(top=.875,hspace=.43,wspace=.18,left=.08,right=.99)
    fig.supylabel("Adjusted enrolment (%)",fontsize=9,x=.0)
    save(fig,"01-history")

def threshold():
    points = pd.read_csv(figdata/"threshold_cases.csv").query("cap==5 and comparison=='global'")
    fig,ax = plt.subplots(figsize=(6,2.8))
    rng = np.random.default_rng(20)
    for i,(stage,col) in enumerate([("sec","nearest"),("sec","all_mean"),("ter","nearest"),("ter","all_mean")]):
        x = points.loc[points.level==stage,col]
        ax.scatter(x,i+rng.uniform(-.15,.15,len(x)),facecolors="none",edgecolors="#93A6B2",s=16,lw=.62,zorder=2)
        median = x.median()
        ax.scatter(median,i+.26,marker="D",color=blue,s=35,edgecolors="white",linewidths=.85,zorder=6)
        ax.text(65,i,f"{median:+.1f}" if median else "0.0",ha="right",va="center",weight="bold",color=blue)
    ax.text(65,-.55,"Median",ha="right",size=8.5,color=blue)
    ax.set_yticks(range(4),["Secondary · nearest","Secondary · all eligible","Tertiary · nearest","Tertiary · all eligible"])
    ax.set_ylim(3.55,-.62)
    ax.set_xlim(-28,66)
    ax.set_xticks(range(-20,51,10))
    ax.axhline(1.55,color="#dce3e7",lw=.7)
    horizontal(ax)
    ax.set_xlabel("Difference in prior enrolment (percentage points)")
    save(fig,"02-thresholds")

def timing():
    data = pd.read_csv(archive/"intake-estimates.csv")
    fig,axes = plt.subplots(1,2,figsize=(6.35,3.35),sharex=True,sharey=True)
    items = [(blue,"o","Imputation with secondary rolls"),(rust,"s","Imputation without rolls"),(teal,"D","Reported dates only")]
    for ax,direction,title in zip(axes,["primary_first","secondary_first"],["Primary intake first","Secondary rolls first"]):
        for i,model in enumerate(["all__with_rolls","all__without_rolls","reported__reported_only"]):
            rows = data[(data.test==model)&(data.direction==direction)]
            interval(ax,rows.effect,rows.low,rows.high,rows.gap+(i-1)*.22,*items[i][:2])
        ax.set_title(title)
        horizontal(ax)
        ax.set_xticks([-2,0,2,4,6])
    axes[0].set_yticks(range(3),["Shared year","Distinct endpoints","Full year between"])
    axes[0].set_ylim(2.5,-.5)
    legend(fig,items,2)
    fig.supxlabel("Difference in the later three-year growth factor (%)",fontsize=9,y=.015)
    fig.subplots_adjust(top=.71,bottom=.2,left=.12,right=.985,wspace=.09)
    save(fig,"03-timing")

def forecasting():
    scores = pd.read_csv(root/"timing/scores.csv")
    items = [(teal,"o","All eligible dates"),(rust,"s","Dates shared across horizons")]
    fig,axes = plt.subplots(1,2,figsize=(6.55,3.75),sharex=True,sharey=True)
    for ax,(direction,title) in zip(axes,[("primary_intake to lower_roll","Predict secondary rolls"),("lower_roll to primary_intake","Predict final primary intake")]):
        for i,sample in enumerate(["available","common"]):
            frame = scores[(scores.direction==direction)&(scores["sample"]==sample)].set_index("horizon").loc[["0_to_1","0_to_3","0_to_6","1_to_6"]]
            interval(ax,frame["pct_change"],frame.family_low,frame.family_high,np.arange(4)+(i-.5)*.31,*items[i][:2])
        ax.set_title(title,pad=9)
        horizontal(ax)
        ax.set_xlim(-29,36)
        ax.set_xticks([-20,-10,0,10,20,30])
        ax.axvspan(-29,0,color="#eff7f4",zorder=-1)
    axes[0].set_yticks(range(4),["Now to year 1","Now to year 3","Now to year 6","Year 1 to year 6"])
    axes[0].set_ylim(3.49,-.49)
    legend(fig,items,2)
    fig.subplots_adjust(top=.78,bottom=.2,left=.11,right=.99,wspace=.1)
    fig.supxlabel("Change in mean squared error (%)  ·  Lower values favour adding the other level",fontsize=8.7,y=.02)
    save(fig,"03b-forecasts")

def completion():
    data = pd.read_csv(base/"seven-systems-dec26/matched_stage_systems.csv")
    fig,axes = plt.subplots(1,3,figsize=(7.15,3),sharex=True,sharey=True)
    for ax,level,title in zip(axes,["primary","lower","upper"],["Primary","Lower secondary","Upper secondary"]):
        for year,color,style in [(2000,grey,"--"),(2020,blue,"-")]:
            values = data[f"{year}_{level}_completion"]
            assert len(values)==values.count()==160
            ticks = np.unique(np.r_[50,95,100,values[values>=50].to_numpy()])
            ax.step(ticks,[values.ge(q).sum() for q in ticks],where="pre",color=color,ls=style,lw=1.7,label=str(year))
            ax.scatter(95,values.ge(95).sum(),color=color,s=20,zorder=5)
        ax.axvline(95,color="#657D8A",lw=.95,ls=(0,(3,2)),zorder=1.8)
        ax.set_title(title)
        ax.grid(axis="y")
        ax.set_xticks([50,75,95])
        ax.set_yticks([0,40,80,120,160])
        ax.set_ylim(-5,183)
        ax.text(.98,.925,f"2020: {values.ge(95).sum()} at 95%",transform=ax.transAxes,ha="right",color=blue,fontsize=8.5,
                bbox=dict(facecolor="white",edgecolor="none",pad=1.5))
    axes[0].set_ylabel("Number of systems")
    fig.legend(*axes[0].get_legend_handles_labels(),loc="upper center",ncol=2)
    fig.supxlabel("Share of a cohort completing the level (%)",fontsize=9,y=.02)
    fig.subplots_adjust(left=.10,right=.98,bottom=.22,top=.73,wspace=.22)
    save(fig,"04-completion")

def fees():
    curve = pd.read_csv(archive/"inputs/e8_event_SE.PRM.ENRR_verified8.csv")
    estimates = pd.read_csv(archive/"fee-estimates.csv")
    fig,(a,b) = plt.subplots(1,2,figsize=(7.25,3.45),sharey=True,gridspec_kw={"width_ratios":[1.5,1]})
    a.errorbar(curve.event,curve.att,yerr=[curve.att-curve.ci_lo,curve.ci_hi-curve.att],fmt="o",color=blue,ms=4.6,lw=1.3)
    a.scatter([-1],[0],facecolor="white",edgecolor=blue,s=26,zorder=4)
    a.axvline(-1,color=grey,lw=.8,ls=":")
    a.axhline(0,color=grey,lw=.7)
    a.grid(axis="y")
    a.set_xticks([-5,-3,-1,0,2,4,6])
    a.set_xlabel("Years from fee abolition")
    a.set_ylabel("Enrolment difference (pp)")
    a.set_title("Change from year −1",fontsize=9)
    rows = estimates.query("exclude and matched and stat=='years_1_to_6'").sort_values("base",ascending=False)
    b.errorbar(np.arange(3),rows.value,yerr=[rows.value-rows.low,rows.high-rows.value],fmt="s",color=rust,ms=5,lw=1.35)
    for i,value in enumerate(rows.value):
        b.text(i,43,f"+{value:.2f}",ha="center",va="bottom",color=rust,weight="bold",fontsize=8.4)
    b.set_xticks(range(3),["1 year","3 years","5 years"])
    b.set_xlim(-.53,2.53)
    b.set_ylim(-12,52)
    b.set_xlabel("Baseline before abolition")
    b.axhline(0,color=grey,lw=.7)
    b.grid(axis="y")
    b.set_title("Average over years 1–6",fontsize=9)
    fig.tight_layout()
    save(fig,"05-fees")

def macro():
    rows = pd.read_csv(research/"MASSMECH/review-revision/figure6-estimates.csv")
    stages = ["CR.MOD.1","CR.MOD.2","CR.MOD.3","GER.5T8"]
    items = [(blue,"o","Outcome at start of earlier period"),(rust,"s","Outcome at end of earlier period")]
    fig,axes = plt.subplots(4,2,figsize=(7.35,7.3),sharex=True,sharey=True)
    for i,(outcome,label) in enumerate([("GDP","GDP per person"),("ECI","Export complexity"),("tax","Tax share"),("wage","Wage employment")]):
        for j,direction in enumerate(["se","es"]):
            ax = axes[i,j]
            for k,timing in enumerate(["one_baseline","anchor_only"]):
                ids = [f"{outcome}_{stage}_{direction}" for stage in stages]
                frame = rows[rows.timing==timing].set_index("series").loc[ids]
                interval(ax,frame.estimate,frame.correlation_low,frame.correlation_high,np.arange(4)+(.16 if k else -.16),*items[k][:2])
            ax.set_ylim(3.6,-.6)
            horizontal(ax)
            ax.set_yticks(range(4),["Primary","Lower secondary","Upper secondary","Tertiary"],fontsize=8.6)
            ax.set_title(label if i else label+("  ·  schooling first" if j==0 else "  ·  economy first"),fontsize=9.1)
    legend(fig,items,2)
    fig.supxlabel("Partial correlation (pointwise 95% intervals)",fontsize=9,y=.015)
    fig.subplots_adjust(left=.17,right=.99,top=.90,bottom=.09,hspace=.39,wspace=.16)
    save(fig,"06-macro")

def budgets():
    rows = pd.read_csv(base/"spending-growth-dec26/pairs.csv").query("stage=='all' and variant=='main'").sort_values("diff_later10")
    names = {"IRL":"Ireland","SWE":"Sweden","JAM":"Jamaica","EGY":"Egypt","MLT":"Malta",
           "HUN":"Hungary","SEN":"Senegal","CMR":"Cameroon","SLV":"El Salvador","LBN":"Lebanon",
           "CHL":"Chile","LCA":"St Lucia","CZE":"Czechia","MNG":"Mongolia","CPV":"Cabo Verde",
           "MYS":"Malaysia","UKR":"Ukraine","PER":"Peru","ARM":"Armenia","THA":"Thailand","IRN":"Iran"}
    fig,ax = plt.subplots(figsize=(4.85,3.9))
    for i,row in enumerate(rows.itertuples()):
        value = row.diff_later10
        color = blue if value>=0 else rust
        ax.hlines(i,0,value,color=color,lw=1.15)
        ax.scatter(value,i,color=color,s=24)
        ax.text(4.2,i,f"{value:+.2f}".replace("-","−"),va="center",ha="left",color=color,fontsize=8.4)
    ax.set_yticks(range(len(rows)),[f"{names[r.higher]} / {names[r.comparison]} · {r.base}" for r in rows.itertuples()],fontsize=8.5)
    ax.set_xlabel("Difference in annual GDP growth per person (pp)")
    ax.set_xticks([-4,-2,0,2,4])
    ax.set_xlim(-4.15,5.4)
    horizontal(ax)
    save(fig,"A1-budgets")

for draw in (histories,threshold,timing,forecasting,completion,fees,macro,budgets):
    draw()
