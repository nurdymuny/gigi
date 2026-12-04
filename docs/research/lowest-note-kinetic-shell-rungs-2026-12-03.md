# The Lowest Note: which modes belong in the room before the shell argument starts?

**3 December 2026.** Exact flat-background comparison; conditional heat-shell lemma; bounded
numerical check of the magnetic blocks at the sourced control. No kinetic result, new grid, or
shell induction is claimed.

## 1. The bottom is not fast by geometry

Use Yang–Mills spectral units \(\Omega=\sqrt{\mu}\); the reduced linear frequencies in the note
are \(\omega=\Omega/2\). At the origin the physical slow carriers are singlet two-quantum
levels, not single colored oscillator quanta. Do not compare the latter to a physical gap.

Write \(u(x)=x\in SU(2)\), \(A_{\mathrm{MC}}=u^{-1}du\), using the same left-invariant
orthonormal coframe at both vacua. The pointwise isometry \(\operatorname{Ad}_u\) intertwines
\(d_{A_{\mathrm{MC}}}\) and \(d\), and hence the transverse Hessians and their slices. A
homogeneous adjoint-valued form becomes a spin-1 matrix coefficient, so it lands in \(j=2\)
at zero. Its color index is contracted with the left spin-1 index and its three right-index
coefficients remain free. This picks one invariant copy of the vacuum right-index block.
The six positive homogeneous slice levels at winding one therefore occur in the zero-vacuum
\(j=2\) right block; in the stored \(j=2\) vacuum block each has the extra color factor of
three, separate from the left multiplicity. The match at \(4\omega_C^2\) is exact gauge
transport, not a fit. This does not transport the sourced control. See the winding-one
normal modes in [Six Shapes v2](https://doi.org/10.5281/zenodo.24799417).

There is also an exact obstruction to a large separation. At zero take the circular
coframe weight \(+1\) about axis 1 times the right spin-\(j/2\) highest weight about that
axis. Total weight \(1+j/2\) cannot appear in the scalar gauge-parameter representation,
so this vector is transverse. The transverse ladder terms of the vacuum curl annihilate
the highest-weight product. The axial derivative contributes \(-j/\sqrt t\) and the
coframe term \(-2/\sqrt t\). The Hessian eigenvalue is \((j+2)^2/t\), so \(9/t\) occurs
in \(j=1\) without a scan. For \(t\ge1\) the smallest homogeneous normal frequency is
\(2/\sqrt t\). Together with \(j=2\) this gives
\[
\frac{\inf_{j\ge1}\Omega_j}{2/\sqrt t}
\le \min\left\{\frac32,\frac{\sqrt{t(t+8)}-t}{2}\right\}.
\]
Equality would require excluding all other branches, and is not needed for the obstruction.
The retained quantum block is chosen by charge, matrix elements, and detuning from the
target physical states, not by the normal-frequency bound alone.

## 2. Sourced control: two small denominators, not one

The replay covered 234 blocks: all nine points at each of \(t=1,3\), \(0\le j\le12\).
The largest eigenvalue difference divided by \(\max(1,|\mu|)\) was \(4.17\,10^{-14}\).
The flat \(j=2\) gauge comparison reproduced the whole six-level multiset for
\(t=1,1.5,3,6,12\).

At the saved \(t=3,s=1.15\) field, use unsourced fast frequencies and sourced slow frequencies
\(2.180214046\) (Helike) and \(2.213313199\) (breathing), in the same units. This is a detuning
diagnostic for the declared prescription, not the spectrum of a matched Hamiltonian.

| Lowest fast cluster | Axial weights per quantum | Twice its frequency | Detuning above Helike / breathing | Static magnetic derivative |
|---|---|---:|---:|---|
| \(j=4,\ \mu=1.2843798453\) | \(0\) | \(2.266609667\) | \(0.086396/0.053296\) | Breathing diagonal \(2.67261038\); Helike diagonal zero by charge |
| \(j=2,\ \mu=1.2923947412\) | \(-1,+1\) | \(2.273670813\) | \(0.093457/0.060358\) | Helike off-diagonal magnitude \(0.41571694\); breathing off-diagonal zero by charge |

Derivatives are in the saved \(M\)-directions, not normalized \(q\) derivatives. They use
three central differences of \(P_AH_AP_A\) compressed to the center eigenspace, so the test
includes the moving slice in the static operator. It does not include the dynamical
moving-frame, measure, or Gauss-law terms.

Two equal sector labels can contract to a left singlet. In spin \((j/2)\otimes(j/2)\) the
singlet has exchange sign \((-1)^j\); both rows here have even \(j\) and are not ruled out
by Bose symmetry. The lowest \(j=4\) pair is neutral and cannot absorb charge 2.
The \(j=2\) doublet can supply a neutral opposite-charge pair or charge \(\pm2\) like-charge
pairs. Keep both candidate clusters until the full matrix elements are checked.

## 3. Rung 1: the smooth-shell implication and the missing operator identification

For a positive Laplace-type \(L(a)\) on a closed three-manifold, the heat trace has
powers \(\tau^{n-3/2}\). Removing zero modes, the weighted trace
\(F_a(\epsilon)=\frac12\operatorname{Tr}\sqrt{L}\,\exp(-\epsilon L)\) has Mellin
integrand \(\frac12\Gamma(z)\zeta_L(z-\frac12)\epsilon^{-z}\).
The two leading poles at \(z=2,1\) are simple. At \(z=0,-1,\ldots\), shifted
zeta poles can meet gamma poles and give logarithms. In particular,
\[
 F_a(\epsilon)=A_2(a)\epsilon^{-2}+A_1(a)\epsilon^{-1}
 +B(a)\log(1/\epsilon)+A_0(a)+O(\epsilon(1+|\log\epsilon|)).
\]
Finite deletion of fixed low levels adds only analytic terms. To apply the formula
to curvatures, require a \(C^2\) background remainder in the directions tested,
not just a pointwise trace expansion. See [Vassilevich, §2](https://arxiv.org/abs/hep-th/0306138).
With \(a_{2n}\) defined as the coefficient of \(\tau^{n-3/2}\) in the heat trace,
the residues give \(B=a_4/(2\Gamma(-1/2))\) and coefficient
\(-a_6/(2\Gamma(-3/2))\) for \(\epsilon\log(1/\epsilon)\).
This identifies the first heat coefficient to compute once the projected
operator is justified.

Take \(\epsilon_m=\epsilon_0 4^{-m}\). If the curvatures of \(A_2,A_1\) vanish or
are matched and subtracted, the smooth octave
\(\partial_v^2[F(\epsilon_{m+1})-F(\epsilon_m)]\) minus
\((\partial_v^2 B)\log 4\) is \(O((1+m)4^{-m})\). This does **not** apply to sharp
bins. The actual \(P_AH_AP_A\) is projected using a nonlocal, field-dependent
projection. At a critical field \(H_AD_A=0\), so adding \(D_AD_A^*\) and
subtracting the longitudinal trace is a local-operator route on that field.
One cannot differentiate an on-shell identity in arbitrary slow directions
to obtain the off-shell curvature. Justify the projected expansion or a
transverse/longitudinal completion with the same \(C^2\) remainder, and identify
the cancelled lower coefficients, before closing this rung for the paper's slice.

## 4. Rung 2: derive the kinetic term, do not fit it

For a fixed harmonic fast frame, write the interaction as \(gq_u O_u\), with
\(O_u=y^{\mathsf T}K'_u y/2\) and \(K'_u\) defined in consistent Hamiltonian units
after factoring out \(g\). In a real oscillator basis the unordered normalized
pair \(a\le b\) has matrix element
\(K'_{u,ab}/(2\sqrt{\Omega_a\Omega_b}\sqrt{1+\delta_{ab}})\). This tests pair
counting, not the full vertex. For the real symmetric response,
\[
\chi_{uv}(z)=\sum_\alpha
\frac{2\Delta_\alpha\,\operatorname{Re}[
 \langle0|O_u|\alpha\rangle\langle\alpha|O_v|0\rangle]}
 {\Delta_\alpha^2-z^2},\qquad \Delta_\alpha=\Omega_a+\Omega_b.
\]
The static stiffness already contains \(-g^2\chi(0)\) if computed from the
zero-point energy. In that case add \(-g^2[\chi(z)-\chi(0)]\), not the full pair
sum again. Do not truncate at \(z^2\) near these thresholds. Retain the relevant
pairs and use the energy-dependent [Feshbach–Schur map](https://arxiv.org/abs/2105.02058)
for the complement.

Derive the Coulomb piece from Gauss's law in the same chart. The starting form is
\(\langle\rho,(D_A^*D_A)^+\rho\rangle/2\) if \(D_A^*E_{\rm long}=\rho\). The
stabilizer component of \(\rho\) must vanish by the singlet constraint;
the pseudoinverse does not license discarding it. Record the ordering/measure,
moving-frame and contact terms. Test an isolated oscillator and a resonant
finite block, the singlet and axial selection rules, frame covariance, and
the identical-pair factor before computing a shell sequence.

The total \(22/3\) is a one-loop normalization check once the electric and
magnetic terms are matched. The Coulomb/static-potential split \(8-2/3\)
is a diagram-by-diagram cross-check only after deriving the correspondence;
it does not automatically assign those numbers to two differently defined
Berger-chart terms. Compare [Bagan et al.](https://arxiv.org/abs/hep-th/9809025).
Use a separate finite matching condition for the speed/counterterm normalization
\(c_0\). Keep the physical \(s=1\) vacuum separate from the sourced benchmark.

## 5. Rungs 3 and 4: an induction hypothesis to test

Fix a dimensionless target window \(I\) in units of \(1/R\), a bottom block
containing the relevant pairs, and the gauge identifications between retained
spaces. Write \(A_m=P_mh_mP_m,\ B_m=Q_mh_mP_m,\ D_m=Q_mh_mQ_m\), with
\(h_m=RH_m\) after a common vacuum subtraction and \(Q_m\) the complement
eliminated in the step. Prove \(D_m-z\ge d_m\mathbf{1}>0\) for \(z\in I\).
Bound \(\|(D_m-z)^{-1/2}B_m f\|\) on the retained form domain to control
the Schur correction \(-B_m^*(D_m-z)^{-1}B_m\), and
\(\|(D_m-z)^{-1}B_m f\|\) to control its energy dependence. A frozen
eigenvalue sum gives neither estimate.

**Proposed invariant:** at every step the matched effective form has the same
allowed local operators (including vacuum subtraction and electric/magnetic
normalization), all retained bottom interactions, and a controlled remainder.
The charge and gauge constraints persist. In a fixed relative form norm
the change after matching, including its energy dependence, is bounded by a
summable \(\eta_m\) uniformly in the starting cutoff. Localization/coercivity
on the large-field complement excludes extra spectrum in \(I\), or accounts
for it with a summable error; no step silently decreases the validity window
or requires a growing bottom block. The target estimate is
\(R^{-1}\sum_m\eta_m\). The one-loop potential rate is a candidate ingredient,
not an assumed full-operator rate. This is where a proof in the spirit of
[Bałaban's lattice RG](https://doi.org/10.1007/BF01215223) must do separate work.

**Next test:** freeze the two sourced pair controls above and derive the
Gauss-completed vertices. Check the full finite-block spectrum against the
frequency-dependent reduction. Plant a closer resonance for which replacing
the self-energy by a constant mass fails. Only then freeze the physical-vacuum
singlets for matching. No higher-cutoff sweep yet.

### Evidence and replay

- Builder: the supplied unchanged `fast_blocks.py`, hash in the receipt.
- Spectra and `deep_meta.json`: `research/m3-zero-point-20261127/` in the
  archived *Lowest Note* code-and-data package, with all input hashes recorded.
- Run: `python -B scripts/check_lowest_note_fast_blocks.py PATH_TO_FAST_BLOCKS.py PATH_TO_SPECTRA --out NEW_RECEIPT.json`.
- Saved replay: [receipt.json](../../research/lowest-note-fast-blocks-20261203/receipt.json).
