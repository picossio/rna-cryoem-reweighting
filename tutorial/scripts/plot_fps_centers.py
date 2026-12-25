"""Stage 1 figure: the prior in a 2-D CV space with the FPS centers of each set on top.

One panel per set. Grey points are all trajectory frames, crosses are that set's centers,
the star is the reference (closed) state at RMSD 0, and the center closest to it is labelled.

Example:
  python plot_fps_centers.py --cv_x rmsd.dat --cv_y mc.dat --ref_y 18.7 \
      --centers "clusters/20_clusters/set_{set_id}/center_idx.npy" --sets 0,1,2 --seeds 42,12345,162 \
      --xlabel "RMSD to closed state (Å)" --ylabel "MC/MCR distance (Å)" --out fps.png
"""
import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, INK, MUTED, POINT, AXIS = "#257de0", "#1f1f1f", "#6b6b6b", "#c4c4c4", "#c2c2c2"


def load_cv(path):
    x = np.loadtxt(path)
    return x[:, -1] if x.ndim > 1 else x


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cv_x", required=True, help="Per-frame CV on the x axis (an RMSD to the reference).")
    p.add_argument("--cv_y", required=True, help="Per-frame CV on the y axis.")
    p.add_argument("--xlabel", required=True)
    p.add_argument("--ylabel", required=True)
    p.add_argument("--centers", required=True, help="center_idx.npy path template with {set_id}.")
    p.add_argument("--sets", default="0,1,2")
    p.add_argument("--seeds", default=None, help="Seeds, for the panel titles only.")
    p.add_argument("--ref_y", type=float, default=None,
                   help="y value of the reference state (drawn as a star at x=0); omit to skip.")
    p.add_argument("--ref_label", default="closed state")
    p.add_argument("--out", required=True)
    a = p.parse_args()

    x, y = load_cv(a.cv_x), load_cv(a.cv_y)
    sets = [int(s) for s in a.sets.split(",")]
    seeds = a.seeds.split(",") if a.seeds else [None] * len(sets)
    fig, axes = plt.subplots(1, len(sets), figsize=(5.2 * len(sets), 4.4), dpi=200, sharex=True, sharey=True,
                             squeeze=False)
    for ax, s, seed in zip(axes[0], sets, seeds):
        ci = np.load(a.centers.format(set_id=s))
        ax.scatter(x, y, s=1.5, color=POINT, lw=0, rasterized=True, label=f"prior frames ({len(x):,})", zorder=1)
        ax.scatter(x[ci], y[ci], s=40, marker="x", color=BLUE, lw=2.2, label=f"cluster centers ({len(ci)})", zorder=3)
        if a.ref_y is not None:
            ax.scatter([0], [a.ref_y], s=70, marker="*", color=INK, lw=0, label=a.ref_label, zorder=4)
        k = ci[np.argmin(x[ci])]
        ax.annotate(f"closest center: {x[k]:.1f} Å", xy=(x[k], y[k]), xytext=(0.45, 0.07),
                    textcoords="axes fraction", fontsize=8.5, color=INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8, connectionstyle="arc3,rad=0.15"))
        ax.set_title(f"Set {s}" + (f" (seed {seed})" if seed else ""), loc="left", fontsize=10, color=INK)
        ax.set_xlabel(a.xlabel)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(AXIS)
        ax.grid(color="#ececec", lw=0.8, zorder=0)
        ax.tick_params(colors=MUTED)
    axes[0, 0].set_ylabel(a.ylabel)
    axes[0, 0].legend(frameon=False, fontsize=8.5, loc="upper left", markerscale=1.0)
    fig.tight_layout()
    fig.savefig(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
