"""Equal-moduli symmetry check (SYMMETRY-SPEC.md, registered before this code). Writes symmetry-receipt.json."""
import json
import time
from pathlib import Path

import sympy as sp

import model
from model import X, E

HERE = Path(__file__).resolve().parent


def main():
    t0 = time.time()
    b, g0, charges = model.assemble()
    d = 5
    weights = list(range(2, -3, -1))
    jp = sp.zeros(d)
    for j, m in enumerate(weights):
        if j:
            jp[j-1, j] = sp.sqrt((2-m)*(3+m))
    rho1 = -sp.I*(jp+jp.T)
    R = sp.diag(-1, 1, -1)
    u3 = sp.Matrix([[0, 1, 0], [1/sp.sqrt(2), 0, 1/sp.sqrt(2)], [-sp.I/sp.sqrt(2), 0, sp.I/sp.sqrt(2)]])
    u = sp.kronecker_product(u3, u3, sp.eye(d))
    v = -sp.I*sp.kronecker_product(u3, sp.eye(d))
    out = dict(registered=True, conventions={})
    found = None
    for name, sgn in (("exp(+pi rho1/2)", 1), ("exp(-pi rho1/2)", -1)):
        D = sp.simplify((sgn*sp.pi*rho1/2).exp())
        Sf = sp.simplify(u.H*sp.kronecker_product(R, R, D)*u)
        Sg = sp.simplify(v.H*sp.kronecker_product(R, D)*v)
        S = sp.diag(Sf, Sg)
        unitary = sp.simplify(S*S.H - sp.eye(S.rows)).is_zero_matrix
        comm = [sp.simplify((S*bk*S.H - bk).applyfunc(sp.expand)).is_zero_matrix for bk in b]
        rev = all(S[i, j] == 0 for i, qi in enumerate(charges) for j, qj in enumerate(charges) if qi != -qj)
        out["conventions"][name] = dict(unitary=bool(unitary), commutes=[bool(c) for c in comm],
                                        charge_reversing=bool(rev))
        print(name, out["conventions"][name], f"{time.time()-t0:.0f}s", flush=True)
        if unitary and all(comm) and rev and found is None:
            found = (name, S)
    if found:
        name, S = found
        im4 = charges.index(-4); ip4 = charges.index(4)
        phase = sp.simplify(S[ip4, im4])
        out["used_convention"] = name
        out["S3_twist_map_entry_(+4,-4)"] = str(phase)
        out["S3_twist_unimodular"] = bool(sp.simplify(sp.Abs(phase) - 1) == 0)
        # the rival lives in the charge-0 block; S restricted there commutes with B0 and preserves its 1-d kernel
        z = [i for i, q in enumerate(charges) if q == 0]
        Sz = S.extract(z, z)
        out["S3_charge0_block_closed"] = bool(all(S[i, j] == 0 for i in z for j in range(S.cols) if j not in z))
        out["S3_charge0_block_unitary"] = bool(sp.simplify(Sz*Sz.H - sp.eye(len(z))).is_zero_matrix)
    ok = bool(found) and out.get("S3_twist_unimodular") and out.get("S3_charge0_block_closed") \
        and out.get("S3_charge0_block_unitary")
    out.update(verdict="pass" if ok else "fail", seconds=time.time()-t0)
    (HERE / "symmetry-receipt.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
