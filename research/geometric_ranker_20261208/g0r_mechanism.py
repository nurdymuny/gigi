"""G0-R mechanism gates for the Riemannian arm, on synthetic objects only (no competition data).
1 metric: identity, symmetry, triangle inequality on random triples (quadrature tolerance 1e-6);
  plus the closed form BC(N(a), N(b)) = exp(-(a-b)^2/(8 sigma^2)) against the quadrature.
  (First run, before any data: identity failed at 8.8e-6 because arccos(BC) amplifies quadrature error near BC = 1.
  d_FR is now evaluated as 4 arcsin(sqrt(H^2/2)) with H^2 integrated directly; mathematically identical.)
2 stability: |d_beta(q', c) - d_beta(q, c)| <= (delta/tau) sqrt(1 + beta) under random shifts |shift| <= delta.
3 planted structure: decoy with the same fragment masses but different cut losses -> beta = 0 ties, beta > 0 ranks
  the true candidate first, in every trial.
4 planted mass: decoy with the same losses but shifted masses -> both beta = 0 and beta > 0 rank the true first.
5 quadrature: step sigma/8 vs sigma/16 changes no distance by more than 1e-6.
6 invariance: permuting peaks or fragments changes no distance (exactly, up to 1e-12).
Writes g0r-mechanism.json; exits non-zero if any gate fails."""
import json
import sys
from pathlib import Path

import numpy as np

import fr_arm as F

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(20261208)
BETAS = [0.0, 0.1, 0.25, 0.5, 0.75, 0.9]


def rand_candidate(n=25):
    root = rng.uniform(250, 450)
    frags = np.sort(rng.uniform(60, root - 15, n))
    parents = rng.integers(-1, np.arange(n))            # -1 = root
    loss = [(root if p < 0 else frags[p]) - frags[i] for i, p in enumerate(parents)]
    return frags, root, np.abs(np.array(loss))


def spectrum_from(frags, root, keep=0.6, noise=0.002):
    sel = rng.random(len(frags)) < keep
    mz = frags[sel] + rng.normal(0, noise, sel.sum())
    return [(mz, rng.uniform(0.1, 1, sel.sum()))], root


def main():
    out, ok = {}, True
    # 1 metric
    objs = []
    for _ in range(12):
        f, r, l = rand_candidate(); objs.append(F.candidate_object(f, r, l))
    ident = max(F.d_beta(o, o, 0.5) for o in objs)
    sym = max(abs(F.d_beta(a, b, 0.5) - F.d_beta(b, a, 0.5)) for a in objs[:6] for b in objs[6:])
    tri = 0.0
    for _ in range(300):
        a, b, c = (objs[i] for i in rng.choice(len(objs), 3, replace=False))
        for beta in (0.0, 0.5, 0.9):
            tri = max(tri, F.d_beta(a, c, beta) - F.d_beta(a, b, beta) - F.d_beta(b, c, beta))
    cf = 0.0
    for d in (0.0, 0.003, 0.01, 0.02, 0.05):
        A = F.Mixture.make([100.0], [1], F.TAU); B = F.Mixture.make([100.0 + d], [1], F.TAU)
        cf = max(cf, abs(F.bhattacharyya(A, B) - np.exp(-d * d / (8 * F.TAU ** 2))))
    g1 = bool(ident < 1e-6 and sym < 1e-12 and tri < 1e-6 and cf < 1e-9)
    out["G0R1_metric"] = dict(identity_max=ident, symmetry_max=sym, triangle_max_violation=tri, closed_form_err=cf, pass_=g1)
    # 2 stability
    worst = -1.0
    for _ in range(60):
        f, r, l = rand_candidate(); c = F.candidate_object(f, r, l)
        pk, pr = spectrum_from(*rand_candidate()[:2])
        delta = rng.uniform(0.0005, 0.02)
        shifted = [(m + rng.uniform(-delta, delta, len(m)), i) for m, i in pk]
        q, q2 = F.spectrum_object(pk, pr), F.spectrum_object(shifted, pr + rng.uniform(-delta, delta))
        for beta in BETAS:
            ratio = abs(F.d_beta(q2, c, beta) - F.d_beta(q, c, beta)) / ((delta / F.TAU) * np.sqrt(1 + beta))
            worst = max(worst, ratio)
    g2 = bool(worst <= 1 + 1e-6)
    out["G0R2_stability"] = dict(max_shift_over_bound=worst, pass_=g2)
    # 3 planted structure, 4 planted mass
    s3 = dict(trials=0, beta0_ties=0, beta_pos_true_first=0)
    s4 = dict(trials=0, beta0_true_first=0, beta_pos_true_first=0)
    for _ in range(40):
        f, r, l = rand_candidate()
        pk, pr = spectrum_from(f, r, keep=0.8)
        q = F.spectrum_object(pk, pr)
        true = F.candidate_object(f, r, l)
        decoy_s = F.candidate_object(f, r, rng.uniform(15, 200, len(l)))           # same masses, wrong losses
        decoy_m = F.candidate_object(f + rng.choice([-1, 1], len(f)) * rng.uniform(0.05, 3, len(f)), r, l)  # wrong masses
        s3["trials"] += 1
        s3["beta0_ties"] += int(abs(F.d_beta(q, true, 0) - F.d_beta(q, decoy_s, 0)) < 1e-12)
        s3["beta_pos_true_first"] += int(all(F.d_beta(q, true, b) < F.d_beta(q, decoy_s, b) for b in BETAS[1:]))
        s4["trials"] += 1
        s4["beta0_true_first"] += int(F.d_beta(q, true, 0) < F.d_beta(q, decoy_m, 0))
        s4["beta_pos_true_first"] += int(all(F.d_beta(q, true, b) < F.d_beta(q, decoy_m, b) for b in BETAS[1:]))
    g3 = bool(s3["beta0_ties"] == s3["trials"] and s3["beta_pos_true_first"] == s3["trials"])
    g4 = bool(s4["beta0_true_first"] == s4["trials"] and s4["beta_pos_true_first"] == s4["trials"])
    out["G0R3_planted_structure"] = dict(**s3, pass_=g3)
    out["G0R4_planted_mass"] = dict(**s4, pass_=g4)
    # 5 quadrature
    qd = 0.0
    for _ in range(20):
        f, r, l = rand_candidate(); c = F.candidate_object(f, r, l)
        pk, pr = spectrum_from(f, r); q = F.spectrum_object(pk, pr)
        qd = max(qd, abs(F.d_fr(q.P, c.P, 8) - F.d_fr(q.P, c.P, 16)), abs(F.d_fr(q.D, c.D, 8) - F.d_fr(q.D, c.D, 16)))
    g5 = bool(qd < 1e-6)
    out["G0R5_quadrature"] = dict(max_change_step8_vs16=qd, pass_=g5)
    # 6 invariance
    inv = 0.0
    for _ in range(10):
        f, r, l = rand_candidate(); pk, pr = spectrum_from(f, r)
        q = F.spectrum_object(pk, pr); c = F.candidate_object(f, r, l)
        perm = rng.permutation(len(pk[0][0]))
        q2 = F.spectrum_object([(pk[0][0][perm], pk[0][1][perm])], pr)
        p2 = rng.permutation(len(f)); c2 = F.candidate_object(f[p2], r, l[rng.permutation(len(l))])
        inv = max(inv, abs(F.d_beta(q, c, 0.5) - F.d_beta(q2, c2, 0.5)))
    g6 = bool(inv < 1e-12)
    out["G0R6_invariance"] = dict(max_change=inv, pass_=g6)
    out["all_pass"] = bool(g1 and g2 and g3 and g4 and g5 and g6)
    (HERE / "g0r-mechanism.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))
    sys.exit(0 if out["all_pass"] else 1)


if __name__ == "__main__":
    main()
