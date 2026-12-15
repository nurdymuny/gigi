# A lattice that has to earn the smooth answer: gauntlet A, results

Bee Rosa Davis · 14 December 2026 · Results of the registered test
([research note and draft spec, with Amendment 1](lattice-gauntlet-A-2026-12-14.md)). The measurement script was
committed before the run; receipts are in `research/lattice-bridge-20261214/` (`lattice_measure.json`,
`measure.log`).

## In plain words

**The 600-cell earned the smooth answer.**
- Every control passes.
- Both gated predictions pass.
- The lattice tells the right mode from a look-alike, even though it has only 120 vertices.

**The floor is the breathing mode, not Helike.** On the round sphere, the lowest mode of the lattice is the breathing
mode, in the room the smooth theory assigns it, with the predicted signs at every background.

**Helike is found, by overlap.** Her mapped smooth mode lands on the lower of the two lattice modes in her room, with a
squared cosine of at least 0.99996. Her lattice
eigenvalue rises with $s$ as the smooth $4+12s$ does, within 3% to 6%.

**A correction to Square 3.** Square 3 found a gauge-blind floor on the 600-cell and called it a lattice Helike. Its floor
values are exactly the breathing eigenvalues measured here, in $1\boxtimes1$:
- $+0.00703$ at $s=0.2$ and $0.8$;
- $-0.04985$ at $s=0.35$ and $0.65$.

The floor is gauge-blind, as Square 3 said, but it is the breathing mode. Helike sits far above it. Square 3's other
conclusions (the selection rule, the nesting, the rates) are unaffected. This is the kind of look-alike the gauntlet was
built to catch.

## Controls (G0)

| control | result | bound |
|---|---|---|
| (a) commutation with symmetry generators | 2.5e-13 | $10^{-11}$ |
| (b) the $1\boxtimes1$ eigenvalue against $S''(s)/\lVert v\rVert^2$ (analytic $S''$) | 2.1e-13 relative | $10^{-8}$ |
| (c) content dimensions equal Proposition 6 | yes | exact |
| (d) rank $G$ at $s=0,0.2,0.35,0.5,0.65,0.8$ | 357, 360, 360, 360, 360, 360 | 357, then 360 |
| (e) mirror $s\leftrightarrow1-s$, labels exchanged | 1.1e-13 relative | $10^{-10}$ |
| the twist's image stays in $1\boxtimes5$ | 2.0e-12 | (map check) |
| the breathing direction maps onto $v$ | $\cos^2\ge1.000000000000$ | (map check) |

## The gated predictions

**Scale.** $c=4/\lambda^{\rm lat}_{\rm br}(0)=30.310835$.

| $s$ | lattice floor | its content | floor $\times c$ | smooth breathing | Helike: $\omega_{\rm low}$ | Helike $\times c$ | smooth $4+12s$ |
|---|---|---|---|---|---|---|---|
| 0.20 | +0.00703 | 1 ⊠ 1 | +0.2129 | +0.1600 | 1.000000 | 6.2329 | 6.4000 |
| 0.35 | -0.04985 | 1 ⊠ 1 | -1.5111 | -1.4600 | 1.000000 | 7.9166 | 8.2000 |
| 0.50 | -0.06938 | 1 ⊠ 1 | -2.1029 | -2.0000 | 0.999999 | 9.6053 | 10.0000 |
| 0.65 | -0.04985 | 1 ⊠ 1 | -1.5111 | -1.4600 | 0.999991 | 11.2665 | 11.8000 |
| 0.80 | +0.00703 | 1 ⊠ 1 | +0.2129 | +0.1600 | 0.999961 | 12.8395 | 13.6000 |

**G1, the floor: PASS.** At every $s$ the floor lies in $1\boxtimes1$, with sign $+$ at $0.2$ and $0.8$, and $-$ at
$0.35$, $0.5$ and $0.65$, as registered.

**G2′, Helike identified: PASS.**
- The partner is the lower $1\boxtimes5$ eigenline at every $s$, including $s=0$; there $\omega_{\rm low}=1$ up to
  rounding.
- Her scaled eigenvalue rises across the grid.

## Benchmark outcomes

These are not certificates (Amendment 1, A2).

- **$\delta$, measured at $s=0$:** 0.3167, in units where the flat floor is 4.
- **G2, the class check:** $1\boxtimes5$ holds two lattice eigenvalues at every $s$.
- **G3:** at every $s>0$, each of the 6 or 7 lattice slice eigenvalues with $c\lambda\le9$ lies in a content that hosts a
  smooth cluster within $9+\delta$.
  - The second half of G3 was registered but not implemented in the script, and I computed it afterwards (*post hoc*): no
    content holds more such eigenvalues than it has smooth clusters within $\pm\delta$.
- **G5, between classes only:** 123 of 123 scored pairs agree in order. Per $s$: 0.20: 25/25, 0.35: 24/24, 0.50: 25/25, 0.65: 24/24, 0.80: 25/25.
  Pairs within $2\delta$, and pairs in the same class, were not scored.

## What it means, and what it does not

**What it shows.**
- On the round sphere, where both sides are exact, a lattice with 120 vertices puts the floor in the right room with the
  right signs.
- It carries Helike, identified by overlap, not by rank, into her own room, with her rise along the family.
- The exact identities (the breathing eigenvalue, the rank condition and the mirror) hold to rounding, so the
  implementation is right.

**What it does not show.**
- That this lattice can be trusted on squashed spheres.
- That its low modes converge as it is refined.
- That an unmatched mode elsewhere would be spurious.

The flat benchmark $\delta$ is not an error bound away from the flat field. The smooth floor claim still rests on the
computed sectors $j\le8$.

## Next

1. **The identification bridge beyond sector 0.** For $j>0$ the smooth field varies along a link, so the map needs ordered
   exponentials. This is the bridge to build first.
2. **Stage B.** $\Gamma$-invariant refinements of the 600-cell with Whitney weights; the same gates at each refinement,
   with the predicted $h^2$ convergence.
3. **Stage C.** Berger $t\neq1$, with the left $2I$ and a right $\mathbb Z_{10}$.
4. **Stage D.** The proof, including a bound on the omitted sectors.
