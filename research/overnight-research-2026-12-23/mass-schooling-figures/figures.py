"""Build the six manuscript figures from the adjacent versioned analysis tables."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAVY, GOLD, GREY = "#174f67", "#9a511c", "#585e60"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":9, "axes.titlesize":10,
                     "axes.labelsize":9, "axes.spines.right":False, "axes.spines.top":False,
                     "axes.spines.left":False, "axes.spines.bottom":False,
                     "xtick.major.size":0, "ytick.major.size":0, "svg.fonttype":"none",
                     "pdf.fonttype":42, "axes.axisbelow":True, "savefig.facecolor":"white"})


def save(fig, name):
    for ext in ["png", "pdf"]:
        fig.savefig(HERE / f"{name}.{ext}", dpi=260, bbox_inches="tight", pad_inches=.07)
    plt.close(fig)


def history():
    data = pd.read_csv(ROOT / "global-history-dec26/regional_history.csv")
    regions = [("Eastern Asia","Eastern Asia"), ("South-eastern Asia","South-eastern Asia"),
               ("Southern Asia","Southern Asia"), ("Middle East and North Africa","Middle East / N. Africa"),
               ("Sub-Saharan Africa","Sub-Saharan Africa"), ("Latin America and the Caribbean","Latin America / Caribbean"),
               ("Europe","Europe"), ("Northern America","Northern America"), ("Oceania","Oceania")]
    fig, axes = plt.subplots(3, 3, figsize=(6.5,4.8), sharex=True, sharey=True)
    for ax, (region, label) in zip(axes.flat, regions):
        part = data[data.region.eq(region) & data.year.ge(1950)]
        for stage, colour, style in [("pri",NAVY,"-"), ("sec",GOLD,"--"), ("ter",GREY,":")]:
            values = part[part.stage.eq(stage)].sort_values("year")
            ax.plot(values.year, values["median"], color=colour, linestyle=style, linewidth=1.8)
        ax.set_title(f"{label} ({part.n.iloc[0]})", loc="left", fontsize=8.5)
        ax.grid(axis="y", alpha=.2); ax.set_xticks([1950,1980,2010])
        ax.set_yticks([0,50,100]); ax.tick_params(labelsize=8)
    fig.supylabel("Median adjusted enrolment (%)", x=.005, fontsize=9)
    fig.legend(axes.flat[0].lines, ["Primary","Secondary","Tertiary"], loc="upper center",
               ncol=3, frameon=False, bbox_to_anchor=(.52,1.05))
    fig.subplots_adjust(hspace=.60,wspace=.13,left=.105,bottom=.08,right=.98,top=.91)
    save(fig,"fig1-regional-history")


def matches():
    cases = pd.read_csv(HERE / "threshold_cases.csv").query('cap == 5 and comparison == "global"')
    fig, ax = plt.subplots(figsize=(6.45,2.5))
    for idx, (level, method, label) in enumerate([
        ("sec","nearest","Secondary · nearest"),("sec","all_mean","Secondary · all eligible"),
        ("ter","nearest","Tertiary · nearest"),("ter","all_mean","Tertiary · all eligible")]):
        group=cases[cases.level.eq(level)].sort_values("case")
        x=group[method].to_numpy()
        # Deterministic vertical offsets separate similar values at print size.
        y=idx+np.random.default_rng(20).uniform(-.14,.14,len(x))
        ax.scatter(x,y,s=10,facecolors="none",edgecolors=GREY,linewidths=.65)
        ax.scatter(np.median(x),idx,s=54,color=NAVY,marker="D",zorder=4)
    ax.set_yticks(range(4),["Secondary · nearest (55)","Secondary · all eligible (55)",
                            "Tertiary · nearest (23)","Tertiary · all eligible (23)"])
    ax.invert_yaxis();ax.axvline(0,color="#888",lw=.8);ax.grid(axis="x",alpha=.18)
    ax.set_xlabel("Prior enrolment at the preceding level, crossing minus comparison (pp)")
    ax.legend(handles=[Line2D([],[],ls="",marker="o",mfc="none",color=GREY,label="One crossing"),
                       Line2D([],[],ls="",marker="D",color=NAVY,label="Median across crossings")],
              ncol=2,frameon=False,loc="lower center",bbox_to_anchor=(.48,1.02),fontsize=8)
    fig.subplots_adjust(left=.30,bottom=.26,top=.83,right=.99)
    save(fig,"fig2-threshold-matches")


def interval(ax, y, value, lo, hi, colour=NAVY, marker="o", hollow=False):
    ax.hlines(y,lo,hi,color=colour,lw=1.3)
    ax.scatter(value,y,color="white" if hollow else colour,edgecolor=colour,s=22,marker=marker,zorder=4)


def flow():
    data=pd.read_csv(ROOT / "cross-level-dec26/estimates.csv").query("direction=='forward' and h==3")
    specs=[("Final primary → lower secondary","final_lower","main","all"),
           ("Adjust for both age populations","final_lower","demog_adjusted","all"),
           ("Omit the 34 paired systems","final_lower","main","outside34"),
           ("Allow a one-year gap","final_lower","gap","all"),
           ("Use disjoint periods","final_lower","main","disjoint"),
           ("Upper secondary → tertiary","upper_tertiary","main","all"),
           ("Secondary graduates → bachelor’s entrants","combined_graduates_bachelors","main","all")]
    fig,ax=plt.subplots(figsize=(6.5,2.95))
    labels=[]
    for i,(label,key,variant,sample) in enumerate(specs):
        sel=data[(data.link==key)&(data.variant==variant)&(data["sample"]==sample)]
        assert len(sel)==1
        row=sel.iloc[0];v=100*(1.1**row[["slope","lo","hi"]].astype(float)-1)
        interval(ax,i,*v,colour=NAVY if i<5 else GOLD,marker="o" if i<5 else "s")
        labels.append(f"{label}  ({row.systems})")
    ax.set_yticks(range(len(labels)),labels,fontsize=8);ax.invert_yaxis()
    ax.grid(axis="x",alpha=.18); ax.axvline(0,color="#888",lw=.8)
    ax.set_xlabel("Difference in later growth factor (%)")
    ax.axhline(4.5,color="#cacaca",lw=.65);fig.subplots_adjust(left=.47,right=.99,bottom=.21,top=.96)
    save(fig,"fig3-flow-checks")


def completion():
    data = pd.read_csv(ROOT / "seven-systems-dec26/matched_stage_systems.csv")
    thresholds = np.arange(50, 100.1, .25)
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.55), sharex=True, sharey=True)
    for ax, level, title in zip(axes, ["primary","lower","upper"],
                                ["Primary","Lower secondary","Upper secondary"]):
        for year, colour, style in [(2000,GREY,"--"), (2020,NAVY,"-")]:
            values = data[f"{year}_{level}_completion"]
            assert len(values) == values.count() == 160
            counts = [values.ge(q).sum() for q in thresholds]
            ax.step(thresholds, counts, where="pre", color=colour, ls=style, lw=1.8)
            ax.scatter(95, values.ge(95).sum(), color=colour, s=14)
        ax.axvline(95, color="#888", lw=.6, zorder=0)
        ax.set_title(title, loc="left", fontsize=9, fontweight="bold")
        ax.grid(axis="y", alpha=.18)
        ax.set_xticks([50,75,95]); ax.set_yticks([0,40,80,120,160]); ax.set_ylim(-4,164)
    axes[0].set_ylabel("Number of systems")
    fig.legend(axes[0].lines[:2], ["2000","2020"], loc="upper center", ncol=2, frameon=False)
    fig.supxlabel("Share of a cohort completing the level (%)", fontsize=9, y=.02)
    fig.subplots_adjust(left=.11, right=.98, bottom=.22, top=.71, wspace=.22)
    save(fig, "fig4-universal-completion")


def economies():
    rows = pd.read_csv(HERE / "textbook_macro_audit.csv").query("version == 'reported'")
    rows = rows.set_index(["outcome", "stage", "direction"], verify_integrity=True)
    assert len(rows) == 32
    fig,axes=plt.subplots(2,2,figsize=(6.6,4.65),sharex=True)
    names=["Real GDP per person","Export complexity","Tax revenue share of GDP","Wage employment share"]
    levels=["CR.MOD.1","CR.MOD.2","CR.MOD.3","GER.5T8"]
    for ax,key,title in zip(axes.flat,["log_real_gdp_pc","eci_sitc","GC.TAX.TOTL.GD.ZS","SL.EMP.WORK.ZS"],names):
        for i,school in enumerate(levels):
            for direction,shift,colour,shape in [("s_to_e",-.14,NAVY,"o"),("e_to_s",.14,GOLD,"s")]:
                row = rows.loc[(key, school, direction)]
                interval(ax,i+shift,row.estimate,row.correlation_low,row.correlation_high,colour,shape,direction=="e_to_s")
        ax.set_yticks(range(4),["Primary","Lower sec.","Upper sec.","Tertiary"],fontsize=8)
        ax.set_ylim(3.55,-.5);ax.set_title(title,loc="left",fontweight="bold",fontsize=9)
        ax.axvline(0,color="#888",lw=.8);ax.grid(axis="x",alpha=.18);ax.set_xticks([-.3,0,.3])
    limit=max(abs(rows.correlation_low.min()),abs(rows.correlation_high.max()))+.025
    axes[0,0].set_xlim(-limit,limit)
    fig.supxlabel("Partial correlation",fontsize=9,y=.015)
    fig.legend(handles=[Line2D([],[],color=NAVY,marker="o",label="Schooling changes first"),
                        Line2D([],[],color=GOLD,marker="s",mfc="white",label="Economy changes first")],
               loc="upper center",frameon=False,ncol=2,fontsize=8)
    fig.subplots_adjust(left=.13,right=.99,bottom=.12,top=.84,wspace=.40,hspace=.45)
    save(fig,"fig5-economic-directions")


def budgets():
    rows=pd.read_csv(ROOT / "spending-growth-dec26/pairs.csv").query(
        "stage=='all' and variant=='main'").sort_values("diff_later10")
    names={"IRL":"Ireland","SWE":"Sweden","JAM":"Jamaica","EGY":"Egypt","MLT":"Malta",
           "HUN":"Hungary","SEN":"Senegal","CMR":"Cameroon","SLV":"El Salvador","LBN":"Lebanon",
           "CHL":"Chile","LCA":"St Lucia","CZE":"Czechia","MNG":"Mongolia","CPV":"Cabo Verde",
           "MYS":"Malaysia","UKR":"Ukraine","PER":"Peru","ARM":"Armenia","THA":"Thailand","IRN":"Iran"}
    fig,ax=plt.subplots(figsize=(6.45,3.25))
    for i,r in enumerate(rows.itertuples()):
        ax.hlines(i,0,r.diff_later10,color="#b8c5ca");ax.scatter(r.diff_later10,i,color=NAVY,s=23)
    ax.set_yticks(range(len(rows)),[f"{names[r.higher]} / {names[r.comparison]} · {r.base}" for r in rows.itertuples()],fontsize=8)
    ax.set_xlabel("Difference in subsequent annual GDP growth per person (pp)")
    ax.set_xticks([-4,-2,0,2,4]);ax.axvline(0,color="#888",lw=.8);ax.grid(axis="x",alpha=.18)
    fig.subplots_adjust(left=.36,right=.99,bottom=.19,top=.98)
    save(fig,"fig6-budget-pairs")


if __name__ == "__main__":
    history()
    matches()
    flow()
    completion()
    economies()
    budgets()
