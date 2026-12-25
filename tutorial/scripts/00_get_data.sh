#!/usr/bin/env bash
# Download and unpack the tutorial data (trajectory, CVs, closed reference, Control Closed particles).
# Optional: `00_get_data.sh --likelihoods` also fetches the Stage 2 likelihood matrices, so you
# can skip cryoSBI training (no GPU needed) and go straight to Stage 3.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
mkdir -p "$DATA_DIR" "$WORK_DIR"

fetch() {  # fetch <file> <dest_dir>
    local f=$1 dest=$2
    if command -v curl >/dev/null; then curl -fL -o "$dest/$f" "$DATA_URL/$f"
    else wget -O "$dest/$f" "$DATA_URL/$f"; fi
}

cd "$DATA_DIR"
fetch p4p6_tutorial_data.tar.gz . ; fetch SHA256SUMS .
grep p4p6_tutorial_data.tar.gz SHA256SUMS | sha256sum -c -
tar xzf p4p6_tutorial_data.tar.gz && rm p4p6_tutorial_data.tar.gz
echo "data in $DATA_DIR"

if [[ "${1:-}" == "--likelihoods" ]]; then
    fetch p4p6_tutorial_likelihoods.tar.gz .
    grep p4p6_tutorial_likelihoods.tar.gz SHA256SUMS | sha256sum -c -
    tar xzf p4p6_tutorial_likelihoods.tar.gz -C "$WORK_DIR" && rm p4p6_tutorial_likelihoods.tar.gz
    echo "likelihoods in $CRYOSBI/inference/"
fi
