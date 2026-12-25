#!/usr/bin/env bash
# Stage 3: reweight every set (seconds, CPU). The junk column is reweighted with the rest.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
for s in $SETS; do
    mkdir -p "$REWEIGHT/set_$s/$DATASET"
    cryogmm-reweight --double \
        --log_likelihood "$CRYOSBI/inference/set_$s/$DATASET/likelihoods.pt" \
        --output         "$REWEIGHT/set_$s/$DATASET/weights.pt"
done
