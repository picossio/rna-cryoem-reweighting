#!/usr/bin/env bash
# Figures for Stages 3 and 4: reweighted populations vs RMSD and TL distance, and TL on the GMM samples.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
mkdir -p "$FIGURES"
C="$CLUSTERS/set_{set_id}/center_idx.npy"
W="$REWEIGHT/set_{set_id}/J$JOB_ID/weights.pt"
TL_LABEL="Tetraloop–receptor distance A153–C223 (Å)"

python "$SCRIPTS/plot_weights_vs_cv.py" --cv "$CV_RMSD" --xlabel "RMSD to closed state, BB2 beads (Å)" \
    --centers "$C" --weights "$W" --sets "${SETS// /,}" --n_clusters "$N_CLUSTERS" \
    --bin_width 2.5 --xmin 4 --xmax 32.5 --out "$FIGURES/weights_vs_rmsd.png"
python "$SCRIPTS/plot_weights_vs_cv.py" --cv "$CV_TL" --xlabel "$TL_LABEL" \
    --centers "$C" --weights "$W" --sets "${SETS// /,}" --n_clusters "$N_CLUSTERS" \
    --bin_width 15 --xmin 0 --out "$FIGURES/weights_vs_TL.png"
# The GMM samples hold BB2 beads only: A153/C223 are beads 50 and 120 there (332 and 791 in top.pdb).
python "$SCRIPTS/plot_samples_cv.py" \
    --samples "$GMM/${N_CLUSTERS}_centers/Job_$JOB_ID/Set_{set_id}/gmm_samples/gmm_sample_BB2_*.pdb" \
    --sample_beads 50,120 --prior_cv "$CV_TL" --ref_value 7.75 --ref_label "closed" \
    --sets "${SETS// /,}" --bin_width 15 --xlabel "$TL_LABEL" --out "$FIGURES/gmm_samples_TL.png"
