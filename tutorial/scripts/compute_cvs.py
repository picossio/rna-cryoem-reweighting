"""Recompute the tutorial's collective variables from the trajectory (the .dat files ship with the data).

  RMSD to closed : superpose on all BB2 beads and compute the RMSD over all BB2 beads, against the
                   Martini model of the closed crystal structure (1GID).
  MC/MCR distance: G108-A183 (1GID numbering) = BB2 beads 33 and 529 of top.pdb.
  TL/TLR distance: A153-C223 (1GID numbering) = BB2 beads 332 and 791 of top.pdb.
All in Å, one row per frame. Trajectory residue = 1GID residue - 102.

Usage: python compute_cvs.py --traj traj.xtc --top top.pdb --closed closed_1GID_cg.pdb --out_dir cvs/
"""
import argparse
import os
import mdtraj as md
import numpy as np


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--traj", required=True)
    p.add_argument("--top", required=True)
    p.add_argument("--closed", required=True)
    p.add_argument("--out_dir", required=True)
    a = p.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)

    t = md.load(a.traj, top=a.top)
    ref = md.load(a.closed)
    bb2_t, bb2_r = t.top.select("name BB2"), ref.top.select("name BB2")
    assert len(bb2_t) == len(bb2_r), "trajectory and reference have different BB2 bead counts"
    rmsd = 10 * md.rmsd(t.atom_slice(bb2_t), ref.atom_slice(bb2_r))
    mc = 10 * md.compute_distances(t, [[33, 529]])[:, 0]
    tl = 10 * md.compute_distances(t, [[332, 791]])[:, 0]

    for name, v, hdr in [
        ("rmsd_to_closed_1GID.dat", rmsd, "RMSD (Å) to the closed state, superposed and computed on all BB2 beads"),
        ("dist_MC_G108-A183.dat", mc, "MC/MCR distance (Å), G108-A183 = BB2 beads 33,529"),
        ("dist_TL_A153-C223.dat", tl, "TL/TLR distance (Å), A153-C223 = BB2 beads 332,791"),
    ]:
        np.savetxt(os.path.join(a.out_dir, name), v, fmt="%.4f", header=hdr + "; row i = frame i")
        print(f"{name}: {len(v)} frames, min {v.min():.2f}, median {np.median(v):.2f}, max {v.max():.2f} Å")


if __name__ == "__main__":
    main()
