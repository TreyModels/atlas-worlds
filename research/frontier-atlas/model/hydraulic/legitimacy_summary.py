"""Validate paired legitimacy runs and plot unified time and crisis fragmentation."""
import csv
from collections import defaultdict
from itertools import product
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from legitimacy_experiment import ARMS, OUT, PROFILES, REGIONS, write


def main():
    endpoint=[]
    for region in REGIONS:
        with (OUT/f"{region}-endpoints.csv").open(newline="") as f:
            endpoint.extend(csv.DictReader(f))
    index={(row["region"],row["profile"],row["arm"],int(row["seed"])):row for row in endpoint}
    seeds=sorted({key[-1] for key in index})
    assert len(index)==len(endpoint)
    assert set(index)==set(product(REGIONS,PROFILES,ARMS,seeds))
    for row in endpoint:
        assert 0<=int(row["years_unified"])<=int(row["years"])
        assert int(row["low_recognition_fragments"])<=int(row["fragments"])
        assert int(row["reunifications"])<=int(row["fragments"])
    differences=[]
    for region,profile in product(REGIONS,PROFILES):
        for first,second in (("weak_contingent","weak_fixed"),("strong_contingent","strong_fixed"),
                             ("weak_contingent","zero"),("strong_contingent","zero")):
            for metric in ("years_unified","reunifications","fragments","low_recognition_fragments"):
                diff=[int(index[region,profile,first,seed][metric])-int(index[region,profile,second,seed][metric])
                      for seed in seeds]
                differences.append(dict(region=region,profile=profile,arm=first,control=second,metric=metric,
                                        pairs=len(diff),mean_difference=mean(diff),
                                        positive=sum(d>0 for d in diff),negative=sum(d<0 for d in diff)))
    write(OUT/"paired-contrasts.csv",differences)
    fig,axes=plt.subplots(2,2,figsize=(12,8),sharex=True,layout="constrained")
    x=np.arange(len(ARMS))
    for col,region in enumerate(REGIONS):
        for i,(metric,title) in enumerate((("years_unified","Years unified"),("fragments","Fragmentations"))):
            ax=axes[i,col]
            for j,profile in enumerate(PROFILES):
                values=[mean(int(index[region,profile,arm,seed][metric]) for seed in seeds) for arm in ARMS]
                ax.bar(x + .18*(2*j-1),values,width=.33,label=profile.capitalize())
            ax.set(title=f"{region.title()} · {title}",xticks=x,
                   xticklabels=[arm.replace("_","\n").capitalize() for arm in ARMS])
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="outside lower center",ncol=2,frameon=False)
    fig.savefig(OUT/"legitimacy-comparison.png",dpi=170)
    print(f"Verified {len(endpoint)} trajectories across {len(seeds)} matched seeds")


if __name__=="__main__":
    main()
