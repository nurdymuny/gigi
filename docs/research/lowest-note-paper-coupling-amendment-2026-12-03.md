# Lowest Note: paper-coupling correction for L3 and L4

**Registered before rerun, 3 December 2026.** Keep the archived low-block
receipt, field, sourced slow directions, control detunings, static subtraction,
pair inventory, pair strengths, and Coulomb contacts unchanged. The earlier
receipt tested parity of the finite Gaussian model, but used the action
coupling at the same numerical value as the reduced paper coupling.

## Normalization and independent anchor

Write \(g_{\rm YM}\) for the coupling in the integrated kinetic action. A
homogeneous mode has kinetic term \(\mathrm{Vol}|\dot M|^2/(2g_{\rm YM}^2)\);
its momentum Hamiltonian is \(g_{\rm YM}^2|p_M|^2/(2\mathrm{Vol})\).
The paper defines \(M=2gq\) and \(H_{\rm red}=H_{\rm YM}/2\).
Canonical momenta then satisfy \(p_q=2g p_M\), and the reduced kinetic term is
\[
 \frac{g_{\rm YM}^2}{16\,\mathrm{Vol}\,g^2}|p_q|^2.
\]
Equating that coefficient to \(1/2\) gives \(g_{\rm YM}^2=8\,\mathrm{Vol}\,g^2\)
and hence \(\gamma=g_{\rm YM}^2/\mathrm{Vol}=8g^2\).
Check this against the independently saved static reference
\(g^2 H/\omega=0.01631198756733373\) for the Helike mode at \(g^2=0.002\).
In Yang–Mills variables \(\delta\Omega^2=\gamma H\), and
\(\delta\omega=\delta\Omega^2/(8\omega)\) to first order. Check the direct
and reduced expressions against the archived number, not against one
another alone.

## Gate changes and invariants

- **U1.** Require \(\gamma=0.016,0.032\) for paper \(g^2=0.002,0.004\)
  and unit reduced kinetic coefficient \(1/2\). Detect \(g^2/\mathrm{Vol}\)
  as a wrong scale for these labels. Preserve the earlier receipt and
  record its gamma separately as a solver-only normalization control.
- **L3.** The sourced \(t=3,s=1.15\) benchmark still compares every direct
  generalized oscillator root and every Schur root within \(5\cdot10^{-11}\).
  Require two modes for either real Helike component and three for breathing.
  Compare both real Helike components and include the harmonic limit as an
  uncoupled reference. Keep the unsourced frequencies as a detuning control only.
- **L4.** At both corrected couplings require the parity gate to reject a
  wrong coupling scale, omitted static subtraction, forward-only denominator,
  shifted pair pole, dropped \(j=2\) breathing pair, and wrong identical-pair
  weight. Keep the original planted resonance gate.
- **Interpretation.** Report the direct lowest eigenvector weights in
  mass-normalized oscillator coordinates \(Z^{1/2}v\), and the raw \(j=4\)
  off-diagonal entry compared to the *bare* squared-frequency detuning.
  These are diagnostics of mixing in this model, not particle probabilities
  in the full interacting theory.
- **L5 remains held.** This calculation does not verify the full sourced
  vertex, remaining fast channels, other terms at the same order, or any
  finite matching. It cannot assign a finite matched \(\kappa\). The
  conditional undressed ordering in Statement 14 retains its original
  scope. The static threshold in Statement 29 is not a finite-coupling
  dressed ordering test in the presence of strongly mixed retained pairs.
  The exact gauge-transport identification was made at flat endpoints, not
  at this sourced, nonflat background.
