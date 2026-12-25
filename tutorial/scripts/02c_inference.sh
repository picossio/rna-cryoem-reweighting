#!/usr/bin/env bash
# Stage 2c: likelihood matrix of the Control Closed particles for ONE set (seconds). Usage: 02c_inference.sh SET
set -euo pipefail
source "$(dirname "$0")/../config.sh"
S=${1:?usage: 02c_inference.sh SET}
classifier_inference --config-path "$CONF_CRYOSBI" --config-name inference.yaml \
    inference.folder_with_mrcs="$PARTICLES" \
    inference.estimator_weights="$CRYOSBI/outputs/set_$S/estimator.pt" \
    inference.output_dir="$CRYOSBI/inference/set_$S/$DATASET" \
    hydra.run.dir="$CRYOSBI/outputs/inference_set_${S}_$DATASET"
