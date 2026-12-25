# P4-P6 tutorial scripts

The walkthrough is on the website: https://picossio.github.io/rna-cryoem-reweighting/tutorial.html

Edit `config.sh` if needed, activate the matching environment, then run from this folder:

```bash
bash scripts/00_get_data.sh            # add --likelihoods to skip GPU training
bash scripts/01_subset.sh              # cryoGMM env
bash scripts/02a_build_models.sh       # cryoSBI env
for s in 0 1 2; do bash scripts/02b_train.sh $s; done        # GPU, ~3.5 h per set
for s in 0 1 2; do bash scripts/02c_inference.sh $s; done
bash scripts/03_reweight.sh            # cryoGMM env
bash scripts/04_gmm.sh
bash scripts/05_figures.sh
```

On a Slurm cluster, the per-set steps can run as an array job:
`sbatch --array=0-2 slurm/array.sbatch.example scripts/02b_train.sh` (edit the resources first).
