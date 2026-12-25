#!/usr/bin/env bash
# Stage 1: FPS in (RMSD to closed, MC distance) space -> N_CLUSTERS centers per seed, plus the figure.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
mkdir -p "$FIGURES"

cryogmm-fps \
    --traj_path           "$TRAJ" \
    --traj_top            "$TOP" \
    --output_root         "$WORK_DIR/clusters" \
    --alignment_selection "$ALIGN_SEL" \
    --cv                  "file:$CV_RMSD" \
    --cv                  "file:$CV_MC" \
    --cv_labels           "RMSD to closed (Å)" "MC/MCR distance G108-A183 (Å)" \
    --n_clusters          "$N_CLUSTERS" \
    --seeds               "$SEEDS" \
    --backend             numpy \
    --refine

python "$SCRIPTS/plot_fps_centers.py" \
    --cv_x "$CV_RMSD" --cv_y "$CV_MC" \
    --xlabel "RMSD to closed state, BB2 beads (Å)" --ylabel "MC/MCR distance G108–A183 (Å)" \
    --centers "$CLUSTERS/set_{set_id}/center_idx.npy" --sets "${SETS// /,}" --seeds "$SEEDS" \
    --ref_y 18.68 --ref_label "closed state" \
    --out "$FIGURES/fps_${N_CLUSTERS}clusters_rmsd_vs_mc.png"
