# One wider detuning slab, both physical sector-four gaps

Frozen 13 December 2026 before implementation, planted tests or assembly for
this run. Use the same finite split $e=1/200$, $t=3$, $j=4$, and the same
half-turn and charge-parity blocks as the pinned-point finite-gap certificate.

## Domain and inputs

With the bracket $[a,b]=[-1001332/2848089,-748955/2130253]$ for the unsplit
physical tie and $[s_-,s_+]=[0.132669753756,0.132669753760]$ for its
leading detuning shift coefficient, freeze the exact rational center
$x_c=(a+b)/2+e^2(s_-+s_+)/2$. Evaluate a **single** slab
$X=[x_c-10^{-6},x_c+10^{-6}]$ and a relative spectral box
$M=[-3\,10^{-5},4\,10^{-5}]$, with $\mu=\lambda-\lambda_H(x)$.
The center is not a fitted finite-e minimizer. Use $h=x-x_c$ as the interval
variable. No subdivision, sweep, parameter optimization or endpoint search.

| Pinned input | SHA-256 |
| --- | --- |
| Prior finite-gap finite_gaps.py | ab84a79ea089e4236afa8e493fe82059bccd8ee71391a8e4814838581c313e49 |
| Prior finite-gap run_finite_gaps.py | 9808d55dd31815f66d8694f065a4242c5bdb833bb182df8cb11e149f39bcc4bb |
| Prior finite-gap receipt.json | 09af27c99a4993f5bfa616389e751c9007852892d162dbf283a01a70fe7970d4 |
| Transverse model.py | 64b722f83ead7c378096d70fe8e190d9cedb234ce1edf58264194c7f9cda4372 |
| Transverse coupling.py | df3ee00771e5dffb92ee7aca6191e1d355acf78f3bbca73495c55b6a46e60765 |
| Transverse run_certificate.py | db5f1d1909d6a2ba9eba95bec81fa944e2070f1190b55f11cb8c7e0be6a20da8 |
| Transverse crossing_check.py | 49d145215c1dc2140c0ac8b61d4a58ee7ac9e1596d6d6ce119c6061de5489e33 |
| Transverse crossing-receipt.json | 035ae65f578013b9e8acae077da8ae24b8a9a69c0559ddb5d96f2f5e4638f674 |
| Transverse certificate-final.json | 2c965a547ef303087747a07cfbb6df8daa41c9f2868f68a433b153ce039a6475 |

The pinned-point controlled result is provenance, not the input
for widening the numerical enclosures.

## Method

Use exact coefficients of $B_0(x)+eB_1(x)+e^2B_2(x)-\mu D$ and
160-bit outward FLINT balls. Retain the full gauge border. Verify the four
joint reducing blocks and field mass as before. In the charge-even,
half-turn-even block choose the same first verifiable charge-zero
minor chart, but take its field-normalized rival vector **once at $x_c$**.
Take the same two twist parity lines. These fixed frame columns $Z$ are
not asserted to be eigenvectors or gauge-orthogonal at displaced $x$.
The complementary frame $R$ is the coordinate basis excluding the
twist and, where present, the chart pivot. The change of basis is
invertible by the nonzero pivot. The chart equations give
$R^* B_0(x_c)Z=0$ exactly; its off-center term must be retained.

Use exact centered polynomial coefficients
$B_0(x_c+h)=M_0+hM_1+h^2M_2$. Enclose $Z^*B_0Z$ with the
coefficient contractions performed before interval multiplication by
$h,h^2$. In the even-charge blocks, the two complementary classes are
$A$ (charge $0\bmod4$) and $B$ (charge $2\bmod4$). Use
$U=(hM_{1,AZ}+h^2M_{2,AZ})+e^2 B_{2,AZ}-\mu D_{AZ}$ and
$V=eB_{1,BZ}$, where each Z-subscript means contraction with $Z$.
At the center the omitted constant in U vanishes by construction,
not as a numerical approximation. The mass on Z is the identity.

Use the prior structured Schur remainder with this U. Its model is
$P=Z^*B_0Z+e^2 Z^*B_2Z-V^* B_{0,BB}^{-1}V$. Keep the
moving gauge constraint via $B_1$ and all $D$ blocks in the pencil.
Prove physical count via interval inertia of **all four** complements
and the verified full gauge rank, on the whole slab and spectral box.

Compare energies at the **same** $x$. Write $t,r,k$ for the two diagonal
entries and off-diagonal entry of the even two-by-two model and
$o$ for the odd scalar model. With $d=r-t$ and $c=t-o$, the
two model gaps adjacent to the odd mode are

    sqrt((d/2)^2 + |k|^2) - d/2 - c
    sqrt((d/2)^2 + |k|^2) + d/2 + c.

Enclose each using its monotonicity in signed $d$ and in $|k|$.
Enlarge by the sum of the two Schur remainder bounds and a fixed
outward padding of $10^{-15}$. Do not subtract independently computed
global level hulls for the gap bound. Use a separate coarse level hull
only to ensure the per-x Weyl windows lie strictly inside $M$.
At each fixed x, strict Weyl signs on opposite ends of each local
window and the complement negative count give the lowest three
physical eigenvalues with parities $(+,-,+)$. The windows can move with x.

## Ordered gates

1. Red on missing implementation, then planted controls: exact centered
   contraction and off-center chart response; signed detuning endpoint
   enclosure against a rational planted example; reject an unresolved gap;
   reject a hidden lower mode or a spectral-box escape. Kill the missing
   off-center response and wrong signed endpoint mutations with their
   designated tests before any real-field run. Restore and rerun green.
2. Verify the input identities, centered coefficient reconstruction,
   exact charge/parity masks, chart equations and field mass arguments.
   Require two units of detuning radius as specified above, no subdivision,
   gauge rank 15 and complement negative count 15 on the box. Verify all
   inverses and inertias with the prior checked ball methods; numerical
   candidates are not evidence until their interval tests pass.
3. Enclose $|r-t|<1.2\,10^{-5}$, $|t-o|<5\,10^{-9}$,
   $4\,10^{-6}<|k|<4.4\,10^{-6}$, and the even and odd remainder norms
   each below $10^{-7}$ on the full box. Record the signed intervals
   as well as upper bounds including the remainders.
4. Both adjacent gap lower bounds must exceed $10^{-6}$ and both upper
   bounds must be below $1.4\,10^{-5}$. The coarse cluster hull, with
   remainders and padding, must be strictly inside the fixed spectral
   box. This is a uniform finite-perturbation claim on exactly X at
   $e=1/200$, not a claim about the minimizing x or other amplitudes.

Record rational and outward decimal endpoints plus all gate evidence. If a
scientific gate refuses, keep the result; no retuning, shrinking, or
repartitioning. No engine, manuscript, deposited record, commit, push, or
publication changes.
