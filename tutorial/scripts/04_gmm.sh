#!/usr/bin/env bash
# Stage 4: build the Gaussian mixture for every set and draw 200 samples each.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
TRAJ_PT="$WORK_DIR/traj_nm.pt"
# cryogmm-build-gmm reads a torch tensor (N_frames, N_atoms, 3) in nm; mdtraj gives nm.
if [[ ! -f "$TRAJ_PT" ]]; then
    python -c "import sys, mdtraj as md, torch; torch.save(torch.from_numpy(md.load(sys.argv[1], top=sys.argv[2]).xyz), sys.argv[3])" \
        "$TRAJ" "$TOP" "$TRAJ_PT"
fi
cryogmm-build-gmm \
    --traj_path             "$TRAJ_PT" \
    --traj_top              "$TOP" \
    --cluster_root          "$WORK_DIR/clusters/{n_clusters}_clusters" \
    --weights_path_template "$REWEIGHT/set_{set_id}/$DATASET/weights.pt" \
    --output_root           "$GMM" \
    --bb_selection          "name BB2" \
    --alignment_selection   "$ALIGN_SEL" \
    --job_ids               "$GMM_JOB_ID" \
    --set_ids               "${SETS// /,}" \
    --n_clusters            "$N_CLUSTERS" \
    --device                "$DEVICE"
