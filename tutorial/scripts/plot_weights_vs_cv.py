"""Stage 3 figure: reweighted population vs a collective variable (CV).

Each set has its own cluster centers, so the weights are summed into CV bins per set,
then shown as mean ± SD over sets (bars). The prior is the fraction of all trajectory
frames per bin (outline). The junk column is excluded and the conformational weights
are renormalised to 100 %.

Example:
  python plot_weights_vs_cv.py --cv traj/rmsd_to_closed_1GID_stride16.dat \
      --xlabel "RMSD to closed P4-P6 (1GID, BB2 beads) [Å]" \
      --centers "clusters/martini_stride16/20_clusters/set_{set_id}/center_idx.npy" \
      --weights "reweight/set_{set_id}/J1840/weights.pt" --sets 0,1,2 --n_clusters 20 \
      --bin_width 2.5 --out figures/weights_vs_rmsd_20clusters.png
"""
import argparse
import numpy as np
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, INK, MUTED, AXIS = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b", "#c2c2c2"


def load_cv(path):
    x = np.loadtxt(path)
    return x[:, -1] if x.ndim > 1 else x


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cv", required=True, help="Per-frame CV file (last column used), same frames as Stage 1.")
    p.add_argument("--xlabel", required=True)
    p.add_argument("--centers", required=True, help="center_idx.npy path template with {set_id}.")
    p.add_argument("--weights", required=True, help="Stage 3 weights path template with {set_id}.")
    p.add_argument("--sets", default="0,1,2")
    p.add_argument("--n_clusters", type=int, required=True,
                   help="Number of conformations; any extra weight column (junk) is excluded.")
    p.add_argument("--bin_width", type=float, required=True)
    p.add_argument("--xmin", type=float, default=None)
    p.add_argument("--xmax", type=float, default=None)
    p.add_argument("--out", required=True)
    p.add_argument("--save_table", default=None, help="Optional .dat with the binned numbers.")
    a = p.parse_args()

    cv = load_cv(a.cv)
    sets = [int(s) for s in a.sets.split(",")]
    lo = a.xmin if a.xmin is not None else np.floor(cv.min() / a.bin_width) * a.bin_width
    hi = a.xmax if a.xmax is not None else np.ceil(cv.max() / a.bin_width) * a.bin_width
    edges = np.arange(lo, hi + 1e-9, a.bin_width)
    ctr = 0.5 * (edges[1:] + edges[:-1])

    binned, junk = [], []
    for s in sets:
        w = torch.load(a.weights.format(set_id=s), weights_only=True).double().numpy()
        ci = np.load(a.centers.format(set_id=s))
        junk.append(w[a.n_clusters:].sum())
        wc = w[:a.n_clusters] / w[:a.n_clusters].sum()
        binned.append(np.histogram(cv[ci], bins=edges, weights=wc)[0])
        print(f"set {s}: junk weight {junk[-1]:.3f}")
    B = 100 * np.array(binned)
    mean, sd = B.mean(0), (B.std(0, ddof=1) if len(sets) > 1 else np.zeros(len(ctr)))
    prior = 100 * np.histogram(cv, bins=edges)[0] / len(cv)
    if a.save_table:
        np.savetxt(a.save_table, np.c_[ctr, mean, sd, prior, B.T], fmt="%.4f",
                   header="bin_center mean_% sd_% prior_% " + " ".join(f"set{s}_%" for s in sets))

    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=200)
    ax.bar(ctr, mean, width=a.bin_width * 0.94, color=BLUE,
           label=f"Reweighted, mean ± SD ({len(sets)} sets)", zorder=2)
    ax.stairs(prior, edges, color=ORANGE, lw=2, label="Prior (MD frames)", zorder=3)
    ax.errorbar(ctr, mean, yerr=sd, fmt="none", ecolor=INK, elinewidth=1.2, capsize=3, zorder=3)
    ax.set_xlabel(a.xlabel)
    ax.set_ylabel("Population %")
    ax.set_xlim(edges[0], edges[-1])
    ax.set_ylim(bottom=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(AXIS)
    ax.grid(axis="y", color="#ececec", lw=0.8, zorder=0)
    ax.tick_params(colors=MUTED)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    fig.tight_layout()
    fig.savefig(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
