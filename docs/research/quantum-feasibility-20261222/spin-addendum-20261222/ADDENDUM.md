# Spin-resolved exploratory addendum

Bee Rosa Davis | Davis Geometric | December 22, 2026

Addendum to *Which Quantum Measurements Are Enough?* ([RESEARCH-NOTE.md](../RESEARCH-NOTE.md), `49cf4fd8`).

**Status: exploratory and retrospective.**
- **Inputs.** Everything here reads the archived study alone: `results.json`, `statevectors-trotter.npz` and
  `statevectors-exact.npz`. Section 4 also reuses the registered certificate in `../screens.py`, unchanged.
- **Unchanged.** The registration (`2d647a62`), the first-run results, the logs, the manifests and the research note
  are untouched.
- **Nothing new was run.** There is no new panel, no new Hamiltonian family, no quantum simulation and no paid
  computation. The receipts were written by re-executing the analysis of the 22 December review, with the same inputs
  and computations, to record their outputs.
- **What it is.** The 24 cases are development data, as Section 9 of the note proposes. Nothing here is a prospective
  result; Section 5 says exactly what is retrospective.

## 1. The flip parity is a total-spin parity

The isotropic Hamiltonian (1) commutes with every global rotation. F = X^{⊗n} is a rotation by π about x, up to the
phase iⁿ: X = i·e^{−iπX/2}. On the S^z = 0 state of a spin-S multiplet, a rotation by π about a horizontal axis acts as
d^S₀₀(π) = P_S(−1) = (−1)^S. Hence, for even n,

**F = iⁿ (−1)^S on every total-spin-S block of the half-filling space.**

**Credit.** This rule is established. Sandvik states it for exact diagonalization: a spin-S state of an N-site system
has spin-inversion quantum number +1 when N/2 and S are both even or both odd, and −1 otherwise. He derives it from a
decomposition into N/2 − S singlets and S triplets ([Sandvik 2010](https://arxiv.org/pdf/1101.3281), AIP Conf. Proc.
1297, 135, printed pp. 79–80). Since iᴺ = (−1)^{N/2}, the two statements agree. I claim no priority for it.

**Consequences.**
- **The two parity blocks are unions of total-spin sectors.** The blocks contain these spins, with these spin-sector
  dimensions in the half-filling space:

  | n | + block | − block |
  |---|---|---|
  | 6 | S = 1, 3 (9 + 1 = 10) | S = 0, 2 (5 + 5 = 10) |
  | 8 | S = 0, 2, 4 (14 + 20 + 1 = 35) | S = 1, 3 (28 + 7 = 35) |
- **The rival question is a spin question.** Asking which block holds the floor is asking whether the ground state's
  total spin is even or odd. On this panel the floor lies at S = 0 in 6 cases, S = 1 in 14 and S = 2 in 4.
- **Checked.** On every total-spin block of all 24 cases, the largest deviation of F from iⁿ(−1)^S is 1.8·10⁻¹⁵.

## 2. The parity contrast as one Pauli coefficient

### 2.1 The identity

For even n and any SU(2)-invariant A, such as A = MI − H,

**m_j⁺ − m_j⁻ = tr(P_m F A^j) = tr(Z^{⊗n} A^j),**

the second trace taken over the whole 2ⁿ-dimensional space, with no weight projector. Equivalently, the contrast is
2ⁿ times the coefficient of the Pauli word Z^{⊗n} in A^j.

**Proof.**
- On the spin-S isotypic component, A acts as I ⊗ A_S.
- tr(P_m F A^j) = iⁿ d^S₀₀(π) tr(A_S^j) = iⁿ(−1)^S tr(A_S^j).
- Z^{⊗n} = i^{−n} e^{iπS^z}, so tr(Z^{⊗n} A^j) = i^{−n} χ_S(π) tr(A_S^j) with χ_S(π) = (−1)^S.
- The two agree because i^{2n} = 1.

**Checked.** It holds exactly, in integers, at every archived order j = 0, …, 12 in all 24 cases. I don't know a
reference for this form, and I claim no priority for it.

### 2.2 The note's (12) and (12a) as corollaries

- **(12).** Z^{⊗n} has support n, while a product of j two-site Pauli words has support at most 2j. So the contrast
  vanishes for j < n/2.
- **(12a).** At j = k = n/2, the only way to reach Z^{⊗n} is a perfect matching D of ZZ terms, one per edge, in any
  of k! orders. Each term carries coefficient −J_e in A. Hence the contrast is 2ⁿ·k!·Σ_D Π_{e∈D}(−J_e), which is
  (−4)^k k! haf(J), the note's (12a).

### 2.3 The next order in closed form

At j = k + 1 there are 2k + 2 site slots for n = 2k sites, each of which must end in Z. Only three configurations do
it:
- **(a)** the identity term M·I, together with a perfect matching of ZZ terms;
- **(b)** a perfect matching in which one edge e is realised by its XX and YY terms. These commute, and
  X_iX_j·Y_iY_j = −Z_iZ_j;
- **(c)** a ZZ "claw": three edges {v,a}, {v,b}, {v,c} at one vertex, with Z_v³ = Z_v, together with a perfect
  matching of the remaining n − 4 vertices.

All other assignments leave some site with an identity or an X. Counting the (k + 1)! orders gives

m⁺_{k+1} − m⁻_{k+1} = 4^k (k+1)! (−1)^k [ M·haf(J) + Σ_D (Σ_{e∈D} J_e) Π_{e∈D} J_e
  − Σ_{claws} J_va J_vb J_vc · haf(J restricted to G∖{v,a,b,c}) ].

**Checked.** It holds exactly in all 24 cases. In n8-09, where haf(J) = 0, it gives the first contrast,
4,300,800 at order 5, equal to the archived value. The first differing orders are n6-08: 3, n8-06: 4, n8-09: 5.

## 3. Spin-resolved certificates at the registered incumbent

### 3.1 The moments

The spin-sector moments are exact differences of S^z-sector traces. Let t_m(j) = tr_{S^z=m}(A^j). Then the moments of
the spin-S sector, counting each multiplet once, are

μ_S(j) = t_S(j) − t_{S+1}(j).

Summed over the spins of each parity block, they reproduce the archived block moments exactly, at every order, in all
24 cases.

Unlike parity-block moments, they have no locality obstruction: they are informative from order 0.

### 3.2 The exclusions

**The method.** I kept the registered incumbent U and threshold T = M − U, and the registered certificate unchanged:
power sums and full atom removal, at orders 2–12. Only the sectors changed. Two exact positive-definiteness tests give
the ceiling:
- **Nested.** H on the plain computational S^z = m sector, minus U. Positive definiteness excludes every spin ≥ m at
  once, with no spin projection.
- **Individual.** The same test on each spin sector, using an exact basis of highest-weight vectors, ker S⁺.

| Sectors at the registered U | Half-filling states excluded (of 1080) |
|---|---:|
| Parity blocks (registered result) | 45 (4.2%) |
| Nested S^z test | 195 (18.1%) |
| Individual spin sectors | 239 (22.1%) |

The moment certificate reaches the exact positive-definiteness ceiling in every case, for both the nested and the
individual tests. That is the same phenomenon as §5.1 of the note, now at a finer resolution. The 24 fully polarized
S = n/2 states are among the 239.

**These are states excluded, not cost saved.** Excluding 22.1% of the states is not a 22.1% reduction in quantum
cost. Cost depends on how many sector jobs remain and on each sector's Krylov dimension. It also depends on preparing
seeds of definite spin, which the archived seeds mostly are not (Section 6). A spin-resolved design needs its own
registered cost model.

## 4. The note's Section 6, certified retrospectively

The note's Section 6 scored a better incumbent against an oracle. Here the oracle is replaced by certificates.

**The method.**
- **The leader.** It is chosen as in `../archive_diagnosis.py`: the sector whose chosen seed has the lower exact trial
  energy, with ties going to +.
- **The bound.** At each Krylov prefix r, the leader's saved Trotter Ritz vector is projected onto half filling. Its
  binary64 entries are exact rationals, so its exact Rayleigh quotient is a valid upper bound for the half-filling
  floor. U_r is the smaller of that quotient and the trial bound.
- **The decisions.** The rival is decided by the registered certificate on its archived moments, at T = M − U_r. The
  spin sectors are decided the same way.

| Prefix r | Rivals certified excluded (of 24) | Sector jobs (of 48) | Spin-resolved states excluded (of 1080) |
|---:|---:|---:|---:|
| 1 | 2 | 46 | 239 |
| 2 | 9 | 39 | 382 |
| 4 | 13 | 35 (27.1% fewer) | 550 |
| 6 | 15 | 33 (31.25% fewer) | 588 |
| 8 | 15 | 33 | 588 |
| 10 | 15 | 33 | 588 |

**Validity and reach.**
- All 144 bounds are valid: none falls below the archived floor.
- From r = 2 on, every bound comes from the Ritz vector rather than the trial energy.
- The note's oracle ceiling of 15 is reached with certified bounds and the registered certificate by r = 6.
- At r = 4 the job reduction, 27.1%, exceeds the registered 25% threshold.

## 5. Retrospective certification is not prospective performance

The table above is a retrospective certification of archived development cases. It does not show prospective
performance:
- **The data were already known.** The panel, the leader rule and the incumbent strategy were chosen after the
  registered run. The registered result remains 46 of 48 jobs.
- **The simulation was ideal.** The vectors come from noiseless classical Trotter simulation. On hardware the upper
  bound must come from measured overlap and energy matrices with error bounds, as in (14) of the note.
- **Costs are missing.** The count omits the cost of the leader's prefix and of the rival's certificate. It also
  omits the cost of making the incumbent sound.
- **A fresh panel is needed.** Any performance claim needs a fresh registered panel. These numbers motivate that
  registration; they do not replace it.

## 6. A hypothesis that failed

I asked whether the seeds' spin content explains which Krylov runs miss their floor. It doesn't:
- **The data.** Of the 144 seeds, 111 reach their block floor within 0.05 at r = 10 (CAT 38, FIXED 38, MATCH 35, as
  archived).
- **No separation.** Weight in the floor's spin has median 0.80 for hits and 0.60 for misses, and some misses have
  weight 1.0.
- **n8-03.** The FIXED seed is pure S = 1, the floor's spin, yet its ground-state weight is 0.0038.

The note's n8-03 diagnosis stands: the problem is overlap within the right spin sector.

## 7. For the next registration (not run)

Combine spin-resolved certification with adaptive incumbent refinement:
- **Certificate arm.** Use spin sectors, or the nested S^z test, with the registered certificate.
- **Incumbent arm.** Use certified Rayleigh bounds from early Krylov prefixes, made sound for hardware by (14).
- **Cost model.** Count sector jobs, Krylov dimensions, spin-adapted state preparation and the cost of certification,
  not states excluded.
- **Panel.** Use a fresh frozen panel.

## Files

| File | Contents |
|---|---|
| `addendum_common.py` | shared exact helpers; imports the registered `../screens.py` |
| `identities.py` → `identities.json` | Sections 1–2, per case |
| `spin_moments.py` → `spin-moments.json` | exact t_m(j) and μ_S(j), with the parity-block consistency check |
| `frozen_u.py` → `frozen-u-certificates.json` | Section 3: per case and per sector, positive definiteness and the certificate's order and method |
| `certified_incumbents.py` → `certified-incumbents.json` | Section 4: per case and per prefix, the exact vector (binary64 hex), Rayleigh quotient, U_r, and rival and spin decisions |
| `seed_spin.py` → `seed-spin.json` | Section 6 |
| `verify_addendum.py` → `verification.json` | read-only re-derivation of every decision and bound from the receipts |
| `run.log` | the recording run |
| `SHA256SUMS` | this folder's manifest |

## Reproduce

Run from this folder, with numpy, scipy and sympy:
```
python -B verify_addendum.py
python -B identities.py
python -B spin_moments.py
python -B frozen_u.py
python -B certified_incumbents.py
python -B seed_spin.py
```

- **The first command** recomputes every U_r from its stored vector, with its own Hamiltonian builder. It then
  re-runs the registered certificate on every recorded decision.
- **The others** reproduce their receipts byte for byte. They refuse to replace a receipt that differs.
