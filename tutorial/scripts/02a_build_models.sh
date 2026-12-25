#!/usr/bin/env bash
# Stage 2a: one cryoSBI model file per set; column k of the likelihood matrix = center_k.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
mkdir -p "$CRYOSBI/models"
for s in $SETS; do
    pdbs=$(for k in $(seq 0 $((N_CLUSTERS - 1))); do printf '%s,' "$CLUSTERS/set_$s/center_$k.pdb"; done)
    python "$SCRIPTS/build_models_cryosbi.py" \
        --pdb_files "${pdbs%,}" --output_file "$CRYOSBI/models/set_$s.pt" --atom_selection all
done
