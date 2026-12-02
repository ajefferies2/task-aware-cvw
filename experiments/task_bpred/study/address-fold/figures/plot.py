"""Render the final-design paper figures from checked-in RTL measurements."""
import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
TEAL, BLUE, INK, MUTED = "#00796d", "#38618b", "#152a3a", "#42596a"
QUANTA = (1, 4, 16, 64, 256)
WORKLOADS = ("Opposite outcomes, same PC", "Alternating bursts", "Pseudorandom", "Opposite outcomes, distinct PCs")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": INK,
                     "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})


def read_runs(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    data = {(int(r["workload"]), int(r["quantum"]), int(r["mode"])): r for r in rows}
    assert len(rows) == len(data) == 40
    return data


def page(title, subtitle):
    fig = plt.figure(figsize=(9, 4.8), facecolor="white")
    fig.text(.055, .935, title, fontsize=17, weight="bold")
    fig.text(.055, .87, subtitle, fontsize=10.5, color=MUTED)
    return fig


def slot(ax, x, y, label, color):
    ax.add_patch(FancyBboxPatch((x-.104, y-.064), .208, .128,
                                boxstyle="round,pad=0.009,rounding_size=.017",
                                facecolor="white", edgecolor=color, lw=1.7))
    ax.text(x, y, label, ha="center", va="center", color=color, weight="bold")


def mechanism():
    fig = page("How two branches find their counters",
               "One task bank contains 128 counters. Each counter remembers recent taken or not-taken outcomes.")
    for i, (heading, color) in enumerate((("Plain index", BLUE), ("Folded index", TEAL))):
        ax = fig.add_axes([.055 + i*.47, .19, .43, .57])
        ax.set(xlim=(0,1), ylim=(0,1))
        ax.axis("off")
        ax.text(.015, .94, heading, color=color, fontsize=14, weight="bold")
        for j, (name, addr) in enumerate((("Task loop", 0x80000438), ("Scheduler check", 0x80000638))):
            y = .63-j*.40
            low, high = (addr >> 2) & 127, (addr >> 9) & 127
            ax.text(.015,y+.07, name, fontsize=11, weight="bold")
            ax.text(.015,y-.02, f"0x{addr:08X}", fontsize=9.5, color=MUTED, family="monospace")
            ax.text(.015,y-.12, f"{low} XOR {high}" if i else f"Low bits = {low}", fontsize=10, color=color)
            target = y if i else .43
            ax.annotate("", (.737,target), (.42,y), arrowprops={"arrowstyle":"->","color":color,"lw":1.8})
            if i or j == 0:
                slot(ax,.855,target,f"Slot {low ^ high if i else low}",color)
    fig.text(.055,.075,"The addresses differ by 512 bytes. Folding uses that difference to separate the two updates.",fontsize=10)
    return fig


def suite(data):
    effects = [[100*(1-int(data[w,q,1]["cycles"])/int(data[w,q,0]["cycles"])) for q in QUANTA] for w in range(4)]
    flat = [v for row in effects for v in row]
    avg = 100*(1-math.exp(sum(math.log1p(-v/100) for v in flat)/len(flat)))
    wins = sum(v>0 for v in flat)
    fig=page("When task partitioning saves cycles",
             "Folded, task-partitioned predictor versus folded, shared predictor. Both use 256 two-bit counters.")
    ax=fig.add_axes([.33,.235,.625,.54])
    cmap=LinearSegmentedColormap.from_list("cycle_change", ["#a64d26","#fafafa","#007367"])
    norm=TwoSlopeNorm(vmin=-2.6,vcenter=0,vmax=2.6)
    ax.imshow(effects, cmap=cmap, norm=norm, aspect="auto")
    ax.set_xticks(range(5),QUANTA)
    ax.set_yticks(range(4),WORKLOADS)
    ax.tick_params(length=0,pad=7)
    ax.set_xlabel("Iterations per task slice (quantum)",labelpad=8)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for w,row in enumerate(effects):
        for q,v in enumerate(row):
            ax.text(q,w,f"{v:+.3f}%",ha="center",va="center",fontsize=10,
                    color="white" if v>1.65 else INK,weight="medium")
    for x in (.5,1.5,2.5,3.5): ax.axvline(x,color="white",lw=2)
    for y in (.5,1.5,2.5): ax.axhline(y,color="white",lw=2)
    fig.text(.055,.07,f"Positive = fewer cycles.  {wins} of 20 cases faster.  Geometric mean cycle reduction: {avg:.3f}%.",fontsize=10)
    return fig


def diagnosis(plain,folded):
    p, f = plain[0,4,1], folded[0,4,1]
    with (HERE/"case-by-address.csv").open() as source:
        rows=list(csv.DictReader(source))
    pcs=["0x80000438","0x80000638"]
    labels=["Task loop","Scheduler check","All other branches"]
    def misses(field):
        by_pc={r["pc"]:int(r[field]) for r in rows}
        return [by_pc[pc] for pc in pcs]+[sum(v for k,v in by_pc.items() if k not in pcs)]
    old,new=misses("plain_misses"),misses("folded_misses")
    assert sum(old)==int(p["mispredictions"]) and sum(new)==int(f["mispredictions"])
    fig=page("Where folding removed direction misses",
             "Opposite outcomes at the same branch address, quantum 4. Both runs use two task banks and 256 counters.")
    ax=fig.add_axes([.22,.27,.70,.48])
    for j,(series,color,label) in enumerate(((old,BLUE,"Plain index"),(new,TEAL,"Folded index"))):
        y=[i+(j-.5)*.31 for i in range(3)]
        ax.barh(y,series,height=.27,color=color,label=label,zorder=2)
        for pos,v in zip(y,series):
            ax.annotate(f"{v:,}",(v,pos),xytext=(5,0),textcoords="offset points",va="center",fontsize=9,color=color)
    ax.set_yticks(range(3),labels)
    ax.set_ylim(2.55,-.6)
    ax.set_xlim(0,max(old+new)*1.16)
    ax.set_xlabel("Direction mispredictions",labelpad=5)
    ax.grid(axis="x",color="#dbe2e5",lw=.8)
    ax.spines[["left","bottom"]].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(ncol=2,frameon=False,loc="lower left",bbox_to_anchor=(0,1.00),borderaxespad=0)
    fig.text(.055,.11,f"Total direction misses: {sum(old):,} → {sum(new):,}.    Total cycles: {int(p['cycles']):,} → {int(f['cycles']):,}.",fontsize=11,weight="bold")
    fig.text(.055,.052,f"Both runs retired {int(f['instructions']):,} instructions. Counts come from a full-core RTL trace.",fontsize=10,color=MUTED)
    return fig


def main():
    folded=read_runs(HERE.parent/"results.csv")
    plain=read_runs(HERE.parents[1]/"entries-256/results.csv")
    charts=[("1-counter-lookup",mechanism()),("2-suite-results",suite(folded)),("3-branch-misses",diagnosis(plain,folded))]
    with PdfPages(HERE/"folded-256-figures.pdf") as pdf:
        for name,fig in charts:
            pdf.savefig(fig)
            fig.savefig(HERE/f"{name}.pdf")
            fig.savefig(HERE/f"{name}.png",dpi=240)
            plt.close(fig)


if __name__=="__main__":
    main()
