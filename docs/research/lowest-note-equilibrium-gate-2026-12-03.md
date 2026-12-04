# Lowest Note: first equilibrium-shift gate

**Scope.** Fix \(t=3,s=1.15\) and the paper couplings \(g^2=0.002,0.004\),
with \(\gamma=8g^2\). Keep the source coefficients frozen as the field moves.
No new large-sector computation. Separate the restricted one-cluster equilibrium
from a full finite-force equilibrium. Do not use either a partial force or a
bare truncated sum as the latter.

## Equations

Use the Euclidean neutral coordinates \(m=(M_{11},\sqrt2 M_{22})=(x,Y)\)
with \(M_{22}=M_{33}\). Multiply the reduced potential by \(16g^2\):
\[
 W_s(m)=\frac12\|b(m)\|^2-2(a x^2+b_sY^2),\quad
 b(m)=\binom{Y^2/2-2\sqrt t\,x}{(x-2/\sqrt t)Y},
\]
where \(a=(1-s)(t-2s), b_s=(1-s)((1-s)/t-s)\) are the fixed sources
of *Six Shapes*. This gives the stationary equation
\(\nabla W_s(m_*)+\gamma\nabla E_{0,\mathrm{fin}}(m_*)=0\).
The leading displacement is \(-\gamma(\nabla^2W_s)^{-1}\nabla E_{0,\mathrm{fin}}\),
not in general parallel to the breathing direction. The bare squared detuning
is \(D=4\mu_4-\lambda_C(\nabla^2 W_s)\); differentiate both terms.

For a slice basis \(V\) at the center, use the parallel frame derivative
\(V'=-G(G^*G)^{-1}G'^*V\) with \(G=D_M\) on the nonzero fast sectors.
Then \(K'=V^*H'V+V'^*HV+V^*HV'\).
For a positive block the cut zero-point gradient is
\((j+1)\operatorname{Tr}(K^{-1/2}K')/4\).
For the simple \(j=4\) lowest mode the derivative is
\(5\langle v_4,K'v_4\rangle/(4\sqrt{\mu_4})\).

## Acceptance

1. **Tree.** The sourced \(m_0=(2s/\sqrt t,2\sqrt2 s)\) is stationary
   to \(10^{-10}\). The lower neutral curvature agrees with the saved
   sourced \(\Omega_C^2\) to \(10^{-6}\). Dropping sources must fail.
2. **Force.** At \(j\le12\), compare the projected Hellmann--Feynman
   derivative with saved paired spectral sums for the same window and
   cutoff. Compare in the saved raw breathing direction, not the
   roundoff-corrected direction mislabeled as archival. Two centered
   steps \(h=0.05,0.1\); Richardson result within \(2\cdot10^{-3}\)
   relative with absolute floor \(10^{-6}\). Test the moving-slice term
   by removing it in the off-shell block; test the lowest \(j=4\) mode
   separately and verify its archived positive breathing derivative.
3. **One cluster only.** Solve the nonlinear stationary equation with
   \(E_{0,4}=5\sqrt{\mu_4}/2\) only. Require residual \(<10^{-8}\),
   Euclidean displacement \(<0.10\), positive neutral Hessian of the
   cluster-adjusted potential, and the isolated \(j=4\) cluster throughout
   the local displacement. Record \(4\mu_4\), the recomputed tree neutral
   curvature, and their difference. Do not count the cluster zeta curvature
   a second time in this detuning diagnostic.
4. **Archived finite projection.** Reuse the same zeta prescription at
   \(\mu R=1\), rather than a bare gradient. Replay the first and third
   archived windows \([0.003,0.02]\), \([0.004,0.03]\) with the first
   archived basis, at both breathing steps. These are replays on saved data,
   not new sector sweeps or an error enclosure. Classify which independent neutral
   directions have full paired spectra at the same sourced center. If a
   direction is missing or fails the finite-force checks, stop the full
   equilibrium and shifted deck gate, even if the toy model passes.
5. **Separate flat endpoint control.** At \(s=1\) check both sectors
   \(j=2,4\) for occupancy of \(4/t\). This is a separate fixed field,
   not evidence that the same spectral branches track to the control.
   Nonoccurrence in either purported sector falsifies the proposed
   common identification.

An absolute separation is not automatically invariant under common
rescaling. Future dressed-gap tests must use matched electric and magnetic
counterterms and a declared finite normalization; cutoff repeatability of
the difference is a test, not a consequence of the universal logarithm
alone. No all-channel or beyond-Gaussian calculation in this gate.
