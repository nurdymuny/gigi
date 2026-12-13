# Both finite adjacent gaps at the physical sector-4 handoff

Frozen 13 December 2026 after fast-forwarding the research branch to
43b967ee698302bd320fbcc1da071a6e7cdec2f2, before code or a scored run.
The pulled GAP result covers the half-turn-even pair only and
$0<|e|\le 3\times10^{-4}$. This is a separate fixed-amplitude certificate.

## Fixed case

Use the same physical (gauge-orthogonal) reduced SU(2) sector $j=4$,
Berger stretch $t=3$, middle transverse coefficient $y=3/2$ and split
$e=1/200$. Pin the unsplit root bracket
$[a,b]=[-1001332/2848089,-748955/2130253]$. Use the certified detuning
shift coefficient $[s_-,s_+]=[0.132669753756,0.132669753760]$
from CROSSING-RESULTS (receipt Q3); the single x-domain is
$X=[a+e^2s_-,b+e^2s_+]$. This states the scope, not where a true
finite-split minimum occurs. Keep x and the unsplit root independent when
enclosing their difference. Use one uniform relative spectral box
$M=[-1/100000,1/50000]$ for $\mu=\lambda-\lambda_H(x)$.
All interval calculations use the one x-slab and, for remainder and
inverse bounds, the whole M. No subdivision, probing a grid, or
minimization. No changes to earlier work or publication.

Pin prior model, arithmetic, symmetry generator and receipt identities:

| File in the prior certificate directory | SHA-256 |
| --- | --- |
| model.py | 64b722f83ead7c378096d70fe8e190d9cedb234ce1edf58264194c7f9cda4372 |
| coupling.py | df3ee00771e5dffb92ee7aca6191e1d355acf78f3bbca73495c55b6a46e60765 |
| run_certificate.py | db5f1d1909d6a2ba9eba95bec81fa944e2070f1190b55f11cb8c7e0be6a20da8 |
| crossing_check.py | 49d145215c1dc2140c0ac8b61d4a58ee7ac9e1596d6d6ce119c6061de5489e33 |
| crossing-receipt.json | 035ae65f578013b9e8acae077da8ae24b8a9a69c0559ddb5d96f2f5e4638f674 |
| certificate-final.json | 2c965a547ef303087747a07cfbb6df8daa41c9f2868f68a433b153ce039a6475 |

## Reduction

Use the exact bordered pencil $B_0(x)+eB_1(x)+e^2B_2(x)-\mu D$
with field mass $D=\operatorname{diag}(I,0)$. Verify the half-turn
$S$ and charge-parity sign $J=(-1)^q$: commuting unitary involutions
commuting with the pencil and $D$. Build all four joint eigenspaces
exactly. The physical gauge map must have full column rank. On a
Hermitian bordered block, its negative inertia equals the negative
inertia of the shifted physical compression plus its gauge dimension.
This is a congruence: in slice and gauge-normal coordinates the
normal/multiplier pair contributes equal positive and negative counts.

For even charge parity, the half-turn-even cluster uses the twist and
the field-normalized charge-zero chart rival; the half-turn-odd cluster
uses the other twist. Both remaining joint blocks have no cluster.
Use the first verified principal chart returned for the even q=0 block.
Complement coordinates are all except twist and that pivot, so the
unperturbed cluster-to-complement block vanishes exactly by the chart
equations and charge. Verify the cluster field mass is the identity
by charge, normalization, and the field/gauge split of the bases.
The physical subspace changes with the perturbation: retain $G_1$.

Let $R_A,R_B$ be complement coordinates of charge classes
$0\bmod 4,2\bmod 4$ respectively. The exact charge structure makes
$B_1$ off-diagonal and $B_0,B_2,D$ block diagonal in these classes.
Use $C=eB_{1,AB}$, $A=B_{AA}-\mu D_{AA}$,
$L=B_{BB}-\mu D_{BB}$, and $K=B_{0,BB}^{-1}$ on the complement,
where $B=B_0+eB_1+e^2B_2$. Cluster columns to the complement are
$U=e^2B_{2,A Z}-\mu D_{AZ}$ and $V=eB_{1,B Z}$.
Eliminate $R_A$ then $R_B$, with $N=L-C^*A^{-1}C$, $T=C^*A^{-1}U$.
For the main matrix
$P=Z^*B_0Z+e^2 Z^*B_2Z-V^*KV$,
the exact Schur complement is $P-\mu I+E$. Enclose $E$ in a
cancellation-preserving form:

    -U* A^-1 U + V* K (N - B0_BB) N^-1 V
    + V* N^-1 T + T* N^-1 V - T* N^-1 T

Evaluate $N-B_{0,BB}$ as $e^2B_{2,BB}-\mu D_{BB}-C^*A^{-1}C$,
not by subtracting widened matrices. Record the outward infinity norm
of $E$ on X times M (bounds the operator norm since $E$ is Hermitian).
Prove all complement inertias on the full box: a midpoint basis is
allowed only as a candidate for an exact dyadic congruence, verified
invertible by a contraction bound, then strict interval diagonal
dominance proves inertia by scaling off-diagonal entries to zero.
It is not an eigensolver certificate by itself.

## Gates, in order

1. Initial red on missing implementation. Planted controls: half-turn
   plus charge-parity split and completeness; cancellation-preserving
   Schur remainder against an exact rational direct Schur oracle with
   nonzero cross terms; verified positive/negative inertia and refusal
   with ambiguous sign; Weyl gap isolation and refusal for a hidden
   lower mode. Remove the cross response and the lower-mode inventory
   check in memory, one at a time: designated tests must fail, and the
   restored implementation must pass.
2. Verify source hashes, exact symmetry/mass/charge structure and four
   complete reducing blocks, gauge rank, and the moving rival chart on
   X. Use 160-bit outward FLINT balls with contraction-verified solves.
   Record $X$, the shift interval, and the signed diagonal detuning
   $P_{+,rr}-P_{+,tt}$; require its absolute value below $10^{-8}$.
3. Verify all complement inertias, including both odd-charge blocks,
   and require their total negative count to equal the gauge dimension
   (no lower physical mode at the bottom of M). Require the two cluster
   remainder bounds each below $2\times10^{-7}$. Record all contraction
   and inertia evidence; no silent substitution of a frozen gauge slice.
4. Bound the two ordered eigenvalues of $P_+$ and the one of $P_-$
   analytically with interval arithmetic. Enlarge each by its uniform
   remainder bound (strict checking margins are allowed only by
   outward rounding or a fixed padding of $10^{-15}$). At either
   endpoint Weyl gives the corresponding negative counts of the
   Schur complement. Require disjoint brackets, all inside M, in
   half-turn order $(+,-,+)$, so the full physical operator has these
   as its lowest three eigenvalues. Certify both successive gaps by
   endpoint subtraction (at the same x, $\lambda_H(x)$ cancels);
   each lower bound must exceed $3.5\times10^{-6}$ and each interval
   width must be below $9\times10^{-7}$.

Record one run with exact dyadic and outward decimal endpoints. If a
scientific gate refuses, preserve the result; do not change the slab,
precision, amplitude, or thresholds. No claim outside X, for another
amplitude or sector, about the minimizing detuning, or about an
interacting/quantum gap. No publishing, push, or manuscript changes.
