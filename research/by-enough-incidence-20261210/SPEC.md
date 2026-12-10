# By Enough: incidence versus a genuine block handoff

Frozen on 2026-12-10 before this replay's tests or implementation. Local
research only. The earlier public two-by-two floating check and the published
root estimates are known controls, not blind predictions.

## Sources and budget

- Published By Enough v2, DOI `10.5281/zenodo.25068826`: sector-0 charge +/-1
  proposition and Appendix A rows; Appendix B.1 and the two-slice theorem for
  sector 4, charge 0. LaTeX ZIP SHA-256
  `1ee6dbc26740080a452f18733c063c5cb8eb3ed4dbfcb12fe3a7ab7308e67c73`;
  paper.tex SHA-256 `b7fe894f96f7743a930f352f9fa0337b5e608fa15aea3523fc318ed5ddeeb987`.
- Published v2 code/data ZIP SHA-256
  `d860f8841cbd275c9ad5e961cdb994ade0362202d35592e28beb7d7a59da2bec`.
  Stage 2 may reuse the exact block assembly in `scripts/edge_wp3_slice_iff.py`
  from that archive, but not that program's scorer, reported verdicts or
  all-sector interval run. A distinct characteristic-polynomial inertia
  calculation will score this experiment.
- One slice: t=3, y=3/2, unit gauge penalty H+GG*. Only (j,q)=(0,-1)
  and, after Stage 1 passes, (4,0); compare each to its own sector's exact
  lambda_j, not to the other sector's number. No other block, field, scan,
  production engine run, GPU, publication, or change to the original deposit.

## Decision rule

Intersect the real eigenpair incidence `(B(x)-lambda I)v=0`, `[v]`
projective, with `lambda=lambda_j(x)`. Eliminating the competitor direction
gives singularity of `M(x)=B(x)-lambda_j(x)I`, a **candidate**, not the decision.
Only the opponent block is assembled: the two permanent twist lines are not
competitors. Preserve the real field coordinate and do not discard lambda=0.

Use exact algebra for symmetry, characteristic polynomials and determinant
root isolation. The expected determinant fields on both slices are Q(sqrt(3));
use rational norm root isolation and exact signs in the actual embedding to
reject conjugate-only roots. Require squarefree norm for this replay, nonzero
polynomial, disjoint rational brackets, and nonzero endpoints. Refuse rather
than silently assigning signs when a precondition fails. No sampled grid.

On every candidate-free interval, compute the exact inertia (negative/zero/
positive counts) at one rational point. Real symmetry guarantees real
characteristic roots; on such polynomials the coefficient sign variation
counts positive roots exactly (apply to chi(z) and chi(-z), omitting zeros
and removing any z factor). Inertia is constant between determinant roots.
At a simple root exactly one mode crosses and the other signs persist; assign
one zero there and check adjacent inertias agree with this. No use of a decimal
eigenvalue to make a verdict. A floor handoff requires one side to have no
negative roots and the other to have at least one. Negative roots on both
sides imply an excited-state tie, not a floor handoff. A simple root is
required for this classification; multiple roots are outside this spec.

## Gates, in order

1. **Red and controls first.** The test file must fail on missing implementation.
   Plant a negative-to-positive ground handoff, a crossing with a persistent
   lower rival, a double-root refusal, an algebraic conjugate-only root, and
   a characteristic polynomial with an exact zero. Explicitly mutate away
   sign classification; the excited-state fixture must fail. Restore and pass.
2. **Sector 0 unlock.** Assemble the explicit two-by-two published block and
   verify the cubic `sqrt(3)^3 det(M)` independently against the appendix.
   Inspect all real cubic candidates for the smallest root, which must lie
   in `(-4.611585,-4.611584)`, the only candidate in `[-5,-4]`. Verify inertias
   `(1,0,1)` at `-4.62`, `(0,0,2)` at `-4.60`, and `(0,1,1)` at the root.
   Save the Stage 1 receipt before calling any larger-block builder. A miss
   holds Stage 2. The experiment verifies this rival, not all sector-0 blocks.
3. **Only then sector 4.** Assemble the published 9x9 charge-0 block on the
   same slice. Require exact symmetry and determinant parity with the archive's
   `edge_polynomial.srepr` specialized to the slice: `P = 3^9 det(M)`.
   Enumerate every actual real determinant root on `[-3,1]`; published
   controls imply three, bracketed by `(-.371582,-.371581)`,
   `(-.008269,-.008268)`, and `(.10,.16)`. Isolating intervals must be no wider
   than `1e-10`. Check all four adjacent interval inertias, with an independent
   exact congruence count at the same rational samples. The first root must
   be a floor loss; the negative root near -.008268 must not restore the
   block floor (published lower branch persists up to it; the post-root
   verdict is measured). Report all roots, including the positive one,
   irrespective of classification. Do not infer a sector-wide/all-sector
   result or a gauge-orthogonal or quantum result from this block.

Save source and spec hashes, exact isolating brackets, signed inertia,
mutation outcomes and rerun commands separately from the deposited evidence.
No expansion of the window or parameter family if a gate fails.
