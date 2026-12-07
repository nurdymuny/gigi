"""E0.2 certificate: a ball around each well that contains no point of the sector-12 instability locus.

For base B in {theta = 0, alpha = 1} and every M with |M - B|_F <= R (all nine directions; colour images follow by
symmetry), certify lambda_min(H + GG^*) > 0 in sector 12. On ker G^* the slice Hessian equals H + GG^*, so this also
certifies the slice Hessian positive: no point of Sigma_t lies in the ball.

A(B + sum_k d_k E_k) = A0 + sum_k d_k C_k + sum_{k<=l} d_k d_l C_kl exactly (quadratic). With |d| = |D|_F <= R,
  lambda_min >= lambda_min(A0) - R sqrt(sum_k ||C_k||^2) - R^2 lambda_max(N),  N_kk = ||C_kk||, N_kl = ||C_kl||/2,
using ball-arithmetic assembly (p05_tube_cert.assemble_M), Ostrowski enclosure of lambda_min(A0) and padded norm
bounds (p05_cert). The largest certified R solves the quadratic. Writes e02_certify.json."""
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p05_cert as P5  # noqa: E402
import p05_tube_cert as PT  # noqa: E402

TS = ["0.40", "0.4822", "0.60", "1.0", "1.5", "2.0", "2.1117", "2.5", "3.0"]
J = 12


def coeffs(t, base):
    E = [(i, a) for i in range(3) for a in range(3)]

    def M_at(d):
        M = [[Fraction(base[i][a]) for a in range(3)] for i in range(3)]
        for (k, v) in d.items():
            i, a = E[k]
            M[i][a] += Fraction(v)
        return M
    A = lambda d: PT.assemble_M(J, t, M_at(d), with_gauge=True)  # noqa: E731
    A0 = A({})
    Ap = {k: A({k: 1}) for k in range(9)}
    Am = {k: A({k: -1}) for k in range(9)}
    lin = [(Ap[k] - Am[k]) / 2 for k in range(9)]
    quad = {}
    for k in range(9):
        quad[(k, k)] = (Ap[k] + Am[k]) / 2 - A0
        for l in range(k + 1, 9):
            quad[(k, l)] = A({k: 1, l: 1}) - Ap[k] - Ap[l] + A0
    # control: the quadratic model reproduces a mixed point exactly
    d = {0: Fraction(1, 3), 4: Fraction(-1, 2), 7: Fraction(1, 5)}
    pred = A0
    from flint import acb
    for k, v in d.items():
        pred = pred + lin[k] * acb(P5.q(v))
    for (k, l), C in quad.items():
        if k in d and l in d:
            pred = pred + C * (acb(P5.q(d[k])) * acb(P5.q(d[l])))
    ref = A(d)
    dev = max(float(abs(ref[x, y] - pred[x, y]).upper()) for x in range(ref.nrows()) for y in range(ref.ncols()))
    assert dev < 1e-20, ("quadratic model control", t, dev)
    return A0, lin, quad


def certify(t, base_name, base):
    t0 = time.time()
    A0, lin, quad = coeffs(t, base)
    lo, _ = P5.eig_enclosure(A0)
    n1 = math.sqrt(sum(P5.norm_bound(C) ** 2 for C in lin)) * (1 + 1e-12)
    N = np.zeros((9, 9))
    for (k, l), C in quad.items():
        v = P5.norm_bound(C)
        if k == l:
            N[k, k] = v
        else:
            N[k, l] = N[l, k] = v / 2
    n2 = float(np.linalg.eigvalsh(N).max()) * (1 + 1e-9)
    R = (-n1 + math.sqrt(n1 * n1 + 4 * n2 * lo)) / (2 * n2) * (1 - 1e-9) if lo > 0 else 0.0
    row = dict(t=t, base=base_name, lambda_min_base_lower=lo, linear_norm=n1, quadratic_lambda_max=n2,
               certified_radius=R, seconds=round(time.time() - t0, 1))
    print(row, flush=True)
    return row


def main():
    rows = []
    for t in TS:
        rows.append(certify(t, "theta", np.zeros((3, 3))))
        rows.append(certify(t, "alpha", np.eye(3)))
    (HERE / "e02_certify.json").write_text(json.dumps(dict(sector=J, rows=rows), indent=1) + "\n")


if __name__ == "__main__":
    main()
