"""E0.3 setup: the soft multiplet as a real 9-dimensional subspace of the 117 sector-12 coordinates (round sphere), and
the exact quartic potential on the 18-dimensional slow space. Writes soft_basis.npy and poly_t1.npz.
The multiplet is the eigenspace of the exact quadrature Hessian at M = 0.3 * 1 with eigenvalue 144 - 44*0.3; it is the
same subspace at every lambda (checked at 1.7). Controls printed: homogeneous energy against the hash-checked builder,
sector-12 spectrum against stage1_ops, polynomial against direct quadrature, soft block = 144 - 44 lambda."""
import hashlib
import sys
from pathlib import Path

import numpy as np

import e03_poly as Q
import e03_potential as P
import stage1_ops as OPS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    S = P.Sector12(ROOT)
    print("orthonormality", S.check_orthonormal())
    for rel, want in {"scripts/ricci_su3_test2_family.py": "2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305",
                      "scripts/ricci_su2_spin_sector.py": "9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50"}.items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want, rel
    sys.path.insert(0, str(ROOT / "scripts"))
    import ricci_su3_test2_family as src
    SPIN, C, F = src.su2_data()
    for t, M in [(1.0, 0.5 * np.eye(3)), (2.5, np.diag([0.7, 0.3, 0.3]))]:
        print("homogeneous energy diff", P.energy(S, M, np.zeros((3, 3, 13)), t) - src.energy(C, [t, 1, 1], F, list(P.background(M, t))))
        A, _, G = OPS.operators_M(12, t, M, with_G=True)
        Hb = np.linalg.eigvalsh((A - G @ G.conj().T).toarray())
        print("sector-12 spectrum diff", np.abs(np.linalg.eigvalsh(P.hessian_sector12(S, M, t)) - Hb).max())

    def soft(lam):
        w, V = np.linalg.eigh(P.hessian_sector12(S, lam * np.eye(3), 1.0))
        sel = np.abs(w - (144 - 44 * lam)) < 1e-8
        return V[:, sel]
    V1, V2 = soft(0.3), soft(1.7)
    assert V1.shape[1] == 9 and np.linalg.norm(V1 @ V1.T - V2 @ V2.T) < 1e-10
    np.save(HERE / "soft_basis.npy", V1)
    T = Q.build(S, V1, 1.0)
    np.savez(HERE / "poly_t1.npz", G2=T["G2"], G3=T["G3"], G4=T["G4"])
    Vp = Q.Poly(T)
    z = np.random.default_rng(3).normal(size=18) * 0.8
    print("poly vs direct", Vp.value(z) - P.energy(S, z[:9].reshape(3, 3), (V1 @ z[9:]).reshape(3, 3, 13), 1.0))
    for lam in (0.5, 2.0, 36 / 11):
        zz = np.r_[lam * np.eye(3).ravel(), np.zeros(9)]
        print("soft block", lam, np.linalg.eigvalsh(Vp.hess(zz)[9:, 9:])[[0, -1]], "expected", 144 - 44 * lam)


if __name__ == "__main__":
    main()
