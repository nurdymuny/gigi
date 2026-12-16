# Route B, variant (c): the Whitney–Wilson scheme with the sphere's metric (results)

Bee Rosa Davis · 16 December 2026 · Results of amendment 2 of the
[route-B registration](lattice-routeB-registration-2026-12-15.md). Everything here is floating point. Variant (c)'s
certified gate waits for its operator bounds.

**Receipts** (in `research/lattice-bridge-20261214/`):
- `routeB_m2c.py`, the operators, with its checks in `routeB_m2c_checks_level1.log`;
- `routeB_m2c_blocks.py`, giving `routeB_m2c_blocks_level{1,2w}.{json,log}`;
- the scoring: `routeB_m2c_score.py` → `routeB_m2c_score.txt`.

## In plain words

**With the sphere's own metric, the Whitney scheme is as accurate as Wilson's on V2w.**
- Its largest error over the 14 lines is 0.0158. Wilson's is 0.0228, and variant (b)'s, on the flat polytope, is 0.0920.
- It is the closer of the two to smooth on 6 of the 10 lines.
- The two schemes differ by at most 0.0248 on any line.

**It has the right spectrum on both meshes.** It matches the smooth counts in all 41 blocks, and every line below 19.5 is
named by its smooth partner. Both are floating point here.

**Four of the five registered predictions hold.**
- The one that fails: (c) beats (b) on 9 of the 10 lines on V2w, not all 10.
- On the −2 line, (b)'s error happens to be −0.00009, against (c)'s +0.0107.

**Level 1 is still pre-asymptotic for the higher lines.**
- There, (c)'s errors at 13, 14 and 17 run from −0.197 to −0.290, as predicted from the flat check.
- On V2w they run from +0.0002 to +0.0103.

**For the theorem.**
- (c) is the scheme the literature can reach: it has the exact metric, so no geometric error.
- On our meshes it is as accurate as the Wilson scheme.
- My recommendation stands: adopt (c) as the theorem's scheme, then certify its counts and enclosures. The operator
  bounds need the quadrature masses in midpoint–radius arithmetic.

## Results

**Checks before any spectrum** (level 1, `routeB_m2c_checks_level1.log`):

| check | result |
|---|---|
| the symmetric rule on monomials up to degree 7 | exact to 1.0·10⁻¹⁵ |
| with the Euclidean metric: the exact Whitney masses, curvature integrals and volumes | reproduced to 5.3·10⁻¹⁵ |
| s = 0 identities | C_W = 0; M1W and K_W to 9.1·10⁻¹⁶ |
| pulled-back volume against 2π² = 19.7392088022 | 19.7392087454 (the rule's error) |
| equivariance under six group elements | ≤ 2.2·10⁻¹⁴ |
| gauge covariance under a random transformation at every vertex | ≤ 4.9·10⁻¹⁴ |
| M1W positive definite | yes; smallest eigenvalue 0.02596 |

**Controls in the runs.**
- The Wilson lines reproduce the certified ones to 1.4·10⁻¹² on level 1 and 7.8·10⁻¹² on V2w.
- V2w's pulled-back volume is 19.7392088020.

**The 14 lines, as errors against smooth.** (c) is floating point; (b) and Wilson are the lines of their certified
enclosures.

| block | smooth | (c), level 1 | (b), level 1 | Wilson, level 1 | (c), V2w | (b), V2w | Wilson, V2w |
|---|---|---|---|---|---|---|---|
| 1⊠1 | −2 | +0.05656 | +0.01120 | −0.06143 | +0.01066 | −0.00009 | −0.01412 |
| 2⊠2 | 1 | +0.03365 | +0.05781 | +0.00688 | +0.00587 | +0.01130 | +0.00180 |
| 3⊠3 | 6 | −0.00179 | +0.13800 | +0.05140 | +0.00907 | +0.04153 | +0.01412 |
| 3⊠3 | 6 | +0.03963 | +0.18046 | +0.05878 | +0.01579 | +0.04829 | +0.01554 |
| 2⊠4s, 4s⊠2 | 7 | +0.03231 | +0.19633 | +0.07844 | +0.01158 | +0.04946 | +0.02028 |
| 1⊠5, 5⊠1 | 10 | +0.00409 | +0.23726 | +0.08125 | +0.01178 | +0.06586 | +0.02282 |
| 4s⊠4s | 13 | −0.24002 | +0.05648 | −0.05733 | +0.00323 | +0.07344 | −0.00374 |
| 4s⊠4s | 13 | −0.19708 | +0.10050 | −0.04873 | +0.01030 | +0.08055 | −0.00221 |
| 3⊠5, 5⊠3 | 14 | −0.20280 | +0.11799 | −0.03322 | +0.00439 | +0.08000 | +0.00163 |
| 2⊠6, 6⊠2 | 17 | −0.28971 | +0.09860 | −0.09193 | +0.00019 | +0.09197 | −0.00857 |

**On V2w, (c)'s errors are all positive**, at +0.00% to +0.59% of the line.

**From level 1 to V2w its error ratios are erratic**, from 5.73 down to sign changes. Level 1 is pre-asymptotic for (c)
on most lines.

## Predictions, scored

| registered | outcome |
|---|---|
| (c)1 floating counts equal the smooth counts in all 41 blocks, both meshes | **met** |
| (c)2 on V2w, (c)'s error is smaller than (b)'s on all 10 lines | **failed**: 9 of 10; not on −2 |
| (c)3 on V2w, (c)'s largest error over the 14 lines is below 0.03 | **met**: 0.01579 |
| (c)4 on level 1, (c)'s errors on the lines at 13, 14 and 17 are negative | **met**: −0.24002, −0.19708, −0.20280, −0.28971 |
| (c)5 every line below 19.5 named by overlap, both meshes | **met**: worst sin θ 0.0260 (level 1), 0.0039 (V2w) |

**Reported without a prediction.**

| comparison with Wilson | level 1 | V2w |
|---|---|---|
| within a factor of 3 of Wilson's error | 3 of 10 lines | 7 of 10 lines |
| on the same side of smooth as Wilson | 8 of 10 | 6 of 10 |
| closer to smooth than Wilson | 5 of 10 | 6 of 10 |

## Disclosures

1. **The flat check came first.** The exploratory flat check with the sphere's metric was run before amendment 2 and
   informed its predictions. No s = ½ spectrum of (c) was computed before the amendment.
2. **Floating point only.** The certified M2 gate and M3 enclosures for (c) are not done yet.
3. **The integration rule is part of the scheme**, as amendment 2 says. Its error against exact integration shows in the
   level-1 volume: 19.7392087454 against 2π² = 19.7392088022.

## What it means

**For the theorem.**
- (c) removes the geometric error that made (b) less accurate, and it is the setting of Licht §8 and Holst–Stern.
- On V2w its 14 lines sit within 0.0158 of smooth and within 0.0248 of Wilson's.
- So the computation supports adopting (c) as the theorem's scheme.
- What it still needs:
  - **Certification:** operator bounds for the quadrature masses.
  - **The lemmas of [B1](lattice-routeB-B1-literature-2026-12-16.md):** twisted consistency, twisted discrete compactness,
    and an eigenvalue lemma for the lattice twist.

**For the lattice bridge.**
- Two different discretisations now agree closely on V2w: the weighted Wilson scheme (DEC on a well-centred mesh) and the
  Whitney scheme with the exact metric (which needs no well-centredness).
- Both are close to the smooth sphaleron spectrum.

**What this is not.** It is not a certified result for (c), not a proof, and not a rate.
