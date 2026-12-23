# Independent review of `6b34cde1`

December 22, 2026. Post hoc: nothing in this folder was registered, and
nothing here changes a receipt of the registered study.

## Scope and methods

The review checked the proofs in `../PROOF.md` and `../RESEARCH-NOTE.md`
by hand and found no mathematical correction required. It then
reproduced every registered number with independent code that shares
nothing with `exact.py` or `verify.py`, using different methods on
purpose:

- kernels from the global shifted matrix
  K(t) = sum a_i (I - swap_NN) - t sum (I - swap_NNN), with ranks modulo
  999999937 and 1000000007 and exact null vectors as the matching
  bounds, instead of the local constraint rows;
- spin-sector polynomials from magnetization-sector determinants on
  the complement of the polarized vector, divided sector by sector,
  with no highest-weight basis;
- inertia at rational t from exact characteristic polynomials.

## Results (`indep.py`, `indep.log`)

- A. Local identity. Symbolically, Q^2 = lambda Q, tr Q = 2 lambda and
  rank Q = 2, with lambda = (x0^2 + x0 x1 + x1^2)/(x0 x1). The affine
  one-down amplitudes lie in the kernel.
- B. Rings at t=1 with couplings (7,4,3). Nullity one in every
  magnetization at n=6 and n=9, and in half magnetization at n=12
  (rank 923 of 924). The uniform and alternating controls at n=6 and 8
  have nullity two at half magnetization only.
- C. Open chains with increments (1,2,3,...), N=4 to 10. Nullity exactly
  two in every interior sector, certified by the constant and
  coordinate-sum vectors, and one at the extremes. The uniform and
  alternating controls, N=4 to 8, have modular nullity min(k,N-k)+1.
- D. Six-site polynomials. All three factorizations equal the study's.
  t_6 is exactly the smallest root of the spin-0 factor. All roots are
  real, positive and simple, none lies in [0,1], and only spin 0 has a
  root in [0,27/25].
- E. Inertia, as negative multiplets by spin:

  | t | Negative multiplets |
  |---|---|
  | 1 | none; the only zero modes are the polarized multiplet |
  | 1.016 | none |
  | 1.017 and 27/25 | spin 0 |
  | 1.09 | spins 0 and 1 |
  | 1.13 | spins 0, 1 and 2 |

- F. One-magnon Bloch determinant 4(c-1)[(1+c)t^3 - 21t^2 + 61t - 42]
  and its thresholds for m=2 to 12, 20, 50 and 100. At m=100,
  m^2(t_1-1) = 0.789533, against 2.368487 for the trial bound.

The study's own record also replays. `python manifest.py` reports 13
files verified. `python verify.py` on a scratch copy without
`verification.json` writes a receipt byte-identical to the recorded one.

## Post-hoc exploratory checks (`explore.py`, `explore2.py`)

These test whether the registered hypothesis, that every window is
generic, is needed.

- `explore.py`, rings at t=1:
  - Increments (1,1,2), (1,1,3) and (1,2,4), that is couplings (5,5,3),
    (6,6,8/3) and (8,9/2,11/4), at n=6 and 9 (all sectors) and n=12
    (half magnetization): nullity one.
  - The same increments on open chains, N=4 to 9: rigid.
  - Period-four increments (1,2,1,3) on rings at n=8 (all sectors) and
    n=12 (half magnetization): nullity one.
  - The same increments on open chains: nullity three at N=4 and k=2,
    where the only window is degenerate, and rigid from N=5.
- `explore2.py`:
  - Open chains whose only generic window sits at one end,
    (1,2,1,2,1,2,3), (3,1,2,1,2,1,2) and (1,1,1,1,1,2): rigid.
  - The fully 2-periodic (1,2,1,2,1,2,1): modular nullity min(k,N-k)+1.
  - The ring (1,2,1,2,1,2,1,3) at n=8: nullity one.

These checks motivated the one-site extension lemma of Section 3.3 of
the research note, which proves the general statement. The checks are
not the proof.

## Reproduce

From this folder, tested with Python 3.11, SymPy 1.14 and NumPy 1.26:

    python -B indep.py > indep.log
    python -B explore.py > explore.log
    python -B explore2.py > explore2.log

`explore.py` and `explore2.py` import `indep.py` from the working
directory. Only the final timing line of `indep.log` varies between
runs. `SHA256SUMS` pins the files in this folder.
