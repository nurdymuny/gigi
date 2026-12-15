# Naming the lattice's modes: results

Bee Rosa Davis · 14 December 2026 · Results of the registered test
([registration, with Amendment 1 and its correction](lattice-bridge-identification-prereg-2026-12-14.md)).
- The registration, the amendment, its correction and the script were all pushed before the run.
- Receipts are in `research/lattice-bridge-20261214/`: `identify.json` and `identify.log`, plus `crossing_smooth.py` →
  `crossing_smooth.txt` for the exploratory check in §3.

## In plain words

**Every low smooth mode lands on one lattice mode, named by overlap, not by rank.**
- At all five backgrounds, each of the eight lowest smooth clusters is carried by one lattice eigenline. The smallest
  overlap is 0.99992.
- Counting only the cases that carry information (sector $j\ge1$, in a class with several lattice copies), 26 of 26
  are named.

**Inside 3 ⊠ 3 the map says which is which.** The lattice has three modes there for two smooth ones. The two smooth modes
land on the lower two lattice lines, in the right order, at all four scored points. The third copy, the alias, sits at
68.7 in the scaled units, far above both.

**One thing the gauntlet could not have seen: a crossing the lattice does not keep.**
- At $s=\tfrac12$ the two smooth $(2,1)$ modes are exactly degenerate. A finer check (exploratory, run after the results)
  shows that they **cross**: the gap is linear in $|s-\tfrac12|$, with slope 20.656.
- The 600-cell splits them, at 5.76546 and 5.80183. Its two lines carry the smooth pair jointly
  ($\Omega=0.999995$), shared half and half.
- So the lattice turns the smooth crossing into an avoided crossing, 0.03637 wide. The lower lattice line carries one
  smooth branch at $s=0.35$ and the other at $s=0.65$: it hands over at the avoided crossing.

## 1. Controls (I0): PASS

| control | result | bound |
|---|---|---|
| the image stays in its predicted content | 6.6e-13 | $10^{-9}$ |
| image dimension $= m(j+1)(2r+1)$, every cluster and group | yes | exact |
| $\pi_j$ is a homomorphism on $2I$ (the convention check) | 2.1e-12 | $10^{-10}$ |
| sector 0 reproduces gauntlet A's twist overlaps, at all five $s$ | 1.3e-15 | $10^{-9}$ |

## 2. The gated predictions

**I1, every cluster named: PASS.**

| $s$ | clusters gated | informative | informative named | smallest $\Omega$ | named lines distinct |
|---|---|---|---|---|---|
| 0.20 | 8 | 5 | 5 | 0.999947 | yes |
| 0.35 | 8 | 5 | 5 | 0.999922 | yes |
| 0.50 | 7 | 4 | 4 | 0.999995 | yes |
| 0.65 | 8 | 6 | 6 | 0.999922 | yes |
| 0.80 | 8 | 6 | 6 | 0.999947 | yes |

**I2, order inside 3 ⊠ 3: PASS, 4 of 4.**
- At $s=0.2$, $0.35$, $0.65$ and $0.8$, the lower smooth $(2,1)$ cluster is named by the lower lattice line, and the upper
  by the next.
- $s=0.5$ is not scored (Amendment 1, A2).

## 3. The crossing at $s=\tfrac12$ (exploratory, not registered)

The smooth $(2,1)$ slice clusters near $\tfrac12$ (`crossing_smooth.txt`):

| $s$ | lower | upper | gap | gap$/|s-\tfrac12|$ |
|---|---|---|---|---|
| 0.350 | 4.81186741 | 7.96114230 | 3.14927489 | 20.99517 |
| 0.400 | 5.13223106 | 7.21303210 | 2.08080104 | 20.80801 |
| 0.450 | 5.52593551 | 6.56064256 | 1.03470705 | 20.69414 |
| 0.480 | 5.80031182 | 6.21355257 | 0.41324075 | 20.66204 |
| 0.490 | 5.89844605 | 6.10502048 | 0.20657443 | 20.65744 |
| 0.495 | 5.94879259 | 6.05207406 | 0.10328147 | 20.65629 |
| 0.500 | 6.00000000 | 6.00000000 | 0.00000000 | nan |
| 0.505 | 5.94879259 | 6.05207406 | 0.10328147 | 20.65629 |
| 0.510 | 5.89844605 | 6.10502048 | 0.20657443 | 20.65744 |
| 0.520 | 5.80031182 | 6.21355257 | 0.41324075 | 20.66204 |
| 0.550 | 5.52593551 | 6.56064256 | 1.03470705 | 20.69414 |
| 0.600 | 5.13223106 | 7.21303210 | 2.08080104 | 20.80801 |
| 0.650 | 4.81186741 | 7.96114230 | 3.14927489 | 20.99517 |

**Why the gap shape decides it.**
- The smooth operator is analytic in $s$, so its eigenvalue branches are analytic (Rellich). A kink is therefore
  impossible.
- A gap linear in $|s-\tfrac12|$ means the branches cross, each continuing through $\tfrac12$ with slope about
  $\pm10.33$. A touching would give a quadratic gap.
- The mirror maps each smooth branch to the other.

**On the 600-cell.**
- The mirror is exact on the lattice too (Proposition 8), so if its branches were exchanged, the crossing would be forced
  at $\tfrac12$. They are not exchanged: the lattice lines sit 0.03637 apart.
- That is the smooth gap at $|s-\tfrac12|\approx0.00176$.
- The lattice's lower line is 4.65953 at $s=0.35$ and $0.65$, and 5.76546 at $\tfrac12$: it is symmetric under the mirror.
  At $0.35$ it carries the smooth branch that rises through $\tfrac12$, and at $0.65$ the one that falls.

**Conjecture (labelled).** The smooth crossing is protected by something the smooth problem has and the lattice does not
keep: a conserved operator that tells the two $(2,1)$ clusters apart. If so, the avoided gap should close under refinement.
That is a prediction for stage B, to be registered there.

The same exact degeneracy appears for the $(3,\tfrac32)$ pair at $s=0.5$ (13 twice in Table 1). This run did not reach it.

## 4. Reported (I3)

**Gauge leakage.**
- At most 4.3e-04: the mapped smooth modes are almost exactly gauge-orthogonal on the lattice too.
- It is zero to rounding in the gauge-blind contents.

**Errors.**
- The lattice reads low everywhere, except for $2\boxtimes2$ and the breathing mode at $s=0.2$ and $0.8$.
- Relative errors of the named modes other than the breathing mode run from 0.0040 to 0.0692.
- The breathing mode's error is small in absolute terms (0.05 to 0.10). Its relative error is large only where its value
  is near zero (0.16 against 0.213).

**The registered expectation was too simple.** It said the error grows with $j$. In fact the absolute error tracks the
size of the mode, at every $s$:
- at fixed $r$ it grows with $j$;
- at fixed $j$ it grows with $r$;
- of the two $(2,1)$ clusters, the upper has the larger error.

Relative errors do not follow this pattern at $s=0.5$, where $2\boxtimes2$ sits at 1 and its relative error (0.0595) is
inflated.

**The copies the bridge did not use** sit between 68.6 and 71.6 (scaled), in the contents with two or
three copies. In $4s\boxtimes4s$ one more line sits at 14.2 to 17.0. That is plausibly the second $(3,\tfrac32)$ cluster
(smooth 15.62 and 19.06), but it was not mapped here.

## 5. Every cluster

$c=30.310835$, the scale from gauntlet A. "Line" counts the content's slice eigenlines from the bottom, starting at 0.

| $s$ | $(j,r)$ | content | lattice lines | smooth | lattice $\times c$ | $\Omega$ | line | rel. error | gauge leakage | other lines $\times c$ |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.20 | (0, 0) | 1 ⊠ 1 | 1 | 0.16000 | 0.21294 | 1.000000 | 0 | 0.3309 | 1.0e-15 | — |
| 0.20 | (2, 1) | 3 ⊠ 3 | 3 | 4.21506 | 4.14303 | 0.999997 | 0 | 0.0171 | 1.8e-04 | 10.279, 68.750 |
| 0.20 | (1, 0.5) | 2 ⊠ 2 | 1 | 4.41581 | 4.43526 | 1.000000 | 0 | 0.0044 | 1.1e-04 | — |
| 0.20 | (0, 2) | 1 ⊠ 5 | 2 | 6.40000 | 6.23286 | 1.000000 | 0 | 0.0261 | 5.6e-16 | 71.559 |
| 0.20 | (1, 1.5) | 2 ⊠ 4s | 2 | 7.38447 | 7.19803 | 1.000000 | 0 | 0.0252 | 2.3e-04 | 69.804 |
| 0.20 | (3, 0.5) | 4s ⊠ 2 | 2 | 8.00495 | 7.82072 | 0.999999 | 0 | 0.0230 | 8.8e-05 | 68.641 |
| 0.20 | (3, 1.5) | 4s ⊠ 4s | 4 | 9.88408 | 9.34593 | 0.999988 | 0 | 0.0544 | 1.7e-04 | 16.952, 62.628, 68.265 |
| 0.20 | (2, 1) | 3 ⊠ 3 | 3 | 10.80208 | 10.27863 | 0.999947 | 1 | 0.0485 | 1.4e-04 | 4.143, 68.750 |
| 0.35 | (0, 0) | 1 ⊠ 1 | 1 | -1.46000 | -1.51108 | 1.000000 | 0 | 0.0350 | 2.6e-15 | — |
| 0.35 | (1, 0.5) | 2 ⊠ 2 | 1 | 1.99763 | 1.98966 | 1.000000 | 0 | 0.0040 | 1.2e-04 | — |
| 0.35 | (2, 1) | 3 ⊠ 3 | 3 | 4.81187 | 4.65953 | 0.999959 | 0 | 0.0317 | 3.7e-04 | 7.659, 68.737 |
| 0.35 | (1, 1.5) | 2 ⊠ 4s | 2 | 6.93643 | 6.74518 | 0.999999 | 0 | 0.0276 | 3.8e-04 | 69.546 |
| 0.35 | (3, 0.5) | 4s ⊠ 2 | 2 | 7.39889 | 7.21321 | 0.999998 | 0 | 0.0251 | 2.3e-04 | 68.946 |
| 0.35 | (2, 1) | 3 ⊠ 3 | 3 | 7.96114 | 7.65901 | 0.999967 | 1 | 0.0380 | 3.2e-04 | 4.660, 68.737 |
| 0.35 | (0, 2) | 1 ⊠ 5 | 2 | 8.20000 | 7.91662 | 1.000000 | 0 | 0.0346 | -4.4e-16 | 71.180 |
| 0.35 | (3, 1.5) | 4s ⊠ 4s | 4 | 11.12404 | 10.35415 | 0.999922 | 0 | 0.0692 | 3.3e-04 | 14.166, 62.848, 68.231 |
| 0.50 | (0, 0) | 1 ⊠ 1 | 1 | -2.00000 | -2.10292 | 1.000000 | 0 | 0.0515 | 1.9e-15 | — |
| 0.50 | (1, 0.5) | 2 ⊠ 2 | 1 | 1.00000 | 0.94046 | 1.000000 | 0 | 0.0595 | 7.8e-16 | — |
| 0.50 | (2, 1) ×2 | 3 ⊠ 3 | 3 | 6.00000 | 5.76546, 5.80183 | 0.999995 | 0, 1 | 0.0391 | 4.3e-04 | 68.729 |
| 0.50 | (3, 0.5) | 4s ⊠ 2 | 2 | 7.00000 | 6.80226 | 0.999998 | 0 | 0.0282 | 3.6e-04 | 69.250 |
| 0.50 | (1, 1.5) | 2 ⊠ 4s | 2 | 7.00000 | 6.80226 | 0.999998 | 0 | 0.0282 | 3.6e-04 | 69.250 |
| 0.50 | (0, 2) | 1 ⊠ 5 | 2 | 10.00000 | 9.60534 | 0.999999 | 0 | 0.0395 | -4.4e-16 | 70.691 |
| 0.50 | (4, 0) | 5 ⊠ 1 | 2 | 10.00000 | 9.60534 | 0.999999 | 0 | 0.0395 | 1.1e-15 | 70.691 |
| 0.65 | (0, 0) | 1 ⊠ 1 | 1 | -1.46000 | -1.51108 | 1.000000 | 0 | 0.0350 | -1.8e-15 | — |
| 0.65 | (1, 0.5) | 2 ⊠ 2 | 1 | 1.99763 | 1.98966 | 1.000000 | 0 | 0.0040 | 1.2e-04 | — |
| 0.65 | (2, 1) | 3 ⊠ 3 | 3 | 4.81187 | 4.65953 | 0.999959 | 0 | 0.0317 | 3.7e-04 | 7.659, 68.737 |
| 0.65 | (3, 0.5) | 4s ⊠ 2 | 2 | 6.93643 | 6.74518 | 0.999999 | 0 | 0.0276 | 3.8e-04 | 69.546 |
| 0.65 | (1, 1.5) | 2 ⊠ 4s | 2 | 7.39889 | 7.21321 | 0.999998 | 0 | 0.0251 | 2.3e-04 | 68.946 |
| 0.65 | (2, 1) | 3 ⊠ 3 | 3 | 7.96114 | 7.65901 | 0.999967 | 1 | 0.0380 | 3.2e-04 | 4.660, 68.737 |
| 0.65 | (4, 0) | 5 ⊠ 1 | 2 | 8.20000 | 7.91662 | 1.000000 | 0 | 0.0346 | 0.0e+00 | 71.180 |
| 0.65 | (3, 1.5) | 4s ⊠ 4s | 4 | 11.12404 | 10.35415 | 0.999922 | 0 | 0.0692 | 3.3e-04 | 14.166, 62.848, 68.231 |
| 0.65 | (0, 2) (control) | 1 ⊠ 5 | 2 | 11.80000 | 11.26646 | 0.999991 | 0 | 0.0452 | 1.2e-15 | 70.138 |
| 0.80 | (0, 0) | 1 ⊠ 1 | 1 | 0.16000 | 0.21294 | 1.000000 | 0 | 0.3309 | -6.7e-16 | — |
| 0.80 | (2, 1) | 3 ⊠ 3 | 3 | 4.21506 | 4.14303 | 0.999997 | 0 | 0.0171 | 1.8e-04 | 10.279, 68.750 |
| 0.80 | (1, 0.5) | 2 ⊠ 2 | 1 | 4.41581 | 4.43526 | 1.000000 | 0 | 0.0044 | 1.1e-04 | — |
| 0.80 | (4, 0) | 5 ⊠ 1 | 2 | 6.40000 | 6.23286 | 1.000000 | 0 | 0.0261 | 0.0e+00 | 71.559 |
| 0.80 | (3, 0.5) | 4s ⊠ 2 | 2 | 7.38447 | 7.19803 | 1.000000 | 0 | 0.0252 | 2.3e-04 | 69.804 |
| 0.80 | (1, 1.5) | 2 ⊠ 4s | 2 | 8.00495 | 7.82072 | 0.999999 | 0 | 0.0230 | 8.8e-05 | 68.641 |
| 0.80 | (3, 1.5) | 4s ⊠ 4s | 4 | 9.88408 | 9.34593 | 0.999988 | 0 | 0.0544 | 1.7e-04 | 16.952, 62.628, 68.265 |
| 0.80 | (2, 1) | 3 ⊠ 3 | 3 | 10.80208 | 10.27863 | 0.999947 | 1 | 0.0485 | 1.4e-04 | 4.143, 68.750 |
| 0.80 | (0, 2) (control) | 1 ⊠ 5 | 2 | 13.60000 | 12.83953 | 0.999961 | 0 | 0.0559 | -6.7e-16 | 69.547 |

## What it shows, and what it does not

**What it shows.** On the round sphere, the 600-cell carries every low smooth mode into one lattice mode, by a map that
follows the smooth field along each link. The modes are named by overlap, so the lattice's order can be checked inside a
class, and it is right where it is defined.

**What it does not show.** Convergence, or trust away from the round sphere. Those are stages B and C.

**What it found.** A smooth crossing the lattice opens into an avoided crossing. A matching by sorted values cannot see
this, because at every single $s$ the lower lattice line does carry the lower smooth mode.

## Next

1. **Stage B.**
   - $\Gamma$-invariant refinements, with the bridge run at each level.
   - Registered predictions: $h^2$ convergence of the named eigenvalues, and the avoided gap at $s=\tfrac12$ closing.
2. **The $(3,\tfrac32)$ pair at $s=\tfrac12$.** The same question, one class up.
3. **What protects the smooth crossing.** A conserved operator, if there is one, should be visible in the builder.
