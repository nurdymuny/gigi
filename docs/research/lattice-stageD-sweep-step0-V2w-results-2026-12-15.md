# Stage D sweep, step 0: the midpoint doublet on V2w (results)

Bee Rosa Davis · 15 December 2026 · Step 0 of the [sweep registration](lattice-stageD-sweep-registration-2026-12-15.md):
the 3⊠3 midpoint doublet certified on V2w, the well-centred level-2 mesh of
[D3](lattice-D3-wellcentred-search-2026-12-15.md). The level-2 code is unchanged except for the mesh. Receipts:
`stageD_level2w.{json,log}`; the comparison is `stageD_level2w_score.py` → `stageD_level2w_score.txt`.

> **Update, 16 December 2026.** This certificate's sign test and basis distance left out some rounding. The
> [rigorous replay](lattice-stageD-step0-rigorous-replay-2026-12-16.md) closes both. It changes nothing qualitative:
> the counts, the parities and the identification all pass again. It widens the enclosures:
>
> | quantity | this note | rigorous replay |
> |---|---|---|
> | centre error | [0.0148334599, 0.0148340925] | [0.0148306139, 0.0148369386] |
> | split | [0.0014206840, 0.0014219490] | [0.0014149919, 0.0014276411] |
> | sin θ_max | ≤ 0.003064 | ≤ 0.003207 |
>
> The digits below are this note's original ones.

## In plain words

**Identification passes on V2w, so the sweep proceeds there.**
- The reduction controls pass.
- N(5) = 0 and N(7) = 2, each certified.
- One line of each mirror parity, the even one lower.
- The overlap with the transported smooth doublet is sin θ_max ≤ 0.003064.

**V2w trades one error for the other.** At least this many times smaller than level 1 (level 1's lower bound over the
mesh's upper bound):

| | V2 | V2w |
|---|---|---|
| lines | 6.0088721020, 6.0106423212 | 6.0141231180, 6.0155444345 |
| centre error c | [0.0097566492, 0.0097577739], **5.646×** | [0.0148334600, 0.0148340925], **3.714×** |
| split d | [0.0017690945, 0.0017713439], **4.170×** | [0.0014206841, 0.0014219490], **5.195×** |

V2w keeps the tie better and the energy less well. Both errors are still far below level 1's. These are two fixed
meshes, not a rate.

**One flag, reported and not gated.**
- At the prescribed field the doublet's coupling to the gauge directions is 46% of the split on V2w (6.53·10⁻⁴),
  against 14% on V2 (2.44·10⁻⁴). The gradient is smaller on V2w (0.083 against 0.136).
- On V2 the coupling did not predict the relaxation shift (level 2b), but this case is larger.
- Before any claim about the lattice's own critical point on V2w, the relaxation is measured there as it was for V2.
  The sweep itself, like squares 1 and 2, is at the prescribed field.
