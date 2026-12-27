"""Recalculate manuscript checks and plot the archived country-window estimates."""
import argparse
from io import BytesIO
from pathlib import Path
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
NAVY, RUST, GREY = "#15556c", "#9a4b23", "#535d64"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})


def write_plot(fig, name):
    fig.savefig(ROOT / (name + ".png"), dpi=250, bbox_inches="tight", pad_inches=.08)
    plt.close(fig)


def checks(repo, historical, figures):
    events = pd.read_csv(historical / "education-onset/history/episodes.csv")
    events = events.query("start == 1820 and window == 15")
    frames = []
    for first, second in [("pri", "sec"), ("sec", "ter")]:
        rows = events.loc[events[first + "_status"].eq("dated") & events[second + "_status"].eq("dated")]
        out = rows[["country", "code"]].assign(first=first, second=second,
                    earlier_stage_start=rows[first+"_year"], later_stage_start=rows[second+"_year"])
        out["order"] = np.select([out.earlier_stage_start < out.later_stage_start,
                                 out.earlier_stage_start > out.later_stage_start], ["earlier", "reversed"], "tie")
        frames.append(out)
    orders = pd.concat(frames)
    orders.to_csv(ROOT / "ordered-starts.csv", index=False)
    print(orders.groupby(["first","order"]).size())
    fee_path = "research/records/2026-11-25-e6e8-sequencing/results/e8_att_gt_SE.PRM.ENRR_verified8.csv"
    fees = pd.read_csv(BytesIO(subprocess.check_output(["git","-C",str(repo),"show","fb8b67e7:"+fee_path])))
    post = fees.query("1 <= event <= 6")
    country = post.groupby("g").att.agg(["count","mean"])
    country.to_csv(ROOT / "fee-country-means.csv")
    print("Fee estimates, equal country / event year:", country["mean"].mean(), post.groupby("event").att.mean().mean())
    case = pd.read_csv(figures/"threshold_cases.csv").query("cap==5 and level=='sec' and comparison=='global'")
    common = pd.read_csv(figures/"threshold_common_cases.csv")
    print("All-control medians:",case.all_mean.median(),common.query("level=='sec' and method=='all_mean' and geography=='global'")["median"].iloc[0])


def history(historical):
    cells = pd.read_csv(historical/"global-history-dec26/historical_cells.csv").query("1950 <= year <= 2010")
    assert cells.code.nunique() == 111 and cells.groupby(["year","stage"]).size().eq(111).all()
    fig, axes = plt.subplots(3,3,figsize=(7.1,5.0),sharex=True,sharey=True)
    regions = ["Eastern Asia","South-eastern Asia","Southern Asia","Middle East and North Africa",
               "Sub-Saharan Africa","Latin America and the Caribbean","Europe","Northern America","Oceania"]
    for ax,region in zip(axes.flat,regions):
        part = cells[cells.region==region]
        n = part.code.nunique()
        for level,color,style,label in [("pri",NAVY,"-","Primary"),("sec",RUST,"--","Secondary"),("ter",GREY,":","Tertiary")]:
            quantiles = part[part.stage==level].groupby("year").enrolment.quantile([.25,.5,.75]).unstack()
            ax.plot(quantiles.index,quantiles[.5],color=color,ls=style,label=label,lw=1.5)
            if n>=5:
                ax.fill_between(quantiles.index.to_numpy(),quantiles[.25].to_numpy(),quantiles[.75].to_numpy(),color=color,alpha=.10)
        label = region.replace(" and North Africa"," / N. Africa").replace(" and the Caribbean"," / Caribbean")
        ax.set_title(f"{label} ({n})",loc="left",fontsize=8.5)
        ax.set_xticks([1950,1980,2010]); ax.set_yticks([0,50,100]);ax.grid(axis="y",alpha=.16)
    fig.legend(*axes.flat[0].get_legend_handles_labels(),loc="upper center",ncol=3,frameon=False)
    fig.subplots_adjust(top=.87,hspace=.49,wspace=.14,left=.09)
    fig.supylabel("Adjusted enrolment (%)",fontsize=9)
    write_plot(fig,"figure1")


def matches(figures):
    points=pd.read_csv(figures/"threshold_cases.csv").query("cap==5 and comparison=='global'")
    fig,ax=plt.subplots(figsize=(7.0,2.65))
    for i,(stage,col) in enumerate([("sec","nearest"),("sec","all_mean"),("ter","nearest"),("ter","all_mean")]):
        x=points.loc[points.level==stage,col]
        ax.scatter(x,i+np.random.default_rng(20).uniform(-.12,.12,len(x)),facecolors="none",edgecolors=GREY,s=11,lw=.7)
        ax.scatter(x.median(),i+.24,marker="D",color=NAVY,s=24)
    ax.set_yticks(range(4),["Secondary · nearest","Secondary · all eligible","Tertiary · nearest","Tertiary · all eligible"])
    ax.invert_yaxis();ax.axvline(0,color="grey",lw=.7);ax.grid(axis="x",alpha=.17)
    ax.set_xlabel("Prior enrolment difference (percentage points)")
    write_plot(fig,"figure2")


def timing(figures):
    rows=pd.read_csv(figures/"direction-111/estimates.csv")
    rows=rows[rows.test.str.startswith("roll_three_start_dates") & rows.direction.ne("difference")]
    assert len(rows)==6 and rows.systems.eq(90).all() and rows.windows.eq(879).all()
    rows.to_csv(ROOT/"figure3-estimates.csv",index=False)
    fig,ax=plt.subplots(figsize=(7.2,2.75))
    for direction,offset,color,marker,label in [("primary_first",-.12,NAVY,"o","Primary intake first"),("secondary_first",.12,RUST,"s","Secondary rolls first")]:
        data=rows[rows.direction==direction]
        ax.errorbar(data.effect,data.gap+offset,xerr=[data.effect-data.low,data.high-data.effect],color=color,fmt=marker,label=label,ms=5,lw=1.3)
    ax.axvline(0,color="grey",lw=.9);ax.grid(axis="x",alpha=.15)
    ax.set_yticks(range(3),["Intervals share a year","Separate endpoints","One full year between"]);ax.invert_yaxis()
    ax.set_xlabel("Difference in later growth factor (%)")
    ax.legend(loc="lower left",bbox_to_anchor=(0,1),ncol=2,frameon=False)
    write_plot(fig,"figure3")


def macro(figures):
    rows=pd.read_csv(figures/"dynamics_results.csv")
    rows=rows[rows.series.str.match("^(GDP|ECI|tax|wage)_")]
    assert len(rows)==96 and rows.groupby("series")[["systems","windows"]].nunique().eq(1).all().all()
    rows.to_csv(ROOT/"figure6-estimates.csv",index=False)
    fig, axes=plt.subplots(4,2,figsize=(7.1,6.0),sharex=True,sharey=True)
    stages=["CR.MOD.1","CR.MOD.2","CR.MOD.3","GER.5T8"]
    for i,(outcome,label) in enumerate([("GDP","GDP per person"),("ECI","Export complexity"),("tax","Tax share"),("wage","Wage employment")]):
        for j,direction in enumerate(["se","es"]):
            ax=axes[i,j]
            for k,(timing,color,marker) in enumerate([("one_baseline",NAVY,"o"),("anchor_only",RUST,"s")]):
                subset=rows[rows.timing==timing].set_index("series").loc[[f"{outcome}_{stage}_{direction}" for stage in stages]]
                ax.errorbar(subset.estimate,np.arange(4)+(.13 if k else -.13),xerr=[subset.estimate-subset.correlation_low,subset.correlation_high-subset.estimate],fmt=marker,color=color,ms=3,lw=.9)
            ax.set_ylim(3.6,-.6);ax.axvline(0,color="#888",lw=.65);ax.grid(axis="x",alpha=.12)
            ax.set_yticks(range(4),["Primary","Lower secondary","Upper secondary","Tertiary"],fontsize=8)
            ax.set_title(label if i else label + ("  ·  schooling first" if j==0 else "  ·  economy first"),loc="left",fontsize=9)
    fig.legend(handles=[Line2D([],[],ls="",marker="o",color=NAVY,label="Outcome at start of earlier period"),Line2D([],[],ls="",marker="s",color=RUST,label="Outcome at end of earlier period")],loc="upper center",ncol=2,fontsize=8,frameon=False)
    fig.supxlabel("Partial correlation (pointwise 95% intervals)",fontsize=9)
    fig.subplots_adjust(left=.17,right=.99,top=.90,bottom=.09,hspace=.48,wspace=.20)
    write_plot(fig,"figure6")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    repo=parser.parse_args().repo.resolve()
    historical=repo/"research/overnight-research-2026-12-23"
    figures=historical/"mass-schooling-figures"
    checks(repo,historical,figures)
    history(historical); matches(figures); timing(figures); macro(figures)
