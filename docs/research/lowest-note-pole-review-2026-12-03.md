# The Lowest Note: what the near-null Gauss direction does to a pair

**3 December 2026.** This is a review of the fixed-field, finite one-loop
calculation at the sourced Berger control \(t=3,\ s=1.15\), not an ordering of
the dressed spectrum. The [handoff report][report] preserves the working
sequence, the failed predictions, and the staged runs. The two fields
\(M_*\) were supplied inputs; the equilibrium hold remains.

## What holds

- The common proper-time traces give a neutral-minus-Helike kinetic
  difference of \(+9.311449\) after subtracting the retained pair and contact
  terms, and \(+10.247632\) before subtracting them. The fixed square-root
  fit and the corrected raw sum both pass the original 0.02 gate. The
  centre result is not an absolute kinetic normalization.
- In \(j=2\) the spectral projection onto the near-null eigenvalue
  \(\nu\) of the scalar Gauss operator isolates \(+9.085890\) of that
  remainder difference (97.6%). This decomposition deletes the projector
  contribution **before** forming the pair square, retaining its cross term
  in the difference. Helike accounts for 99.3% of the sum of the magnitudes
  of the two near-null coefficients. The residual difference is \(+0.225559\);
  the residual mean is still free. Recentring the mean does not create a
  new pole model or turn its allocation window into a bound.
- At the centre, the retained charge-two pair's vacuum-subtracted
  squared charge is \(0.013094=3.968880-3.955786\), while the Helike quantum's
  is \(1.997667\). The \(j=2\) pair values divided by \(\nu\) stay finite
  in the sampled one-sided limit. This explicitly checks the charge applied
  before projection and uses the rank-nine side of the slice. It does not
  assert an estimate at the rank-eight point.
- The \(j=4\) neutral pair behaves differently: the saved extrapolation
  gives \(D\to 0.026224\), not the preregistered \(1\); the single-quantum
  extrapolation gives \(1.513112\), not \(2\). The failure reproduces.
  About a quarter of the generator image used by the original prediction
  lies in the gauge directions in that limit (0.492465 of norm squared 2).
  A symmetry calculation in the full pointwise space is not automatically
  a calculation in the compressed slice. This pair retains a small
  nonzero \(1/\nu\) coefficient in the tested extrapolation.
- At the two prescribed couplings the diagonal near-null pair corrections
  change the tested reduced gaps by at most \(0.0006\). With the resolved
  near-null kinetic term and the residual mean set to zero, the gaps
  are \(-0.069839,-0.090486\). The lowest Helike-channel root in those rows
  is pair-dominated, with slow derivative shares \(0.036,0.007\).
  Neither the frequency shifts nor the shares are results for the full
  interacting Hamiltonian.
- The follow-up polarized the squared-charge form on the three retained
  pairs at both prescribed fields. The largest off-diagonal entry was
  \(5.6\times10^{-15}\); the largest anomalous pair-to-vacuum contraction
  was \(3.7\times10^{-19}\). Axial charge explains the zero between the
  charge-two and neutral states. For the two neutral pairs the near-null
  generator is itself axial-neutral: it cannot change the individual
  constituent charges \((+1,-1)\) into \((0,0)\). This checks the restricted
  matrix for this term, not mixing with other fast pairs or other
  interactions.
- Static-log slopes at the centre reproduce \(0.99998\) and \(1.00061\)
  of the predicted values \(\beta K_u\). Here \(K_C=5.346428\) is the
  unsourced curvature *in the sourced breathing direction*, not the
  unsourced eigenvalue \(5.3362\). The breathing sensitivity row outside
  0.2% and the \(6.5\times 10^{-6}\) truncation diagnostic are preserved.
  These are divergent coefficients, not measurements of finite \(H_u\).

## Before evaluating another pole

1. Match the absolute kinetic and static finite parts in one specified
   prescription. The saved finite kinetic JSON has the difference, not four
   separate \(P_H,P_C,C_H,C_C\) traces. The eight static caches allow
   separate static work without rebuilding the spectra. Do not infer the
   missing finite kinetic mean from the small residual *difference*.
2. Do not apply the static \(\psi(-1/2)\) conversion to the kinetic
   coefficients by analogy. For the specific convention
   \(Z(w)=\int m^{-w}\,d\sigma(m)\) and cutoff
   \(Q(a,\epsilon m)=\Gamma(a,\epsilon m)/\Gamma(a)\), the Mellin
   multiplier is \(\Gamma(a+w)/[w\Gamma(a)]\). If
   \(X(\epsilon)=A+B\log\epsilon+o(1)\), the finite part of \(Z\) is
   \(A+B\psi(a)\), obtained by multiplying the simple pole of \(Z\)
   by that multiplier. The archived kinetic kernels have
   \(a=5/2\) for the pair proper-time integral and \(a=1/2\) for the
   contact. This explicitly gives different finite conversions under that
   Mellin convention. It does **not** choose the finite counterterm of a
   common covariant effective action. See [Mellin inversion][mellin] and
   [the digamma recurrence][digamma].
3. Keep a scale-reparametrization check separate from a convergence
   check. Exact algebraic invariance can be tested for the frozen
   one-loop equation with the source-to-coupling ratio fixed. If tree
   inputs or pair shifts are also recomputed after changing the coupling,
   account for their variation and for terms beyond one loop rather than
   requiring an unchanged number to machine precision.
4. The ratio of about 1.245 between the singular slow-pole estimate and
   the fixed-field squared-charge form still needs matching. The
   centre \(\Delta H=+1.45\) was supplied, not obtained from the new
   static run. Keep both that input and the unknown common static part
   visible. Do not extend the two-direction projection to the full neutral
   spectrum without accounting for the other neutral direction.

## Reproduction and provenance

[Research bundle][bundle]: the 46 delivered files matched the original
byte counts and SHA-256 inventory. The repository copy retains all scripts,
receipts, numerical cache files, and log content; machine-specific paths
and an environment label were made portable. SOURCE-MANIFEST.txt records
the received hashes; MANIFEST.txt records the distributed ones. The source
ZIP SHA-256 is
4c5eabcc26c8d907f37d72bb025d15cfcb603817b2a8b3dd5157557eea8ff46f.

The squared-charge scans, pair-shifted poles, near-null split and cached
static logarithms were replayed. The longer sourced-log, full kinetic
finite-part and full \(T\)-table calculations were not regenerated here.
In a degenerate cluster, compare total weights of the cluster, not the
distribution over the numerical eigenvectors.

From the repository root, run
`python -B scripts/check_lowest_note_pole_handoff.py --matrix` to refit the
saved finite part and static logarithms and check the retained-pair form.
The sector runs in the original report should use a new output path, never
overwrite the supplied receipt.

[report]: ../../research/lowest-note-pole-work-20261203/REPORT.md
[bundle]: ../../research/lowest-note-pole-work-20261203
[mellin]: https://dlmf.nist.gov/2.5
[digamma]: https://dlmf.nist.gov/5.5.E2
