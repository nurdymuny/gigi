# Route B, M2 and M3: the Whitney–Wilson scheme at the sphaleron (results)

Bee Rosa Davis · 16 December 2026 · Results of milestones M2 and M3 of the
[route-B registration](lattice-routeB-registration-2026-12-15.md), under its amendment 1: the canonical twist, the two
variants, the gauge slice and the certification plan, all fixed before any s = ½ spectrum.

**Receipts** (in `research/lattice-bridge-20261214/`):
- `routeB_m2.py` (the operators and their checks, `routeB_m2_checks_level1.log`);
- `routeB_m2_blocks.py` (floating point, three schemes);
- `routeB_m2_cert.py` and `routeB_m2_cert_supplement.py` (certified counts and enclosures);
- `routeB_m2_naming.py`;
- `routeB_flat_high.py` (an exploratory diagnostic);
- the scoring: `routeB_m2_score.py` → `routeB_m2_score.txt`.

> **Correction, 16 December (later): every certificate in this note is conditional.** A separate review of the
> reduced basis (`research/lattice-reduced-basis-20261216/` on `docs/lattice-bridge-paper`, registration `2b8f203d`,
> results `5c469506`) found that the sweep's basis-error bound is unjustified:
> - it treated the max-entry intertwining defect as preserved by left multiplication with an orthogonal fibre matrix,
>   which it is not;
> - its floating rank checks do not prove that the lifted columns span the exact block.
>
> Both route-B certification drivers use that bound, so these certificates stand only as conditional on it: the M2 gate,
> the line enclosures, and the Wilson supplement. Nothing indicates a wrong count, and the midpoint–radius operator bounds
> are separate and stand. The review's replacement chart closes the basis contribution on both meshes. The redo
> reassembles each pencil in that chart and rechecks every sign, at the count cutoffs and at the enclosure endpoints. The
> old margins are not reused.
>
> **Update, later on 16 December:** all three schemes (Wilson, (b), (c)) are now certified on both meshes in the
> replacement chart, with a stricter sign test. No old margin was reused, and every earlier line lies inside its new
> enclosure. See [the replacement-chart results](lattice-routeB-newchart-results-2026-12-16.md).

## In plain words

**The Whitney scheme is spectrally correct on both meshes, and that is certified.**
- In every one of the 41 symmetry blocks, its count of modes below each registered threshold equals the smooth count.
  Every rounding and input error is carried.
- Its 14 lines below 19.5 each sit in the right block, and each is named by its smooth partner.
- This is variant (b): every Hodge star is a consistent Whitney mass, including the one in the curvature term.

**It is less accurate than the Wilson scheme on these meshes.**
- On V2w its errors run from −0.0001 to +0.092, all positive except at −2. That is +0.54% to +1.13% of the line.
- Wilson's errors are 2.4 to 49 times smaller on 9 of the 10 lines. On the −2 line Whitney is the closer of the two.

**The extra error comes from the polytope, not the twist.** A flat check with no twist at all shows:
- the same positive bias, of the same size, on V2w;
- the same slow convergence of the higher modes from level 1 to V2w.

The Whitney masses are integrated on the flat tetrahedra of the inscribed polytope, which is slightly smaller than the
sphere. Level 1 is pre-asymptotic for the higher modes: their errors there come from two opposite-signed effects that
partly cancel.

**Two registered predictions failed.**
- Whitney's errors are not within a factor of 3 of Wilson's: only 3 of 10 lines on V2w are.
- The two schemes' errors do not lie on the same side of smooth on every line: 7 of 10 do on V2w.
- Both failures come from the same source: Whitney's positive bias against Wilson's small or negative errors on the
  higher lines.

**For route B.**
- On our two meshes the link holds, certified. On V2w the two schemes' certified enclosures are within 0.103 of each
  other on every line, both are within 0.093 of smooth, and the distance between them shrank on every line from level 1.
- The registered M3 claim, which was stronger, fails as stated.
- The disagreement is a finding about the Whitney scheme on the inscribed polytope. It is not a finding about Wilson,
  which is the closer of the two to smooth.
- The literature check ([B1](lattice-routeB-B1-literature-2026-12-16.md)) points to the remedy: Whitney forms with the
  sphere's own metric pulled back to each tetrahedron (Licht §8; Holst–Stern). That is my recommendation for the
  theorem's scheme. It is not yet computed or registered.

## Results

**Gates and checks.**

| item | level 1 | V2w |
|---|---|---|
| M2 gate: certified counts of variant (b) equal the smooth counts in all 41 blocks, at all nine registered σ | PASS, conditional on the old basis bound (smallest margin 928×) | PASS, conditional on the old basis bound (smallest margin 15×) |
| rigorous operator bounds ‖δM1W‖₂, ‖δH_W‖₂ (midpoint–radius arithmetic) | 1.2·10⁻¹¹, 3.8·10⁻⁸ | 1.9·10⁻¹², 2.4·10⁻⁸ |
| midpoint build vs floating build | ≤ 1.0·10⁻¹⁴ | ≤ 7.4·10⁻¹⁵ |
| naming, variant (b): every line below 19.5 named by overlap (sin θ ≤ 0.05) | all named; worst 0.0256 | all named; worst 0.0039 |
| floating counts equal the smooth counts in every block (Wilson, (a), (b)) | yes, yes, yes | yes, yes, yes |
| the Wilson lines reproduce the sweep's | to every printed digit | to every printed digit |

**The 14 lines.** Each entry is the certified enclosure's line, with its error against smooth in parentheses. Every
enclosure is certified, with half-widths at most 0.001. Mirror partners give identical lines and are merged.

| block | smooth | Wilson, level 1 | Whitney (b), level 1 | Wilson, V2w | Whitney (b), V2w | (a), V2w (floating) |
|---|---|---|---|---|---|---|
| 1⊠1 | −2 | −2.061426 (−0.0614) | −1.988798 (+0.0112) | −2.014123 (−0.0141) | −2.000087 (−0.0001) | −0.0125 |
| 2⊠2 | 1 | 1.006877 (+0.0069) | 1.057807 (+0.0578) | 1.001797 (+0.0018) | 1.011305 (+0.0113) | +0.0044 |
| 3⊠3 | 6 | 6.051396 (+0.0514) | 6.138005 (+0.1380) | 6.014123 (+0.0141) | 6.041529 (+0.0415) | +0.0318 |
| 3⊠3 | 6 | 6.058784 (+0.0588) | 6.180461 (+0.1805) | 6.015544 (+0.0155) | 6.048290 (+0.0483) | +0.0336 |
| 2⊠4s, 4s⊠2 | 7 | 7.078444 (+0.0784) | 7.196332 (+0.1963) | 7.020285 (+0.0203) | 7.049457 (+0.0495) | +0.0419 |
| 1⊠5, 5⊠1 | 10 | 10.081247 (+0.0812) | 10.237260 (+0.2373) | 10.022818 (+0.0228) | 10.065859 (+0.0659) | +0.0613 |
| 4s⊠4s | 13 | 12.942666 (−0.0573) | 13.056484 (+0.0565) | 12.996262 (−0.0037) | 13.073438 (+0.0734) | +0.0598 |
| 4s⊠4s | 13 | 12.951267 (−0.0487) | 13.100496 (+0.1005) | 12.997795 (−0.0022) | 13.080549 (+0.0805) | +0.0617 |
| 3⊠5, 5⊠3 | 14 | 13.966781 (−0.0332) | 14.117995 (+0.1180) | 14.001627 (+0.0016) | 14.080004 (+0.0800) | +0.0727 |
| 2⊠6, 6⊠2 | 17 | 16.908072 (−0.0919) | 17.098602 (+0.0986) | 16.991433 (−0.0086) | 17.091972 (+0.0920) | +0.0913 |

**The Wilson pair at 13 on V2w.** Its two lines are 0.0015 apart, too close for the run's one-line enclosures. They were
enclosed separately by three certified counts (0, 1, 2) at 12.9952622, 12.9970286 and 12.9987950, with margins 3.3,
2.5 and 3.3. That places the lines in [12.995262, 12.997029] and [12.997028, 12.998795], rounded outward (`routeB_m2_cert_supplement`).

**From level 1 to V2w** (error ratios, one pair of meshes; h falls from 0.38814 to 0.18423, a factor of 2.11).

| line | Wilson | Whitney (b) | the distance between the schemes |
|---|---|---|---|
| −2 | 4.35 | sign change | 5.17 |
| 1 | 3.83 | 5.11 | 5.36 |
| 6 | 3.64 | 3.32 | 3.16 |
| 6 | 3.78 | 3.74 | 3.72 |
| 7 | 3.87 | 3.97 | 4.04 |
| 10 | 3.56 | 3.60 | 3.62 |
| 13 | 15.34 | 0.77 | 1.47 |
| 13 | 22.10 | 1.25 | 1.80 |
| 14 | sign change | 1.47 | 1.93 |
| 17 | 10.73 | 1.07 | 1.90 |

On the six lowest lines both schemes improve 3.3 to 5.1 times, about h². On the higher lines Whitney stalls; the next
section shows why.

## Why the higher Whitney lines stall: the flat check (exploratory, not registered)

The flat problem has no twist and no curvature term (`routeB_flat_high`). Smooth clusters are 4, 9, 16 and 25, with
multiplicities 6, 16, 30 and 48. Errors of the cluster means:

| cluster | Whitney, level 1 | Whitney, V2w | DEC (Wilson), level 1 | DEC (Wilson), V2w |
|---|---|---|---|---|
| 4 | +0.11191 | +0.02590 | +0.07314 | +0.01755 |
| 9 | +0.14952 | +0.05285 | +0.07485 | +0.02097 |
| 16 | +0.00732 | +0.08009 | −0.09423 | −0.00953 |
| 25 | −0.52417 | +0.09622 | −0.62117 | −0.11216 |

**Without any twist, the Whitney scheme shows the same pattern.**
- On V2w the errors are all positive and roughly proportional to the line: +0.65%, +0.59%, +0.50%, +0.38%.
- On level 1 the cluster at 16 sits near a sign change and the one at 25 is still negative.
- On V2w, the s = ½ Whitney errors are of similar size: +0.54% to +0.80% on the lines from 6 to 17, and +1.13% at 1.

So the stall at s = ½ is the untwisted scheme's pre-asymptotic behaviour on the inscribed polytope, not the twist.

**The DEC version converges cleanly on the same clusters** (ratios 9.88 and 5.54 at 16 and 25).

## Predictions, scored

| registered | outcome |
|---|---|
| M2: S1 counts equal the smooth counts on both meshes | **met**, conditional on the old basis bound (see the correction) |
| M2: Whitney errors within a factor of 3 of the Wilson errors, either sign | **failed**: it holds on 6 of 10 lines on level 1 and 3 of 10 on V2w |
| M3: on each line, Wilson and Whitney differ by less than the larger of their two errors against smooth | **failed**: it holds on 5 of 10 lines on level 1 and 7 of 10 on V2w |
| B2 overall: the Whitney lines approach smooth | met on both meshes; the rate is h² on the six lowest lines, and the higher lines are pre-asymptotic on level 1 |

**How M3 is decided.** For real numbers, M3's inequality holds exactly when both errors are nonzero and of the same
sign. So each verdict comes from the sides of the two certified enclosures, and none is left undecided.
- On V2w it fails on the lines at 13 (twice) and 17, where Wilson's errors are small and negative and Whitney's are about
  +0.08.
- On level 1 it fails on −2, 13 (twice), 14 and 17.

## Variant (a), the diagnostic

Variant (a) keeps Wilson's curvature coupling and uses the Whitney curl·curl and mass.
- **On the two lowest lines it lies between the two schemes**: −0.0125 and +0.0044 on V2w.
- **On the higher lines it is close to (b).**

So the curvature quadrature matters mostly for the low modes, and the polytope-integrated masses dominate the high ones.

**The two curvature quadratures agree.** Compare C_W against Wilson's remainder R on variant (b)'s lowest mode in each
block (`routeB_m2_blocks_level{1,2w}.json`):
- **Level 1:** ratios 0.94 to 1.24, differences at most 0.060. For the −2 mode, −2.034 against −2.087.
- **V2w:** ratios 0.987 to 1.052, differences at most 0.0135.

The largest ratios come where the coupling itself is small.

## Disclosures

1. **The twist.** The registration left the twist unspecified. Amendment 1 fixed it before any spectrum, after a
   label-based first version failed the equivariance check. That first version was never used for a spectrum.
2. **Line enclosures.** The run's one-line enclosures use an adaptive half-width: the smallest of 10⁻⁶, 10⁻⁵, 10⁻⁴,
   10⁻³ that certifies, kept below a third of the gap to the next line.
   - On V2w the Wilson pair at 13 could not be enclosed that way.
   - The supplement enclosed the two lines separately by three counts.
   - The scorer uses only certified enclosures. Its first version took the run's enclosures without checking the flag,
     and judged M3 by a coarser interval test that left one line undecided. Both were fixed before this note.
3. **The flat check is exploratory.** It was run after the s = ½ results, to explain them. It was not registered.
4. **Naming is floating point.** Only the counts and the enclosures are certified.
5. **The background.** All of this is at the prescribed field, the restricted midpoint, as in the sweep.

## What it means

**For the theorem.**
- The scheme to prove things about should not be integrated on the flat polytope. Its bias is O(h²) but large on these
  meshes, and it makes the higher modes pre-asymptotic on level 1.
- The literature already handles the exact metric pulled back to each tetrahedron (Licht §8, Holst–Stern).
- My recommendation: register that variant (Whitney forms with the sphere's metric) as the theorem's scheme, and repeat
  M1–M3 for it.

**For The Lowest Note.** Nothing changes. The sweep's statements about the Wilson scheme stand, and the Wilson scheme is
the more accurate of the two on these meshes.

**What this is not.** It is not a proof of convergence, and not a rate: two meshes give one ratio per line.
