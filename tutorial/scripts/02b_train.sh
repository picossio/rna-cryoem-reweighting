#!/usr/bin/env bash
# Stage 2b: train the cryoSBI classifier for ONE set (GPU, a few hours). Usage: 02b_train.sh SET
set -euo pipefail
source "$(dirname "$0")/../config.sh"
S=${1:?usage: 02b_train.sh SET}
train_classifier --config-path "$CONF_CRYOSBI" --config-name config.yaml \
    simulation.model_file="$CRYOSBI/models/set_$S.pt" \
    train.n_workers="$N_WORKERS" \
    hydra.run.dir="$CRYOSBI/outputs/set_$S" \
    "${@:2}"
