# Lowest Note: finite low-pair acceptance gates

**Registered before implementation, 3 December 2026.** No shell sweep, no cutoff
change to the archived spectra, no continuum, H2, or physical H8 claim. This is a
sourced benchmark at \(t=3,s=1.15\). Use \(g^2=0.002,0.004\) only for the physical
setting; a planted resonance is a separate positive control.

## Inputs, symmetries, and units

Use the exact saved \(M\), directions, and sourced slow frequencies, and the first
fast cluster of each of \(j=2,4\) from the pinned Berger builder. Frequencies are
in Yang–Mills units and the canonical slow coordinate for this response is
\(q=\sqrt{\mathrm{Vol}}\,M/g\), \(\mathrm{Vol}=2\pi^2\sqrt3\). Put
\(\gamma=g^2/\mathrm{Vol}\). Compare absolute frequencies in these units; a
frequency shift in the reduced units of the narrative is half as large.

**L1 amendment after the first red control, before rerunning.** The saved
breathing direction has a component \(4.2627087\cdot10^{-8}\) along the
charge-two partner. Recover the neutral direction by the four-point average
of axial quarter turns and then normalize. This projects exactly because
the tensor weights lie in \(\{-2,-1,0,1,2\}\). Refuse a removed component
larger than \(10^{-7}\); the post-projection \(10^{-10}\) orthogonality
gate is unchanged. Record the correction. Use the same saved first
Helike frequency for both real polarizations after verifying that the
recorded doublet split is below \(2\cdot10^{-8}\); this tests polarization
independence of the responses, not the noise in two saved eigenvalues.

**Unsourced control, requested separately.** At the same \(M\), identify each
positive \(j=0\) unsourced eigencluster by its overlap with the corresponding
sourced slow direction. Require total squared overlap above 0.99. Report the
unsourced frequency and allowed pair detunings only. No unsourced frequency
enters the sourced solver, and no pole shifts or \(\kappa\) are inferred for
that comparison.

The \(j=4\) fast cluster is neutral. Include its neutral identical pair. The
\(j=2\) fast cluster has weights \(+1,-1\). Include its opposite-charge pair in
the breathing block and its like-charge pairs in the appropriate Helike sectors.
Never put the neutral \(j=4\) pair into the Helike Schur complement. One real
Helike component is sufficient for the scalar response only after checking the
orthogonal real component, which represents the other direction of the same
charge doublet. In a real branch basis the pair response of one such component
uses the sum of both complex weights; do not multiply by two again.

Normalize \(\|u\|_F=1\), verify \(D_M^* u=0\), and use two-sided differences of
\(P_MH_MP_M\) compressed to the central cluster. The restriction gives the
transported slice derivative in a frame parallel at the central point;
holding \(P_M\) fixed is a different approximation off shell.
For a common one-mode frequency \(\Omega_j\) in each cluster, write \(D_{u,j}\)
for this Hermitian derivative and set
\[
  S_{u,j}=\frac{j+1}{8\Omega_j^2}\|D_{u,j}\|_F^2,\qquad
  \Delta_j=2\Omega_j .
\]
This is the squared vacuum-to-pair matrix element of
\(y^{\mathsf T}D_{u,j}y/2\), summed over normalized singlet pair states.
The factor \(j+1\) comes from the normalized left singlet. The Frobenius trace
is the ordered form of the unordered sum including the \(1/\sqrt2\) on
identical pairs, not an additional multiplicity. With the same two clusters
one may also compute the diagonal instantaneous Coulomb metric coefficient
\[
 C_u=\frac32\sum_{j=2,4}\frac{j+1}{\Omega_j}
  \operatorname{Tr}_{j,\mathrm{cluster}}\bigl(\rho_u^* R_M\rho_u\bigr),
 \qquad R_M=(D_M^*D_M)^+,\quad \rho_u[v]=\sum_k[v_k,u_k].
\]
This trace samples *both* clusters in each slow channel; it is a contact term,
not a propagating pair. Check \(D_M\) has full scalar rank on these blocks
before using an ordinary inverse. This does not establish the full sourced
kinetic vertex or the finite Gauss-completed matching.

## A finite response with two independent solvers

For each real slow polarization \(u\), take the allowed pair list in its charge
block. The linear-response model is the positive generalized oscillator
\[
 Z=\operatorname{diag}(1-\gamma C_u,1,\dots,1),\quad
 K_{00}=\Omega_u^2+\gamma\chi_u(0),\quad K_{jj}=\Delta_j^2,\quad
 K_{0j}=\sqrt{\gamma\,2\Delta_j S_{u,j}},\quad
 \chi_u(z)=\sum_j\frac{2\Delta_jS_{u,j}}{\Delta_j^2-z^2}.
\]
Here the zero-frequency pair effect is subtracted once so the static stiffness
remains fixed. This auxiliary oscillator is an exact finite representation of
the **Gaussian pair response**, not a direct diagonalization of the full
interacting Yang–Mills Hamiltonian. Its direct oracle is the symmetric
generalized eigensolve \(K x=z^2 Z x\). The independent Schur implementation
brackets roots in \(x=z^2\) across the separate intervals bounded by the pair
poles and solves
\[
 f_u(x)=\Omega_u^2-(1-\gamma C_u)x
  -\gamma\bigl[\chi_u(\sqrt{x})-\chi_u(0)\bigr]=0 .
\]
For positive \(Z_{00}\) this is strictly decreasing off its poles, with
opposite infinities across each nonzero pole. Refuse repeated/zero-residue
poles in this limited implementation instead of silently dropping a mode.
The Lagrangian is matched at zero frequency, not at the kinetic derivative.
The counter-rotating denominator is part of \(\chi\); a forward-only pole
is not the same calculation. See [Dusson–Sigal–Stamm](https://arxiv.org/abs/2105.02058).

## Gates

| Gate | Frozen requirement |
|---|---|
| L0: known answer | A two-oscillator exact rational stiffness fixture has squared roots \(1,4\); compare all roots, not just the lowest, to \(5\cdot10^{-11}\) absolute. |
| L1: inputs and charge | Pin the builder, archive and prior receipt. Recheck \(M\), \(u\), eigenvalues, rank and transverse residual. Verify \(j=4\) weight 0 and \(j=2\) weights \(-1,1\); \(D_{H,4}\) is zero by charge, \(D_{C,4}\) diagonal nonzero, \(D_{H,2}\) off-diagonal nonzero, \(D_{C,2}\) diagonal nonzero. Test each Helike real component. |
| L2: vertices and counting | Three steps \(10^{-4},5\cdot10^{-5},2.5\cdot10^{-5}\) agree to \(10^{-6}\) absolute in cluster matrix norm. Check the registered magnetic amplitudes \(2.67261038\) and \(0.41571694\) within \(10^{-6}\). Check pair weights against explicit normalized symmetric pair counting and left-copy contraction; a duplicate or omitted identical-pair factor must fail. Coulomb metric coefficient must be nonnegative and its slow scale stated. |
| L3: parity | At both registered couplings compare every direct/Schur frequency within \(5\cdot10^{-11}\) absolute, with one per pole interval, and no omitted weakly coupled branch. Same tolerance for the two real Helike components. |
| L4: falsification | Force the tests red with a forbidden neutral pair, missing \(j=2\) breathing pair, shifted pole, omitted static subtraction, forward-only response, and missing/miscounted pair factors. The artificial resonance uses \(\Omega=2\), \(\Delta=2.001\), \(\gamma=0.002\), \(S=0.5\), \(C=0\). The constant-mass approximation matched at zero must miss the lowest true frequency by at least \(0.002\). |
| L5: finite matching | Do not report \(\kappa\) unless all contributing fast channels, all constrained/source/contact terms, a finite electric matching condition in the same scheme as the static potential, and a cutoff-stable remainder are supplied. L0–L4 pass only the low-block response. |

Record a fresh receipt only after L0–L4 pass. A failed run or stale receipt is
not evidence. The small calculation may report the retained-block pole shifts
and their sensitivity to a constant mass. It may not label their difference
as the finite matched \(\kappa\). The historical checked vacuum logarithm
\(22/3\) is recorded separately from all five low-block gates.
