"""Stage 2 check, before training: do the simulated images look like the particles?

Writes a grid with 16 simulated training images (top) next to 16 experimental particles
(bottom), processed the way classifier_inference sees them (contrast inverted, whitened,
normalised). Also prints:
  - a contrast-polarity statistic (centre minus surround, after a 20 Å low-pass): simulated
    images and the particles as fed to the classifier should have the same sign;
  - the fraction of simulated images that are junk, which should be about 1/(n_models + 1).

Usage: python check_simulator.py --sim_conf conf/cryosbi/simulation.yaml --model_file models/set_0.pt \
           --particles data/particles/control_closed --out check_simulator.png
"""
import argparse
import glob
import os
import tempfile

import matplotlib
import mrcfile
import numpy as np
import torch
from omegaconf import OmegaConf
from cryo_sbi import CryoEmSimulator
from cryo_sbi.utils import image_utils as iu

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def polarity(imgs, pix):
    n = imgs.shape[-1]
    f = np.fft.fftfreq(n, d=pix)
    r2 = f[:, None] ** 2 + f[None, :] ** 2
    lp = np.real(np.fft.ifft2(np.fft.fft2(imgs) * (r2 < (1 / 20) ** 2)))
    y, x = np.indices((n, n)) - n / 2
    rr = np.hypot(x, y) * pix
    return (lp[:, rr < 40].mean(1) - lp[:, (rr > 60) & (rr < 100)].mean(1)) / lp.std(axis=(1, 2))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sim_conf", required=True)
    p.add_argument("--model_file", required=True)
    p.add_argument("--particles", required=True, help="Folder with the .mrc/.mrcs stacks.")
    p.add_argument("--n", type=int, default=1000, help="Images per side for the statistics.")
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--out", required=True)
    a = p.parse_args()

    cfg = OmegaConf.load(a.sim_conf)
    cfg.simulation.model_file = os.path.abspath(a.model_file)
    tmp = os.path.join(tempfile.mkdtemp(), "sim.yaml")
    OmegaConf.save(cfg, tmp)
    pix = float(cfg.simulation.pixel_size)
    torch.manual_seed(0)
    sim = CryoEmSimulator(tmp, device=a.device)
    n_models = torch.load(cfg.simulation.model_file, weights_only=True).shape[0]

    imgs, params = sim.sample_and_simulate(num_sim=a.n, return_parameters=True, batch_size=250)
    sim_np = imgs.cpu().numpy().astype(np.float64)
    if len(params) > 13 and params[13] is not None:
        junk = params[13].float().mean().item()
        print(f"junk fraction: {junk:.3f} (expected about 1/{n_models + 1} = {1 / (n_models + 1):.3f})")

    stacks = sorted(glob.glob(os.path.join(a.particles, "*.mrc*")))
    with mrcfile.mmap(stacks[0], permissive=True) as m:
        raw = np.array(m.data[: a.n], dtype=np.float64)
    s_sim, s_exp = polarity(sim_np, pix), -polarity(raw, pix)   # classifier_inference inverts contrast
    print(f"polarity, simulated       : median {np.median(s_sim):+.2f}")
    print(f"polarity, particles as fed: median {np.median(s_exp):+.2f}  (should have the same sign)")

    n_pix = raw.shape[-1]
    exp_w = iu.NormalizeIndividual()(iu.WhitenImage(n_pix)(-torch.tensor(raw[:16], dtype=torch.float32)))
    sim_n = iu.NormalizeIndividual()(torch.tensor(sim_np[:16], dtype=torch.float32))
    fig, ax = plt.subplots(4, 8, figsize=(12, 6.4), dpi=100)
    for i in range(16):
        ax[i // 8, i % 8].imshow(sim_n[i], cmap="gray")
        ax[2 + i // 8, i % 8].imshow(exp_w[i], cmap="gray")
    ax[0, 0].set_title("simulated", loc="left", fontsize=9)
    ax[2, 0].set_title("experimental", loc="left", fontsize=9)
    for a_ in ax.flat:
        a_.axis("off")
    fig.tight_layout()
    fig.savefig(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
