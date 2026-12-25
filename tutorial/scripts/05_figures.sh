#!/usr/bin/env bash
# Figure for Step 4: tetraloop-receptor distance on the GMM samples vs the prior.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
mkdir -p "$FIGURES"
# The GMM samples hold BB2 beads only: A153/C223 are beads 50 and 120 there (332 and 791 in top.pdb).
python "$SCRIPTS/plot_samples_cv.py" \
    --samples "$GMM/${N_CLUSTERS}_centers/Job_$GMM_JOB_ID/Set_{set_id}/gmm_samples/gmm_sample_BB2_*.pdb" \
    --sample_beads 50,120 --prior_cv "$CV_TL" \
    --sets "${SETS// /,}" --bin_width 15 \
    --xlabel "Tetraloop–receptor distance A153–C223 (Å)" \
    --title "Distribution for control closed dataset" \
    --out "$FIGURES/gmm_samples_TL.png"
