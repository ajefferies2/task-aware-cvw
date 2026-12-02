"""Render one 300-dpi paper graph per PNG from the paired RTL sweeps."""
import csv
from math import exp, log
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
STUDY = OUT.parents[1]
QUANTA = (1, 4, 16, 64, 256)
NAMES = ("Opposite outcomes, shared PC", "Structured bursts", "Pseudorandom outcomes", "Opposite outcomes, separate PCs")
SHORT = ("Opposite outcomes\nshared PC", "Structured\nbursts", "Pseudorandom\noutcomes", "Opposite outcomes\nseparate PCs")
SLUG = ("opposite-shared-pc", "structured", "pseudorandom", "opposite-separate-pcs")
BLUE, TEAL = "#495e78", "#007c74"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,
                     "axes.spines.right":False,"axes.axisbelow":True,"axes.labelcolor":"#172b3c",
                     "text.color":"#172b3c","savefig.facecolor":"white"})


def load(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    keyed = {(int(r["workload"]),int(r["quantum"]),int(r["mode"])):r for r in rows}
    assert len(keyed)==len(rows)==40
    return keyed


def frame(title):
    fig, ax = plt.subplots(figsize=(8.5,4.85))
    fig.subplots_adjust(left=.115,right=.977,top=.79,bottom=.18)
    fig.text(.115,.939,title,fontsize=15,weight="bold")
    ax.grid(axis="y",color="#dbe1e5",linewidth=.7)
    ax.tick_params(length=0,pad=5)
    ax.spines[["left","bottom"]].set_color("#93a1a9")
    return fig, ax


def bars(title, ticks, series, xlabel, filename):
    fig,ax=frame(title)
    x=np.arange(len(ticks))
    ymax=max(max(values) for _, values in series)
    for i,(name,values) in enumerate(series):
        bars=ax.bar(x+(i-.5)*.37,values,.34,label=name,color=(BLUE,TEAL)[i])
        ax.bar_label(bars,labels=[f"{v:,}" for v in values],padding=3,fontsize=8)
    ax.set_xticks(x,ticks)
    ax.set_ylim(0,ymax*1.17)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Conditional direction misses")
    ax.set_xlabel(xlabel,labelpad=8)
    ax.legend(loc="lower left",bbox_to_anchor=(0,1.005),frameon=False,ncol=2,borderaxespad=0)
    fig.savefig(OUT/filename,dpi=300)
    plt.close(fig)


def main():
    folded=load(STUDY/"results.csv")
    plain=load(STUDY.parent/"entries-256/results.csv")
    for k,r in folded.items():
        for f in ("instructions","branches","hot_branches","switches","checksum"):
            assert r[f]==plain[k][f]==folded[k[0],k[1],0][f]
    labels=("Before: folded shared","After: folded task-partitioned")
    for w,title in enumerate(NAMES):
        series=[(label,[int(folded[w,q,m]["mispredictions"]) for q in QUANTA]) for m,label in enumerate(labels)]
        bars(title+" — branch misses",QUANTA,series,"Iterations per task slice (quantum)",
             "branch-misses-"+SLUG[w]+".png")
    def totals(data,mode):
        return [sum(int(data[w,q,mode]["mispredictions"]) for q in QUANTA) for w in range(4)]
    bars("Branch misses by benchmark",SHORT,
         [(labels[0],totals(folded,0)),(labels[1],totals(folded,1))],
         "Miss counts summed across the five measured quanta","branch-misses-by-benchmark.png")
    bars("Effect of address folding within task banks",SHORT,
         [("Before: plain task-partitioned",totals(plain,1)),("After: folded task-partitioned",totals(folded,1))],
         "Miss counts summed across the five measured quanta","folding-only-misses-by-benchmark.png")
    fig,ax=frame("Cycle reduction from task partitioning by benchmark")
    gain=[100*(1-exp(sum(log(int(folded[w,q,1]["cycles"])/int(folded[w,q,0]["cycles"])) for q in QUANTA)/len(QUANTA))) for w in range(4)]
    b=ax.bar(range(4),gain,color=TEAL,width=.53)
    ax.bar_label(b,labels=[f"{v:+.3f}%" for v in gain],padding=4)
    ax.set_ylim(min(0,min(gain)*1.35),max(gain)*1.23)
    ax.set_xticks(range(4),SHORT)
    ax.set_ylabel("Cycle reduction (%)")
    fig.text(.115,.85,"256 counters in both modes. Geometric mean of partitioned/shared cycle ratios over five quanta.",fontsize=10)
    fig.savefig(OUT/"cycle-reduction-by-benchmark.png",dpi=300)
    plt.close(fig)


if __name__=="__main__":
    main()
