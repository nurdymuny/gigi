"""Checks behind the weight-vector reduction proposed for level 2 (levels 0 and 1 only; no level-2 computation).

For the 3x3 block, one weight vector per copy suffices: the Hessian restricted to the isotypic component acts as the
identity on the 9-dimensional irrep times an m x m matrix on the copies (Schur), so the problem restricted to the
vectors that transform like the weight e0 x e0 has the same lines, each once. Checked here:
  (1) the code's irrep "3" of 2I is the adjoint representation (characters and the homomorphism property);
  (2) the weight projector P_w = (3/120)^2 sum_{a,b} Ad(a)_00 Ad(b)_00 rho(a, b), applied to random fields, has rank
      equal to the number of 3x3 copies (4 on level 0, 48 on level 1) and lies inside the 3x3 block;
  (3) the mirror commutes with P_w (e0 x e0 is symmetric under the swap, so the mirror acts on each line's weight
      vector as the line's parity).
usage: python3 research/lattice-bridge-20261214/level2_weight_reduction_check.py
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageB_measure as SB      # noqa: E402
import stageD_square1 as D       # noqa: E402

for level in (0, 1):
    C = SB.Complex(level); bg = C.background(0.5)
    tr = np.array([np.trace(C.adA[k]) for k in range(120)]); chi = np.array([C.irr["3"][C.cls[k]] for k in range(120)])
    idx = {SB.key(M): i for i, M in enumerate(C.A)}
    hom = max(np.abs(C.adA[i] @ C.adA[j] - C.adA[idx[SB.key(C.A[i] @ C.A[j])]]).max() for i in range(120) for j in range(120))

    def Pw(side, X, w=0):
        X3 = X.reshape(C.nE, 3, -1); Y = np.zeros_like(X3)
        for k in range(120):
            Y += C.adA[k][w, w] * C.apply_rep(k, side, X3, bg["adU"])
        return (3 / 120.0) * Y.reshape(X.shape)
    rng = np.random.default_rng(3); X = rng.standard_normal((3 * C.nE, 60))
    Y = Pw("L", Pw("R", X))
    sv = np.linalg.svd(Y, compute_uv=False); r = int((sv > 1e-8 * sv[0]).sum())
    Mir = D.mirror_matrix(C, bg)
    comm = np.abs(Mir @ Pw("L", Pw("R", X[:, :4])) - Pw("L", Pw("R", Mir @ X[:, :4]))).max()
    inblock = np.abs(C.apply_proj("L", "3", C.apply_proj("R", "3", Y, bg["adU"]), bg["adU"]) - Y).max()
    idem = np.abs(Pw("L", Pw("R", Y[:, :4])) - Y[:, :4]).max()
    print(f"level {level}: |tr Ad - chi_3| {np.abs(tr - chi).max():.1e}; |Ad(a)Ad(b) - Ad(ab)| {hom:.1e}; weight projector rank {r} "
          f"(sigma_r {sv[r - 1]:.2e}, sigma_r+1 {sv[r]:.1e}); |P_w^2 - P_w| {idem:.1e}; inside 3x3 block {inblock:.1e}; "
          f"|M P_w - P_w M| {comm:.1e}")
