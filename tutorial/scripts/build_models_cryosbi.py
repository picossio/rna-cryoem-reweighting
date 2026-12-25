"""Drop-in replacement for cryoSBI's `make_torch_models` that centers on geometry.

cryoSBI's `make_torch_models` centers each model on its center of mass. The
2-bead CG PDBs (BB/BS beads, element "VS") get mass 0 in MDAnalysis, so the
center of mass is NaN. Every CG bead is rendered as an identical Gaussian in the
simulator, so centering on geometry is the right choice anyway.

Output: (n_models, 3, max_atoms) float32 tensor in Angstrom, padded with +inf,
the same format `make_torch_models` writes.

Usage:
    python build_models_cryosbi.py --pdb_files a.pdb,b.pdb --output_file models.pt [--atom_selection all]
"""
import argparse
import warnings

import MDAnalysis as mda
import torch

warnings.filterwarnings("ignore", module="MDAnalysis")


def parse(fname, sel):
    u = mda.Universe(fname)
    ag = u.select_atoms(sel)
    if len(ag) == 0:
        raise ValueError(f"selection '{sel}' matched no atoms in {fname}")
    pos = ag.positions - ag.center_of_geometry()
    return torch.from_numpy(pos.T.copy()).float()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pdb_files", required=True, help="comma-separated, order = class order")
    p.add_argument("--output_file", required=True)
    p.add_argument("--atom_selection", default="all")
    a = p.parse_args()

    files = [f for f in a.pdb_files.split(",") if f]
    models = [parse(f, a.atom_selection) for f in files]
    n_max = max(m.shape[1] for m in models)
    out = torch.full((len(models), 3, n_max), torch.inf)
    for i, m in enumerate(models):
        out[i, :, : m.shape[1]] = m
    torch.save(out, a.output_file)
    n_atoms = sorted({m.shape[1] for m in models})
    print(f"wrote {a.output_file}: {tuple(out.shape)}; atoms per model: {n_atoms}")


if __name__ == "__main__":
    main()
