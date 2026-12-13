# Same wider detuning slab, exact symmetry cancellation

Frozen 13 December 2026 before new proof code, controls, or model scoring.
This is a new protocol, not an edit to the earlier refusal. Only the
enclosure of the second-order model offset changes. Reuse the old slab
and every numerical threshold as written, and preserve the original receipt.

Base artifacts, SHA-256, under ../by-enough-detuning-slab-20261213:

| File | SHA-256 |
| --- | --- |
| SPEC.md | ac58b2aa3f9e1abea6f7688e57470e264976010cd7e66c2705264bcc41339ce7 |
| receipt.json (REFUSED at the offset) | 09b8146b74b0dc3c2fa326f2ccdd4aef292861b07e6156cb9b01a69dfa860a6d |
| run_detuning_slab.py | 8c0b4128af8d59cbceb8efd0c25a0af33748b2fe5b45e7c7d27631c9b466c169 |
| detuning_slab.py | 0cd01a4dc9577b5f4d042d0527092a3720e6a616d9173ef6579e8ff8c38971e1 |
| test_detuning_slab.py | 3850fe6099c59180452260eb4d58080cc1a54174b914231260f0fd1679c49211 |
| verify_wide_controls.py | b240d019e48eeec8e09ee212f25cebb391488584a5dca1f8342ccb6fdb0995c1 |
| controls.json | a7daf449f0c7f95a263f73089caaec771df69644a7e5a6b5732ff2f165d61e77 |

The base spec also pins the model, half-turn, verified arithmetic, and
original finite-gap assets. The new run must check those same nine pins.

## Domain and unchanged gates

Use $j=4$, $t=3$, $y=3/2$, $e=1/200$ and exactly the base rational
$x_c$ and slab $[x_c-10^{-6},x_c+10^{-6}]$; check identity against the
archived domain. Same relative spectral box $[-3\,10^{-5},4\,10^{-5}]$,
same four charge-parity/half-turn blocks, same centered chart, same
off-center response, same structured Schur remainder, and same 160-bit
FLINT enclosures. One slab, no subdivision, sweep, or fitted recenter.

In order: all planted controls and mutations; input and exact structure
checks (including the cancellation proof below); verified inverses and
complement inertias, gauge rank and total complement negative count both 15;
even and odd remainder norms each less than $10^{-7}$;
$|r-t|<1.2\,10^{-5}$, $|t-o|<5\,10^{-9}$, and
$4\,10^{-6}<|k|<4.4\,10^{-6}$. Both adjacent lower bounds must exceed
$10^{-6}$ and both upper bounds must be below $1.4\,10^{-5}$.
Retain the same $10^{-15}$ Weyl padding and insist the coarse cluster
hull stays strictly inside the spectral box. At each x the two adjacent
gaps must be bounded at that same x. Keep refusals; do not change any gate.

## Exact offset proof, before finite scoring

Let $T$ pick the two normalized field lines at charges -4 and +4 in the
unfolded model, and $J$ pick the entire signed charge -2 and +2 complement.
Verify that the *actual* even and odd half-turn bases use one twist line
each in $T$, with their two charge-2 complements forming a complete
orthonormal basis of $J$. Verify their labels, not just the span.

Write $A=J^* B_0 J$, $W=J^*B_1 T$, and $C=T^* B_2 T$.
With exact symbolic coefficients for all x, require:

- $B_0T=0$ and $B_1T=JW$.
- $A$ preserves each signed charge and $W$ sends each twist only to the
  matching sign of charge 2. Thus $W^*A^{-1}W$ is diagonal.
- $C$ is diagonal and equal on the two signed twist lines.
- The unitary involution $S$ reverses charge. Its restrictions $S_T,S_J$
  swap the signs, $AS_J=S_JA$, and $WS_T=S_JW$. It follows that
  $W^*A^{-1}W$ commutes with $S_T$, so its signed diagonals are equal.

Thus the twist form $e^2(C-W^*A^{-1}W)$ is scalar. The half-turn parity
twist diagonals of the reduced model are equal for every x where the
inverse exists. Prove that last condition over the whole slab using
the same verified inverse in each half-turn block before using the exact
offset $c=0$ in the gap formulas. Record the independently subtracted
interval hull for comparison only, and require it to contain zero.
Do not claim equality of the full finite Schur diagonals or eigenvalues;
both Schur remainders still enter the finite adjacent gap bounds.

## Ordered development and controls

1. Freeze this file and hash it before writing test or proof code. Make
   the new planted suite red on the missing module.
2. Run all six inherited controls and their two mutations with their
   original pinned sources. New controls: an exact symbolic fixture with
   nonzero direct and virtual terms, explicit inverse and a nontrivial
   half-turn phase; refuse a cross-sign virtual path, unequal signed
   virtual response, direct twist cross-coupling, and mislabelled folded
   twist vectors. Remove signed virtual support and then virtual
   equivariance separately, in memory, and require each designated
   refusal test to fail by assertion. Restore and rerun all green.
3. Hash-gate the new controls and implementation before any actual-model
   assembly. Check the exact cancellation in that model. If it fails,
   refuse before finite scoring. Then run just the single interval with
   the inherited arithmetic and all unchanged scientific criteria.
4. Record exact and outward-decimal intervals, counts and failure stage.
   Do not change the earlier receipt, manuscript, branch tip, or Zenodo.
   Keep local only; no push or publishing.
