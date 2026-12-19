# W4, split: results

Bee Rosa Davis · 19 December 2026 · Route B, variant (c), s = 0

**Status.** Run after my review of the [registration](lattice-routeB-W4-split-registration-2026-12-19.md)
(`1fe9a904`). Every prediction is met, and every control passes. W4's registered verdict stays "not met". This splits
and resolves its numbers; it does not re-score it.

## The answer

At level 0, W4's mass error is the ideal rule's truncation. The pinned binary64 rule adds at most 9.843·10⁻¹⁶ to it.
At level 1, the ideal rule's mass truncation is 1.28·10⁻⁷, below W4's 10⁻⁶ threshold.

| Item | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| P1, level-0 truncation | max_t μ^T inside [4.475·10⁻⁶ − 10⁻¹², 4.493·10⁻⁶ + 10⁻¹²], width ≤ 10⁻⁹ | [4.479798084697, 4.479798548695]·10⁻⁶, width 4.6·10⁻¹³ | **met** |
| P2, level-0 departure | max_t μ^R ≤ 10⁻¹² | ≤ 9.843·10⁻¹⁶ | **met** |
| P3, level-1 truncation | max_t μ^T inside [1.0·10⁻⁷, 2.0·10⁻⁷] | [1.2801802120, 1.2801804245]·10⁻⁷ | **met** |

All intervals are rounded outward from the receipt.

**D1, reported and not scored; a floating-point diagnostic, not part of the enclosure.** The first omitted terms of the expansion, P₂q³ + P₄q², alone give μ = 3.358·10⁻⁶ at
level 0. That is three quarters (0.750) of μ^T, so they are its leading term. The rest comes from higher powers of q:
at level 0, q is at most ρ = 0.143, which is not small.

## Controls

| Control | Outcome | |
| --- | --- | --- |
| C1, exactness | for every entry of M₂ and I, the ideal rule minus the exact moments encloses 0 (widest radius 8.3·10⁻³⁶) | pass |
| C2, flat metric | every entry of M − L encloses 0, and μ^T ≤ 7.4·10⁻³⁵ | pass |
| C3, truncation is visible | the degree-5 rule gives μ^T in [2.5782142432, 2.5782142460]·10⁻⁴, strictly above the degree-7 enclosure | pass |
| C4, the old reference | step 2's own reference routine (N = 12) overlaps L entrywise on all 600 level-0 cells, which are the same cells as here; step 2's widest radius is 1.6·10⁻¹¹ | pass |
| C5, fingerprints | recorded below | pass |

**Level 1:**
- **The list:** 10,800 cells. Under all 240 maps of the exact action, no image of a fingerprinted cell is missing from
  the list. The exact recipes match the construction's coordinates to 1.1·10⁻¹⁶.
- **Orbits:** two.
  - The orbit of 7,200 cells (representative cell 0) has μ^T in [1.2801802120, 1.2801804245]·10⁻⁷.
  - The orbit of 3,600 cells (representative cell 7200) has μ^T in [3.8539721556, 3.8539727846]·10⁻⁸.
- **The sample check:** all 100 cells drawn with seed 20261219 agree with their representatives (worst midpoint
  difference 6.6·10⁻²⁴).

## How the numbers were made

- **The exact reference.**
  - The one-form mass integrand P/(1 − q) was integrated as Σ_{j≤18} ∫P q^j against the Dirichlet moments.
  - The certified tail, 3.6·10⁻¹⁷, is below the target of 10⁻¹⁴ times L's smallest eigenvalue (1.4993·10⁻²).
  - Everything ran in python-flint 0.9.0 balls at 128 bits. No step needed more.
- **The level-0 reduction.** The scalar blocks depend on a cell only through its edge Gram matrix Γ (Section 3 of the
  [quadrature note](lattice-routeB-V2w-quadrature-2026-12-19.md)), including the pinned rule's evaluation. The run
  checked exactly, in ℚ(√5), that all 600 cells of the 600-cell have the same Γ. It then computed the blocks once. The
  registration says "every level-0 cell", and this is how that was established: by an exact check, not by sampling.
- **The pencil bounds.**
  - μ^T: an enclosed Rayleigh quotient gives the lower bound, and certified positive definiteness (ball Cholesky) of
    μL ∓ (M − L) gives the upper.
  - μ^R: ‖M_pin − M_ideal‖_F over a certified lower bound on L's smallest eigenvalue.
  - **The stored nodes.** The pinned rule's binary64 barycentric coordinates sum to one only to within 7.64·10⁻¹⁷
    (936 of the 1536 nodes are off by a nonzero amount). M_pin evaluates the integrands at the nodes exactly as stored,
    as the route-B implementation does (`routeB_m2c.py`, line 77), so μ^R includes this normalization defect.

## Fingerprints (C5)

- **Level-0 tetrahedra** (600, sorted 4-cliques of the exact 600-cell):
  `da171896a23e9dbb3f3f7bf82627a0187221004d26530dea9d1806f03de2893e`.
- **Level-1 tetrahedra** (10,800, construction order):
  `e6b3b9c894e56ca47a1647980ec04b098d8b7ce2681a8a78b02ec1a27c70db4f`.
- **The pinned rule's bytes** (nodes then weights, little-endian binary64):
  `ea613c3131b6a01885043a59b7729ac9f4fc74b079aea5058b59ada79b45e1f1`.

These identify the lists used here. Identity with the unrecorded lists behind W4's receipts is not claimed. At level
0, however, C4 ran step 2's own code on its own cell list and found the same 600 cells.

## Disclosures

1. **The first attempt stopped before producing any result.** The cell geometry used the ball library's power operator,
   which computes a real power through a logarithm, so it returned NaN for a negative coordinate difference. The run's
   own finiteness check stopped it. The powers are now exact repeated multiplications.
2. **The first complete run printed C2's μ^T bound as NaN.** C2's registered test, that every entry encloses 0, passed
   in that run too. The NaN came from taking the square root of a ball straddling zero. The bound now uses each entry's
   absolute upper value. The receipt is the following run, and every other number in it is identical to the first
   complete run.

Neither fix changes what is measured or scored.

3. **Outward rounding, after the external review of 19 December 2026.** Three float conversions in `w4_split.py`
   rounded to nearest instead of outward:
   - the radius of the certified series tail;
   - the quotient for μ^R;
   - the quotient for C2's bound.

   Each denominator is an exact point ball, so the quotient is the only rounding there. `w4_split_outward.py` is
   `w4_split.py` with these three conversions rounded up. Its receipt is `w4_split_outward.json`, with
   `w4_split_outward.log`. Against the registered receipt, only two fields change, each by one unit in the last
   place, upward:
   - μ^R, from 9.842814910613684·10⁻¹⁶ to 9.842814910613686·10⁻¹⁶;
   - C2's bound, from 7.415698785510681·10⁻³⁵ to 7.415698785510682·10⁻³⁵.

   Every μ^T enclosure is identical. P1, P2 and P3 are met, and every control passes. Every bound quoted above
   stands as printed. The registered script and receipt are unchanged.

## What this changes

- ***When the Lattice Earns the Spectrum*, Section 8.** It says I had not separately enclosed the truncation and binary64
  contributions to W4's level-0 mass error, or isolated a leading coefficient. Its next version can say instead:
  - the error is the ideal rule's truncation, [4.4797980, 4.4797986]·10⁻⁶;
  - the pinned rule's departure contributes at most 9.843·10⁻¹⁶;
  - the degree-8 terms carry three quarters of it.

  Whether and how to change it is my call.
- **Step 2's results note.** Its clarification, that the level-0 error "is truncation" and "not binary64 rounding", now
  rests on enclosures.
- **Level 1.** Its ideal-rule mass truncation is resolved below W4's 10⁻⁶ threshold, for the fingerprinted list.

## What it does not change

It changes neither W4's registered verdict, nor any existing receipt, nor the published papers. It involves no spectra,
no V2w and no twisted transports.

## Replay

```
python3.11 research/routeB-quadrature-20261219/w4-split/w4_split.py OUT.json
```

It takes about two and a half minutes. The receipt and its log are `w4_split.json` and `w4_split.log`, with their
`SHA256SUMS`.
