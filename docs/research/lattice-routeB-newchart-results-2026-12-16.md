# Route B and the sweep, certified in the replacement chart (results)

Bee Rosa Davis · 16 December 2026 · The redo required by the
[reduced-basis review](https://github.com/nurdymuny/gigi/blob/5c469506/research/lattice-reduced-basis-20261216/RESULTS.md)
and registered in the [route-B registration](lattice-routeB-registration-2026-12-15.md), section "certification moves
to the replacement chart".

**Receipts** (in `research/lattice-bridge-20261214/`):
- `routeB_newchart.py`, giving `routeB_newchart_level{1,2w}_{wilson,b,c}.{json,log}`;
- the scoring: `routeB_newchart_score.py` → `routeB_newchart_score.txt`;
- the review's verifier, copied unchanged to `research/lattice-reduced-basis-20261216/basis_budget.py`
  (sha256 6376ff0e…).

## In plain words

**All three schemes are now certified on both meshes in the replacement chart.** The three schemes:
- the weighted Wilson scheme;
- the flat-polytope Whitney variant (b);
- the sphere-metric Whitney variant (c), the theorem's scheme.

In each of the 41 symmetry blocks, the number of modes below each of the nine thresholds equals the smooth count, and
every line below 19.5 is enclosed to within 10⁻⁴.

**These certificates replace the old-chart ones,** which rested on a basis bound the review found unjustified. This run:
- uses the review's chart and basis bounds;
- adds a bound for evaluating that chart in floating point;
- checks every sign again with a stricter, outward-rounded inertia test.

No old margin is reused.

**For the Wilson scheme, this is the end-to-end count the review listed as open,** on both meshes.

**What it still rests on.**
- The exact group action on the prescribed mesh incidence, as the review states.
- Each scheme's operator bounds: the sweep's Hessian bound for Wilson, and the midpoint–radius bounds for (b) and (c).

**Nothing moved.** All 84 lines from the earlier runs lie inside the new enclosures, and the comparisons between the
schemes come out as before:
- (b)'s registered predictions still fail;
- on V2w, (c) is certifiably closer to smooth than Wilson on 6 of 10 lines.

## How the certificate works

1. **The chart.** The review's own functions build the chart for every block, in this run. Its proposals are SVDs, and
   those can differ across numerical libraries, so the templates and their bounds come from the same run that uses them.
   - Every character rank is isolated as an integer.
   - Every Gram defect is below 1/100.
   - Every multiplicity matches the archive.
   - The weighted dimensions cover both field spaces exactly: 36,720 and 293,040 links; 4,320 and 41,040 sites.
2. **The lift in floating point.** Each entry's rounding is bounded by a γ-factor times the product of the absolute values
   of its factors, summed in Frobenius norm over each orbit. Orbits have disjoint supports, so the chart bound is the
   largest orbit bound.
   - The total distance to the exact lift, the review's distance plus this evaluation bound, is at most 5.7·10⁻⁹ on
     level 1 and 8.0·10⁻⁹ on V2w.
3. **The reduced pencils.** A = VᵀHV, B = VᵀMV and C = WᵀGᵀMV, each with every error term:
   - the rounding of the reduction;
   - the operator error, times ‖V‖²;
   - the review's basis terms ‖H‖(2v + Δ)Δ for A and B, and ‖GᵀM‖(Δ_W v + (w + Δ_W)Δ_V) for C.
4. **The signs, verified.** Q are the floating eigenvectors of the bordered matrix K.
   - The congruence QᵀKQ is bounded with every rounding included, and so is ‖QᵀQ − I‖. Once that is below ½, Q is
     nonsingular, so Sylvester's law gives inertia(K) = inertia(QᵀKQ).
   - Weyl then fixes the signs whenever every |μ| exceeds the total radius.
   - A nonsingular K also proves that the gauge constraint has full rank, so the count is #neg(K) − rank C.
   - The reduced mass B is checked positive definite the same way, in every block.
   - This replaces the sweep's `count_detail`, whose residual term drops a factor of up to two and uses a column sum
     where it needs a 2-norm bound.
5. **Enclosures.** Counts are taken at l ± d, with d the smallest of 10⁻⁶, 10⁻⁵, 10⁻⁴, 10⁻³ that certifies. Neighbouring
   lines share the midpoint between them, so close pairs are enclosed one line at a time, including the Wilson pair at
   13 on V2w that needed a separate supplement before.

## Results (from `routeB_newchart_score.txt`)

| mesh | scheme | counts in 41 blocks × 9 thresholds | lines enclosed | smallest margin | half-widths | ‖δH‖₂, ‖δM‖₂ |
|---|---|---|---|---|---|---|
| level 1 | Wilson | all equal smooth, certified | 14 of 14 | 16,128× | 10⁻⁶, 10⁻⁵ | 2.8·10⁻¹², 2.7·10⁻¹⁶ |
| level 1 | (b) | all equal smooth, certified | 14 of 14 | 9,963× | 10⁻⁶, 10⁻⁵ | 3.8·10⁻⁸, 1.2·10⁻¹¹ |
| level 1 | (c) | all equal smooth, certified | 14 of 14 | 10,333× | 10⁻⁶, 10⁻⁵ | 2.2·10⁻⁹, 3.1·10⁻¹¹ |
| V2w | Wilson | all equal smooth, certified | 14 of 14 | 583× | 10⁻⁶ to 10⁻⁴ | 7.5·10⁻¹², 3.8·10⁻¹⁶ |
| V2w | (b) | all equal smooth, certified | 14 of 14 | 457× | 10⁻⁵, 10⁻⁴ | 2.4·10⁻⁸, 1.9·10⁻¹² |
| V2w | (c) | all equal smooth, certified | 14 of 14 | 462× | 10⁻⁶ to 10⁻⁴ | 1.4·10⁻⁹, 3.5·10⁻¹² |

**The theorem's scheme (c) and the Wilson scheme on V2w,** as certified enclosures, printed rounded outward (lower ends
down, upper ends up) so that each printed interval contains the certified one:

| block | smooth | (c) | Wilson |
|---|---|---|---|
| 1⊠1 | −2 | [−1.989339, −1.989336] | [−2.014125, −2.014122] |
| 2⊠2 | 1 | [1.005857, 1.005878] | [1.001786, 1.001807] |
| 3⊠3 | 6 | [6.009056, 6.009077] | [6.014113, 6.014134] |
| 3⊠3 | 6 | [6.015778, 6.015799] | [6.015534, 6.015555] |
| 2⊠4s, 4s⊠2 | 7 | [7.011566, 7.011587] | [7.020274, 7.020295] |
| 1⊠5, 5⊠1 | 10 | [10.011769, 10.011790] | [10.022807, 10.022828] |
| 4s⊠4s | 13 | [13.003126, 13.003327] | [12.996162, 12.996363] |
| 4s⊠4s | 13 | [13.010197, 13.010398] | [12.997694, 12.997895] |
| 3⊠5, 5⊠3 | 14 | [14.004286, 14.004487] | [14.001527, 14.001728] |
| 2⊠6, 6⊠2 | 17 | [17.000182, 17.000203] | [16.991422, 16.991443] |

**The comparisons, recomputed from these enclosures,** match the earlier floating and old-chart results.

| comparison | level 1 | V2w |
|---|---|---|
| (b) within a factor of 3 of Wilson (certified ends) | 6 of 10 lines | 3 of 10 |
| (b) on the same side of smooth as Wilson (M3) | 5 of 10 | 7 of 10 |
| (c) within a factor of 3 of Wilson | 3 of 10 | 7 of 10 |
| (c) on the same side of smooth as Wilson | 8 of 10 | 6 of 10 |
| (c) certifiably closer to smooth than Wilson | 5 of 10 | 6 of 10 |

## What this does not do

- **It is not a convergence result or a rate.** Those need the lemmas listed in
  [B1](lattice-routeB-B1-literature-2026-12-16.md).
- **It does not justify the exact group action on the mesh incidence.** That remains the scope condition, as in the
  review.
- **It does not re-derive the sweep's Hessian error bound for the Wilson operator.** That bound is used as the sweep
  stated it. The review did not examine it.

## Disclosures

1. **Parallel runs, and a duplicate start.** To save time, (c) on V2w was started alongside (b) instead of after it.
   - When (b) finished, the original queued loop started a second (c) run before I stopped it, about 25 seconds in.
   - That second run wrote no results. But its start truncated the first run's log: 9,489 of its 9,889 bytes are null
     bytes, and only the last two lines survive.
   - The first run's JSON receipt is complete. The truncated log is not kept.
   - A replay from the cached operators, with a full log, is `routeB_newchart_level2w_c_replay.{json,log}`.
   - It reproduces the first run exactly: the same counts, the same lines (difference 0.0) and the same enclosure ends.
2. **Printed bounds are rounded outward.** Upper bounds are rounded up and lower bounds down, and enclosures are printed
   with the lower end down and the upper end up.
   - The first version of this note rounded to nearest. Every one of its 84 printed enclosures then failed to contain
     the certified interval at the printed precision, and several operator bounds were printed slightly too small.
   - Smallest margins are lower bounds, so they are rounded down. Three were first printed rounded up (10,334, 584
     and 458 for 10,333.6, 583.7 and 457.7).
   - The certificates are computed at full precision and are unaffected. The receipts carry full precision.
3. **The verifier was copied into main unchanged** at its path on `docs/lattice-bridge-paper`, so the two branches merge
   cleanly.

## For the lattice-bridge paper (my call to make)

The Wilson rows here are the end-to-end replacement-chart counts on both meshes. If the review accepts the lift bound and
the sign test, the sweep's "certified" can be restored with this scope.
