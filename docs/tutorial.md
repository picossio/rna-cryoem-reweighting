# Tutorial: the P4-P6 closed control

This page runs the whole pipeline end to end on a small example, from a
coarse-grained trajectory and a stack of particle images to a reweighted
ensemble. The commands are the same ones described in the
[Pipeline](stage1-conformational-subset.md) pages. Here they are wrapped in
short scripts, one per step, so you can run them in order and compare what you
get with the figures below. For the reasoning behind each stage, follow the
links back to its Pipeline page.

## The example

The system is the **P4-P6 domain** of the *Tetrahymena* group I intron, the RNA
studied in the paper. In its closed, crystallographic state (PDB 1GID) the
molecule folds back on itself: the GAAA **tetraloop** (TL) docks into its
receptor (TLR), and the **metal core** (MC) packs against the metal-core
receptor (MCR). Opening either contact lets the two arms of the domain swing
apart. The distance across each contact, together with the RMSD to the closed
state, tracks how folded a conformation is.

The **prior ensemble** is a set of Martini simulations of the monomer. It
explores the open and intermediate states widely, but rarely comes close to the
closed fold: only 0.3% of its frames lie within 6 Å RMSD of the crystal
structure, and none closer than 4.5 Å.

The **particles** are a small *closed control*: 1,346 particle images
(dataset J1840) that were selected to be in the closed conformation. Because
we know what these particles look like, we also know the answer the pipeline
should give. Starting from a prior that sits mostly on open structures, the
reweighting should move the population onto the few representatives closest to
the closed state, and the final ensemble should have the tetraloop docked. This
makes it a good way to check that every stage is set up correctly before
pointing it at data where the answer is unknown.

!!! warning "A control, not a template for particle selection"
    J1840 has been selected on conformation, so it is not an unbiased sample
    of the particles in solution. That is what makes it useful as a control,
    and also why it should not be copied for a real analysis: there, the
    particles must be an unclassified, i.i.d. sample, as described in
    [CryoEM particles](inputs-cryoem.md).

### Tutorial vs paper

To keep the run to an afternoon, the example is smaller than the analysis in the
paper. Only the size changes; the settings of every stage are the same.

| | Tutorial | Paper |
|---|---|---|
| Prior ensemble | Martini monomer, every 16th frame (11,114 frames) | all 177,819 frames, monomer and dimers |
| Representatives *K* | 20 | 40 |
| Sets (FPS seeds) | 3 (42, 12345, 162) | 5 (42, 12345, 162, 160, 70) |
| Particles | J1840, 1,346 closed-control particles | the full datasets |
| Likelihood columns | 20 conformations + junk | 40 conformations + 2 dimers + junk |

### What you need

| Step | Hardware | Time |
|---|---|---|
| 1. Conformational subset | CPU | under a minute |
| 2. Likelihood (cryoSBI) | one GPU per set | ~3.5 h training per set on an H100; inference in seconds |
| 3. Ensemble reweighting | CPU | seconds |
| 4. Gaussian mixture model | CPU or GPU | under a minute |

Step 2 is the only expensive one. If you don't have a GPU, you can download the
likelihood matrices from our run and continue from Step 3 (see
[Getting the data](#getting-the-data)).

## Setup

### Getting the code

All scripts live in the `tutorial/` folder of this site's repository:

```bash
git clone https://github.com/picossio/rna-cryoem-reweighting.git
cd rna-cryoem-reweighting/tutorial
```

```
tutorial/
  config.sh              # paths and run settings — the only file to edit
  conf/cryosbi/          # cryoSBI configuration (simulation, training, inference)
  scripts/
    00_get_data.sh       # download the data
    01_subset.sh         # Step 1
    02a_build_models.sh  # Step 2
    02b_train.sh
    02c_inference.sh
    03_reweight.sh       # Step 3
    04_gmm.sh            # Step 4
    05_figures.sh        # the figures on this page
    *.py                 # helpers called by the scripts
  slurm/
    array.sbatch.example # template for running the per-set steps on a cluster
```

Every script reads `config.sh`. By default it puts the downloaded data in
`tutorial/data/` and everything the pipeline writes in `tutorial/work/`; set
`DATA_DIR` or `WORK_DIR` in your shell to put them elsewhere, and `DEVICE=cpu`
to run Steps 1, 3 and 4 without a GPU. The scripts contain no paths or settings
specific to any machine, so the same commands run on a laptop, a workstation or
a cluster.

### Installing the software

The tutorial uses two Python environments, one for cryoGMM (Steps 1, 3 and 4)
and one for cryoSBI (Step 2). Install the versions below so that your results
match ours.

```bash
# cryoGMM
python -m venv cryogmm-env && source cryogmm-env/bin/activate
pip install git+https://github.com/minhuanli/cryoGMM.git@TODO_PIN

# cryoSBI
python -m venv cryosbi-env && source cryosbi-env/bin/activate
pip install git+https://github.com/flatironinstitute/cryoSBI_classifier.git@TODO_PIN
pip install MDAnalysis
```

Activate the matching environment before each step; the scripts do not
activate anything themselves.

### Getting the data

```bash
bash scripts/00_get_data.sh
```

This downloads about 130 MB from the
[tutorial data release](https://github.com/picossio/rna-cryoem-reweighting/releases/tag/tutorial-data-v1)
and unpacks it into `data/`:

```
data/
  traj/
    mart-mono_stride16.xtc               # prior ensemble, 11,114 frames (Martini, 1,036 beads)
    top.pdb                              # matching topology
    closed_1GID_cg.pdb                   # Martini model of the closed crystal structure
    rmsd_to_closed_1GID_stride16.dat     # RMSD to closed, per frame (Å)
    dist_MC_G108-A183_stride16.dat       # MC/MCR distance, per frame (Å)
    dist_TL_A153-C223_stride16.dat       # TL/TLR distance, per frame (Å)
  particles/J1840/
    batch_0_downsample.mrc/.star         # 1,000 particles, 128 px, 2.007 Å/px
    batch_1_downsample.mrc/.star         # 346 particles
```

The three collective variables are measured on BB2 beads, one per nucleotide.
The RMSD is computed after superposing every frame onto the closed structure
using all BB2 beads. The two distances are between residues G108–A183 (MC/MCR)
and A153–C223 (TL/TLR), numbered as in 1GID. `scripts/compute_cvs.py`
recomputes all three from the trajectory, should you want to check them or
adapt them.

To skip the GPU training in Step 2, add `--likelihoods`. This also fetches the
three likelihood matrices from our run (0.3 MB) into `work/cryosbi/inference/`:

```bash
bash scripts/00_get_data.sh --likelihoods
```

## Step 1: Conformational subset

*Pipeline page: [1. Conformational subset construction](stage1-conformational-subset.md)*

The first step picks 20 representative structures out of the 11,114 frames by
farthest-point sampling in a two-dimensional CV space: the RMSD to the closed
state and the MC/MCR distance. It does this three times, with three seeds,
giving three independent sets. Each frame is then assigned to its nearest
representative.

```bash
bash scripts/01_subset.sh        # cryoGMM environment
```

The script runs `cryogmm-fps` with the same options as the paper, apart from
`--n_clusters 20` and three seeds, and then draws the representatives on top
of the prior:

```bash
cryogmm-fps \
    --traj_path           data/traj/mart-mono_stride16.xtc \
    --traj_top            data/traj/top.pdb \
    --output_root         work/clusters \
    --alignment_selection "(resi > 108) and name BB2" \
    --cv                  file:data/traj/rmsd_to_closed_1GID_stride16.dat \
    --cv                  file:data/traj/dist_MC_G108-A183_stride16.dat \
    --n_clusters          20 \
    --seeds               42,12345,162 \
    --backend             numpy \
    --refine
```

### Checking the result

The occupancy of each set is printed as it runs:

```
Set 0 (seed 42)
Cluster occupancy: min 16, median 383, max 1928
Set 1 (seed 12345)
Cluster occupancy: min 30, median 337, max 2850
Set 2 (seed 162)
Cluster occupancy: min 38, median 345, max 2441
```

Even the smallest cluster holds enough frames to estimate its width in Step 4.
In the figure, the representatives spread over the whole populated region
rather than following its density, as FPS intends:

![FPS representatives on the prior, one panel per set](assets/images/tutorial/fps_centers.png)

Notice where the closed state (star) sits: outside the prior. The closest
representative is 4.5 Å away in sets 0 and 2, and 5.5 Å in set 1. These are the
structures we expect the reweighting to pick out.

!!! success "Outputs"
    `work/clusters/20_clusters/set_{0,1,2}/` — `center_*.pdb`,
    `center_idx.npy`, `cluster_labels.npy`, and
    `work/figures/fps_20clusters_rmsd_vs_mc.png`

## Step 2: Likelihood with cryoSBI

*Pipeline page: [2. Likelihood](stage2-likelihood.md)*

Next, each particle image is scored against the 20 representatives of each set.
cryoSBI does this by training a classifier on simulated images of the
representatives, then applying it to the particles. The configuration in
`conf/cryosbi/` matches the J1840 images (128 px, 2.007 Å/px) and uses the
simulation settings of the paper, including the junk class, which adds one
column to the likelihood matrix.

### Building the models

```bash
bash scripts/02a_build_models.sh   # cryoSBI environment
```

This writes `work/cryosbi/models/set_N.pt`, one per set, with the
representatives in order: column *k* of the likelihood matrix is `center_k`,
and column 20 is junk.

Before spending GPU hours on training, it is worth comparing simulated images
with real ones:

```bash
python scripts/check_simulator.py \
    --sim_conf   conf/cryosbi/simulation.yaml \
    --model_file work/cryosbi/models/set_0.pt \
    --particles  data/particles/J1840 \
    --out        work/figures/check_simulator.png
```

![Simulated training images (top) and J1840 particles (bottom)](assets/images/tutorial/check_simulator.jpg)

The simulated images (top two rows) span a wide range of noise levels, defocus
values and neighbouring particles. The experimental particles (bottom) should
look like the noisier end of that range, with the same contrast. The script
also prints a polarity check and the fraction of junk images, which should be
close to 1/21:

```
junk fraction: 0.044 (expected about 1/21 = 0.048)
polarity, simulated       : median -0.27
polarity, particles as fed: median -0.22  (should have the same sign)
```

### Training

One classifier per set; each run takes about 3.5 hours on a single H100.

```bash
for s in 0 1 2; do bash scripts/02b_train.sh $s; done
```

The three runs are independent, so on a cluster they can go in parallel. The
template in `slurm/` runs any per-set script as an array job; edit its resource
lines for your cluster, then:

```bash
sbatch --array=0-2 slurm/array.sbatch.example scripts/02b_train.sh
```

Training accuracy should level off, not reach 1. With 21 classes (chance level
0.05), our runs finished at 0.58–0.59. Before committing to the full run,
`bash scripts/02b_train.sh 0 train.epochs=1 train.batches_per_epoch=3` takes a
few seconds and checks that everything is in place.

### Inference

```bash
for s in 0 1 2; do bash scripts/02c_inference.sh $s; done
```

This takes a few seconds per set, and writes the likelihood matrix
`work/cryosbi/inference/set_N/J1840/likelihoods.pt`: 1,346 rows (particles) by
21 columns (20 representatives and junk).

!!! success "Outputs"
    `work/cryosbi/inference/set_{0,1,2}/J1840/likelihoods.pt`

## Step 3: Ensemble reweighting

*Pipeline page: [3. Ensemble reweighting](stage3-reweighting.md)*

```bash
bash scripts/03_reweight.sh      # cryoGMM environment
```

For each set, `cryogmm-reweight` finds the weights of the 21 columns that best
explain the particles; each run converges in under 100 iterations. The
script `05_figures.sh` then sums the weights of each set by the RMSD of its
representatives, and plots the mean and spread over the three sets against the
prior:

```bash
bash scripts/05_figures.sh
```

![Reweighted population vs RMSD to the closed state](assets/images/tutorial/weights_vs_rmsd.png)

This is the result the control is designed for. The prior puts about 3% of its
frames within 9 Å of the closed state; after reweighting, nearly all of the
population is there. The tetraloop distance tells the same story: most of the
weight moves to representatives with the tetraloop docked, while the open
structures near 100 Å, a large part of the prior, are left with almost none.

![Reweighted population vs tetraloop–receptor distance](assets/images/tutorial/weights_vs_TL.png)

The junk column takes about 7% of the weight. It is left out of these figures,
and the 20 conformational weights are renormalised to 100%.

### Checking the result

The error bars are large, and it is worth seeing why. In sets 0 and 2, the
closest representative (4.5 Å) takes 72% and 64% of the weight. Set 1 has no
representative that close: its closest is at 5.5 Å, and the reweighting splits
the population between it and a 7.9 Å structure whose tetraloop is not docked
(24.6 Å across the contact, against 7.8 Å in the closed state). Each set describes the closed state with whatever representatives FPS
happened to choose, and the spread between sets is the uncertainty this
introduces. That is why the pipeline is run on several sets, and why the paper
uses five.

!!! success "Outputs"
    `work/reweight/set_{0,1,2}/J1840/weights.pt`

## Step 4: Gaussian mixture model

*Pipeline page: [4. Gaussian mixture model](stage4-gmm.md)*

```bash
bash scripts/04_gmm.sh           # cryoGMM environment
```

`cryogmm-build-gmm` reads the trajectory as a tensor in nm, so the script first
converts the XTC (once). It then fits a Gaussian to each cluster, combines them
with the weights from Step 3, and draws 200 structures per set. The whole step
takes under a minute.

### Checking the result

As the clusters are fitted, the log reports how many frames and dimensions each
one has:

```
  Cluster 0: N=739, keepdims=7
  Cluster 1: N=72, keepdims=12
  ...
```

A cluster needs at least twice as many frames as dimensions; otherwise it falls
back to a narrow Gaussian at its representative. None of the 60 clusters here
needs the fallback. The closest call is a cluster of 38 frames that needed 20.

The figures script also measures the tetraloop distance on the samples:

![Tetraloop–receptor distance on the GMM samples vs the prior](assets/images/tutorial/gmm_samples_TL.png)

About half of the samples have the tetraloop within 15 Å of its receptor,
against 7% of the prior, and the open population is gone. The samples are
somewhat broader than the weights in Step 3. Each Gaussian is centred on the
mean of its cluster rather than on its representative, and FPS places
representatives at the edges of their clusters. The 4.5 Å representative, for
example, stands for frames between 4.5 and 12.6 Å from the closed state.

The sampler is not seeded, so your samples will differ from ours structure by
structure. Their distribution should be the same.

!!! success "Outputs"
    `work/gmm/20_centers/Job_1840/Set_{0,1,2}/gmm_samples/` — 200 PDBs per set,
    BB2 beads only; see [Outputs](outputs.md)

## Going further

- **The paper's settings.** Set `N_CLUSTERS=40`, `SEEDS="42,12345,162,160,70"`
  and `SETS="0 1 2 3 4"` in `config.sh` and run the same scripts. With twice the
  representatives each cluster holds fewer frames, so keep an eye on the
  occupancy in Step 1 and on the fallback count in Step 4.
- **Your own system.** The steps carry over unchanged. What needs thought is
  in Step 1: the alignment selection, the CVs that separate your states, and
  the number of representatives (see
  [Choosing the parameters](stage1-conformational-subset.md#choosing-the-parameters)).
  In Step 2, set the box size and pixel size of your particles in
  `conf/cryosbi/`.
