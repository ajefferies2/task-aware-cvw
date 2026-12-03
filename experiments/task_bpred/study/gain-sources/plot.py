"""Figures for the gain-sources study (see README.md). Run after run.sh."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
WORKLOADS = {"opposite_shared_pc": "Opposite outcomes\nshared PC", "structured": "Structured\nbursts",
             "pseudorandom": "Pseudorandom\noutcomes", "opposite_separate_pc": "Opposite outcomes\nseparate PCs",
             "embench": "Embench kernels\n(crc32, statemate)"}
SYNTHETIC = list(WORKLOADS)[:4]
BLUE, TEAL, ORANGE, INK, GRID = "#495e78", "#007c74", "#c8742c", "#172b3c", "#dbe1e5"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.axisbelow": True, "axes.labelcolor": INK,
                     "text.color": INK, "savefig.facecolor": "white"})


def load():
    """{workload: {mode: [rows sorted by quantum]}}"""
    runs = {}
    with (HERE / "results" / "results.csv").open() as f:
        for r in csv.DictReader(f):
            runs.setdefault(r["workload_name"], {}).setdefault(int(r["mode"]), []).append(r)
    for modes in runs.values():
        for rows in modes.values():
            rows.sort(key=lambda r: int(r["quantum"]))
    return runs


def total(rows, field):
    return sum(int(r[field]) for r in rows)


def frame(title, **kw):
    fig, axes = plt.subplots(figsize=(8.5, 4.85), squeeze=False, **kw)
    fig.subplots_adjust(left=.1, right=.97, top=.8, bottom=.2, wspace=.12)
    fig.text(.1, .93, title, fontsize=14, weight="bold")
    for ax in axes.flat:
        ax.grid(axis="y", color=GRID, linewidth=.7)
        ax.tick_params(length=0, pad=5)
        ax.spines[["left", "bottom"]].set_color("#93a1a9")
        ax.axhline(0, color="#93a1a9", linewidth=.8)
    return fig, axes.flat


def save(fig, name):
    fig.savefig(HERE / name, dpi=300)
    plt.close(fig)
    print(f"wrote {name}")


def gain_vs_interval(runs):
    """Cycle reduction at each switch interval: the gain is largest when tasks switch often."""
    fig, (syn, emb) = frame("1. The gain is largest when tasks switch often",
                            sharey=True, ncols=2, gridspec_kw={"width_ratios": (3, 1)})
    styles = {"opposite_shared_pc": (TEAL, "-"), "structured": (BLUE, "-"),
              "pseudorandom": (BLUE, "--"), "opposite_separate_pc": (ORANGE, "-")}
    for w in SYNTHETIC:
        shared, aware = runs[w][0], runs[w][1]
        x = [int(r["quantum"]) for r in shared]
        y = [100 * (1 - int(a["cycles"]) / int(s["cycles"])) for s, a in zip(shared, aware)]
        color, dash = styles[w]
        syn.plot(x, y, dash, color=color, linewidth=2, marker="o", markersize=5,
                 label=WORKLOADS[w].replace("\n", " "))
    syn.set_xscale("log", base=2)
    syn.set_xticks([1, 4, 16, 64, 256], ["1", "4", "16", "64", "256"])
    syn.set_xlabel("Iterations per time slice (fewer = more switches)", labelpad=8)
    syn.set_ylabel("Cycle reduction from task awareness (%)")
    syn.legend(loc="upper right", frameon=False, fontsize=8)
    shared, aware = runs["embench"][0], runs["embench"][1]
    x = np.arange(len(shared))
    y = [100 * (1 - int(a["cycles"]) / int(s["cycles"])) for s, a in zip(shared, aware)]
    emb.plot(x, y, color=TEAL, linewidth=2, marker="o", markersize=5)
    emb.set_xticks(x, [f"{int(r['quantum']):,}" for r in shared])
    emb.set_xlabel("Kernel runs per time slice", labelpad=8)
    emb.set_title("Embench kernels", fontsize=10, loc="left")
    save(fig, "1-gain-vs-interval.png")


def gain_sources(runs):
    """Misses removed by task awareness, split by the code the branch lives in."""
    fig, (ax,) = frame("2. Where the removed misses are: task code and scheduler code")
    x = np.arange(len(WORKLOADS))
    for i, (part, label, color) in enumerate((("task", "Task code (tasks stop overwriting each other)", TEAL),
                                              ("scheduler", "Scheduler code (its branch is predicted per task)", ORANGE))):
        field = f"{part}_code_mispredictions"
        values = [total(runs[w][0], field) - total(runs[w][1], field) for w in WORKLOADS]
        bars = ax.bar(x + (i - .5) * .37, values, .34, label=label, color=color)
        ax.bar_label(bars, labels=[f"{v:+,}" for v in values], padding=3, fontsize=8)
    ax.set_xticks(x, list(WORKLOADS.values()))
    ax.set_ylabel("Direction misses removed, all intervals")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.margins(y=.15)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.005), frameon=False, ncol=1, borderaxespad=0, fontsize=8)
    save(fig, "2-gain-sources.png")


def pollution(runs):
    """Miss rate of the measured branch just after a switch and for the rest of the slice."""
    fig, (early, late) = frame("3. A shared predictor misses most right after a switch", sharey=True, ncols=2)
    x = np.arange(len(WORKLOADS))
    for i, (mode, label, color) in enumerate(((0, "Shared", BLUE), (1, "Task-aware", TEAL))):
        post, rest = [], []
        for w in WORKLOADS:
            rows = runs[w][mode]
            hot, hot_m = total(rows, "hot_branches"), total(rows, "hot_mispredictions")
            ps, ps_m = total(rows, "post_switch_branches"), total(rows, "post_switch_mispredictions")
            post.append(100 * ps_m / ps if ps else 0)
            rest.append(100 * (hot_m - ps_m) / (hot - ps) if hot > ps else 0)
        for ax, values in ((early, post), (late, rest)):
            bars = ax.bar(x + (i - .5) * .37, values, .34, label=label, color=color)
            ax.bar_label(bars, labels=[f"{v:.1f}" for v in values], padding=2, fontsize=7)
    for ax, title in ((early, "First 32 measured branches after a switch"), (late, "Rest of the time slice")):
        ax.set_title(title, fontsize=10, loc="left")
        ax.set_xticks(x, ["Opposite\nshared PC", "Structured", "Pseudo-\nrandom", "Opposite\nseparate PCs", "Embench"], fontsize=8)
    early.set_ylabel("Measured-branch miss rate (%)")
    early.legend(loc="upper right", frameon=False)
    save(fig, "3-post-switch-misses.png")


def main():
    runs = load()
    gain_vs_interval(runs)
    gain_sources(runs)
    pollution(runs)


if __name__ == "__main__":
    main()
