# P4-P6 tutorial settings. Every script sources this file; it is the only one you need to edit.
# Paths default to folders next to this file; override any of them in your shell before running.

TUTORIAL_DIR="${TUTORIAL_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
DATA_DIR="${DATA_DIR:-$TUTORIAL_DIR/data}"      # filled by 00_get_data.sh
WORK_DIR="${WORK_DIR:-$TUTORIAL_DIR/work}"      # everything the pipeline writes
SCRIPTS="$TUTORIAL_DIR/scripts"
CONF_CRYOSBI="$TUTORIAL_DIR/conf/cryosbi"

# Data release
DATA_URL="${DATA_URL:-https://github.com/picossio/rna-cryoem-reweighting/releases/download/tutorial-data-v1}"

# Inputs (inside DATA_DIR after download)
TRAJ="$DATA_DIR/traj/mart-mono_stride16.xtc"
TOP="$DATA_DIR/traj/top.pdb"
CLOSED_REF="$DATA_DIR/traj/closed_1GID_cg.pdb"
CV_RMSD="$DATA_DIR/traj/rmsd_to_closed_1GID_stride16.dat"
CV_MC="$DATA_DIR/traj/dist_MC_G108-A183_stride16.dat"
CV_TL="$DATA_DIR/traj/dist_TL_A153-C223_stride16.dat"
DATASET="control_closed"                        # the Control Closed particle set
PARTICLES="$DATA_DIR/particles/$DATASET"
GMM_JOB_ID=1                                    # cryoGMM labels each dataset with a number (output Job_1/)

# Run settings (the paper uses 40 clusters and 5 seeds: 42,12345,162,160,70)
N_CLUSTERS=20
SEEDS="42,12345,162"
SETS="0 1 2"                                    # one per seed
ALIGN_SEL="(resi > 108) and name BB2"

# Hardware
DEVICE="${DEVICE:-cuda:0}"                      # cpu also works for Stages 1, 3, 4 (slower)
N_WORKERS="${N_WORKERS:-16}"                    # CPU workers feeding the cryoSBI simulator

# Derived locations
CLUSTERS="$WORK_DIR/clusters/${N_CLUSTERS}_clusters"
CRYOSBI="$WORK_DIR/cryosbi"
REWEIGHT="$WORK_DIR/reweight"
GMM="$WORK_DIR/gmm"
FIGURES="$WORK_DIR/figures"
