"""Stage 4 figure: a bead-bead distance on the GMM samples vs the prior.

Computes the distance between two beads of the sampled PDBs (one file per sample) for
each set, histograms it as Population % (bars = mean ± SD over sets), and draws the
same distance over the prior trajectory frames as an outline. Optionally marks a
reference structure value. Writes the per-sample distances to --save_table.

Example (tetraloop/receptor, A153-C223 in 1GID = BB2 beads 50,120 of the BB2-only samples):
  python plot_samples_cv.py \
      --samples "gmm/20_centers/Job_1/Set_{set_id}/gmm_samples/gmm_sample_BB2_*.pdb" \
      --sample_beads 50,120 --prior_cv traj/dist_TL_A153-C223_stride16.dat \
      --sets 0,1,2 --bin_width 15 --title "Distribution for control closed dataset" \
      --xlabel "Tetraloop–receptor distance A153–C223 (Å)" --out figures/samples_TL.png
"""
import argparse
import glob
import numpy as np
import mdtraj as md
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, INK, MUTED, AXIS = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b", "#c2c2c2"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--samples", required=True, help="Glob of sample PDBs with {set_id}.")
    p.add_argument("--sample_beads", required=True, help="Two 0-based atom indices in the sample PDBs.")
    p.add_argument("--prior_cv", required=True, help="Per-frame prior CV file in Å (last column used).")
    p.add_argument("--sets", default="0,1,2")
    p.add_argument("--bin_width", type=float, required=True)
    p.add_argument("--xmin", type=float, default=0.0)
    p.add_argument("--xmax", type=float, default=None)
    p.add_argument("--ref_value", type=float, default=None)
    p.add_argument("--ref_label", default="reference")
    p.add_argument("--xlabel", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--out", required=True)
    p.add_argument("--save_table", default=None)
    a = p.parse_args()

    i, j = (int(x) for x in a.sample_beads.split(","))
    sets = [int(s) for s in a.sets.split(",")]
    prior = np.loadtxt(a.prior_cv)
    prior = prior[:, -1] if prior.ndim > 1 else prior

    per_set = {}
    for s in sets:
        files = sorted(glob.glob(a.samples.format(set_id=s)))
        t = md.load(files)
        per_set[s] = 10 * md.compute_distances(t, [[i, j]])[:, 0]   # nm -> Å
        d = per_set[s]
        print(f"set {s}: {len(d)} samples, median {np.median(d):.1f} Å, "
              f"IQR {np.percentile(d, 25):.1f}-{np.percentile(d, 75):.1f} Å")
    print(f"prior : {len(prior)} frames, median {np.median(prior):.1f} Å, "
          f"IQR {np.percentile(prior, 25):.1f}-{np.percentile(prior, 75):.1f} Å")

    hi = a.xmax if a.xmax is not None else np.ceil(max(prior.max(), max(d.max() for d in per_set.values()))
                                                   / a.bin_width) * a.bin_width
    edges = np.arange(a.xmin, hi + 1e-9, a.bin_width)
    ctr = 0.5 * (edges[1:] + edges[:-1])
    H = np.array([100 * np.histogram(per_set[s], bins=edges)[0] / len(per_set[s]) for s in sets])
    mean, sd = H.mean(0), (H.std(0, ddof=1) if len(sets) > 1 else np.zeros(len(ctr)))
    ph = 100 * np.histogram(prior, bins=edges)[0] / len(prior)

    if a.save_table:
        n = max(len(v) for v in per_set.values())
        cols = np.full((n, len(sets)), np.nan)
        for c, s in enumerate(sets):
            cols[:len(per_set[s]), c] = per_set[s]
        np.savetxt(a.save_table, cols, fmt="%.3f", header=" ".join(f"set{s}_A" for s in sets))

    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=200)
    ax.bar(ctr, mean, width=a.bin_width * 0.94, color=BLUE,
           label=f"GMM samples, mean ± SD ({len(sets)} sets)", zorder=2)
    ax.stairs(ph, edges, color=ORANGE, lw=2, label="Prior (MD frames)", zorder=3)
    ax.errorbar(ctr, mean, yerr=sd, fmt="none", ecolor=INK, elinewidth=1.2, capsize=3, zorder=3)
    if a.ref_value is not None:
        ax.plot([a.ref_value], [1.0], marker="v", ms=9, color=INK, clip_on=False, ls="none",
                transform=ax.get_xaxis_transform(), zorder=5, label=f"{a.ref_label}: {a.ref_value:.1f} Å")
    if a.title:
        ax.set_title(a.title, loc="left", fontsize=11, color=INK)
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
