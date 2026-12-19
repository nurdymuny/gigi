# A second look at V2w: two of the integrals were already exact

Bee Rosa Davis · 19 December 2026 · Route B, variant (c)

**Status.** A refinement of the quadrature argument, with standalone exploratory numerical checks and an independent replay. The polynomial identities and the ideal-rule exactness below are proved; the numerical checks concern the isolated rule, selected entries on synthetic cells and, in an exploratory binary64 comparison, every local block on level 0 and level 1 (Section 5.4). The full finite-precision assembly and its convergence are still open. No new spectrum or V2w assembly was run. The original certificates are unchanged.

**Source pin:** `ff87d8e484c922050f43a896e669f83d010c9db4`. The [quadrature prototype and its original receipts](../../research/routeB-quadrature-20261219/README.md) accompany this note.

## In plain words

I gave V2w a second look. The geometry check was finished, and I had a convergence theorem for the Hessian on the gauge slice under the stated geometric and quadrature conditions. What bothered me was a number near the end of the proof: about $10^{-15}$.

That is a small number. But I was asking a question about what happens when the cells become arbitrarily small. My bound had a term that shrank with the cells and a term that did not. I cannot make that second term go away by pointing out how small it is.

So I went back to what the computer was actually integrating. A tetrahedron in the construction is flat, but I read its geometry on the three-sphere by projecting it radially. That projection changes lengths, areas and volumes. In the code, all three of the local scalar blocks are integrated using the same 1,536-point rule. I wanted to know whether they all really needed to be treated the same way.

They do not. The expression that looked rational in the metric cancels in two of the blocks. What survives is a polynomial. The mathematical quadrature rule I was already using integrates both of those polynomials **exactly**. The third block, the one-form mass, remains rational; its existing sixth-order local relative quadrature estimate also follows rather directly from the geometry.

This is a win for a very particular reason. I do not have to change the field, the Wilson transports, the Whitney spaces, the midpoint lift or the ideal scheme to remove the truncation error in those two integrals. There is still arithmetic to account for, and a difference between the ideal discrete energy and the continuous Hessian. I have only separated two errors that I had previously bounded together.

## 1. Where V2w stood before this check

The [exact seed certificate](lattice-routeB-V2w-seed-certificate-2026-12-17.md) at `ff87d8e4`, registered at `69f099e5`, covers the following specific complex:

| Item | Certified seed |
| --- | ---: |
| Vertices | 13,680 |
| Edges | 97,680 |
| Faces | 168,000 |
| Tetrahedra | 84,000 |
| Positive cone determinants | 84,000 / 84,000 |
| Orientation conflicts | 0 |
| Minimum absolute determinant, lower bound | $9.491\times10^{-4}$ |
| Spherical volume-sum estimate, upper bound | 19.8225923030 |

The last number is the certified upper bound on $S$ in Proposition 7.2 of *When the Lattice Earns the Spectrum*. It is below $4\pi^2$, whose certified lower bound in the receipt is 39.4784176043. It is not a measurement of the exact volume $2\pi^2$ of the unit three-sphere.

The tetrahedron-list SHA-256 is `b4f8d3184e04c0b6c19fd28e674883e8dfd3361ed0ac89084e752060e4102224`. The vertex-recipe SHA-256 is `d4769c56c1ab37809f99eb009125b4da42d255c73d6f9e5222df8c1d07c5e59f`. These fingerprints identify this exact seed, not the earlier unrecorded list behind W0a or the original spectral receipts. Equal counts are not identity.

In the [refinement proof](lattice-routeB-H6-refinement-2026-12-17.md), I use conforming edgewise subdivision with globally consistent vertex order and radial normalization, keeping the connectivity. The [assembly proof](lattice-routeB-assembly-2026-12-17.md), Theorem B, gives eigenvalue convergence with multiplicity, eventually exact counts in bounded spectral windows with nonspectral endpoints, and convergence of the lifted eigenspaces in the $L^2$ gap, under its hypotheses at $s=1/2$. It does not require a finite-mesh cluster to retain the continuum's exact tie. I am still not claiming a spectral rate.

The midpoint consistency proof [Proposition 6](lattice-routeB-L1-midpoint-consistency-2026-12-17.md) was deliberately conservative about quadrature. With $h=\max_K h_K$ and constants uniform on the assumed shape-regular family, the relative quadrature estimates are

$$
\delta_m(h)\le C_m(h^6+\eta),\qquad
\delta_a(h)\le C_a(h^5+\eta),\qquad \eta\le1.03\times10^{-15}.
$$

Here $\eta$ bounds low-degree relative monomial errors of the pinned binary64 rule. The global relative block bounds carry additional shape constants. The existing estimate does not establish the vanishing-defect hypothesis (Q') for that fixed rule, because $h^5+\eta$ tends to $\eta$, not zero. It does **not** prove that the binary64 scheme cannot converge. The theorem for the ideal rule and its hypotheses remain intact.

## 2. The rule I am keeping

The pinned implementation is `research/lattice-bridge-20261214/routeB_m2c.py`, particularly `symmetric_rule`, `forms_at`, `metric_masses` and `build_c`. It uses four-point Gauss--Jacobi rules with weights $(1-u)^2$ and $(1-v)$, a four-point Gauss--Legendre rule in $w$, and averages over the 24 vertex orders. That is $4^3\cdot24=1,536$ weighted entries (with multiplicity).

On the reference tetrahedron use barycentric coordinates

$$
\lambda_0=(1-u)(1-v)(1-w),\quad \lambda_1=u,\quad
\lambda_2=(1-u)v,\quad \lambda_3=(1-u)(1-v)w,
\quad (u,v,w)\in[0,1]^3.
$$

The collapsed-coordinate Jacobian is $(1-u)^2(1-v)$. The reference cell has volume $1/6$. The one-dimensional moments for weight $(1-t)^a$, $a\in\{0,1,2\}$, are

$$
\int_0^1 t^j(1-t)^a\,dt=\frac{j!a!}{(j+a+1)!}.
$$

The standalone implementation constructs each monic orthogonal polynomial of degree four from these rational moments and encloses its four roots by exact rational isolation. The brackets are checked for sign changes (or an exact endpoint root), disjointness and containment in $(0,1)$; four distinct roots exhaust the degree. Integrating the Lagrange cardinal polynomials encloses the four weights, with strictly positive lower endpoints.

The degree-seven exactness is an ordinary Gaussian quadrature argument: divide a polynomial of degree at most seven by the degree-four orthogonal polynomial. The quotient has degree at most three, so the term containing the orthogonal polynomial integrates to zero and vanishes at the four nodes. The remainder is interpolated exactly. Every barycentric monomial of total degree at most seven has degree at most seven in each collapsed coordinate separately. Tensor-product integration and vertex symmetrization therefore preserve exactness. The ideal rule is positive and normalized.

For an independent check I use the Dirichlet integral, not another construction of the Gaussian nodes. In normalized reference-cell measure $d\mu=6\,d\xi$,

$$
m_\alpha=\int_{\hat K}\lambda^\alpha\,d\mu
=\frac{6\prod_{i=0}^3\alpha_i!}{(|\alpha|+3)!}.
$$

To recover ordinary reference-cell integrals I divide by six. I keep that factor explicit: the code's rule weights sum to one, not to the reference-cell volume.

## 3. The cancellation I had missed

Let the four unit vertices of a nondegenerate inscribed cell $K$ be $X_0,\ldots,X_3\in\mathbb R^4$. In its flat affine coordinates write

$$
E=[X_1-X_0,\ X_2-X_0,\ X_3-X_0],\qquad
x=X_0+E\xi,\qquad
\Gamma=E^TE,\quad r^2=x^Tx,\quad z=E^Tx.
$$

Let $d>0$ be the distance from the origin to the cell's affine plane, and $D=|\det[X_0,X_1,X_2,X_3]|$. Use $D>0$ rather than a signed volume in the metric density; orientation belongs to the forms and the incidence signs. Then

$$
r^2-z^T\Gamma^{-1}z=d^2,\qquad D^2=d^2\det\Gamma.
$$

The first identity follows by orthogonally projecting $x$ onto the span of the three edge vectors: its perpendicular component is constant over the affine plane. The second is the Gram formula for the squared cone determinant, or equivalently column subtraction followed by the orthogonal decomposition of $X_0$.

**Proposition 1 (exact metric cancellation).** For the radial projection $x\mapsto x/r$, the pulled-back metric and its volume density are

$$
G=\frac{\Gamma}{r^2}-\frac{zz^T}{r^4},\qquad
\sqrt{\det G}=\frac{D}{r^4}.
$$

*Proof.* The derivative of the radial map is $(I-xx^T/r^2)E/r$, giving the first expression. The matrix determinant lemma gives

$$
\det G=\frac{\det\Gamma}{r^6}
\left(1-\frac{z^T\Gamma^{-1}z}{r^2}\right)
=\frac{\det\Gamma\,d^2}{r^8}=\frac{D^2}{r^8}.
$$

Consequently

$$
\boxed{\frac{G}{\sqrt{\det G}}=\frac{r^2\Gamma-zz^T}{D}.}
$$

Its entries have polynomial degree at most two in the reference coordinates, because $x$ and $z$ are affine and $D,\Gamma$ are cell constants. This is an exact identity. $\square$

Let $W_p$ denote the reference Whitney one-form coefficient vector for oriented edge $p$, and $W_f$ the reference vector proxy of the Whitney two-form for oriented face $f$. Both are linear in the barycentric coordinates (affine in independent coordinates). The three scalar blocks in `metric_masses` are

$$
\begin{aligned}
(M_1)_{pq}&=\int_{\hat K} W_p^T G^{-1}W_q\sqrt{\det G}\,d\xi,\\
(M_2)_{fg}&=\int_{\hat K} W_f^T\frac{G}{\sqrt{\det G}}W_g\,d\xi,\\
I_{fpq}&=\int_{\hat K} W_f^T\frac{G}{\sqrt{\det G}}(W_p\times W_q)\,d\xi.
\end{aligned}
$$

**Corollary 1 (ideal energy-block exactness).** The $M_2$ integrand has degree at most four, and the $I$ integrand has degree at most five. Hence the existing ideal degree-seven rule integrates every entry of both blocks exactly. Direct integration of the polynomial coefficients against the Dirichlet moments gives the same ideal block, not a new discretization. Algebraic vertex coordinates and the coefficients derived from them still need to be evaluated exactly or enclosed in arithmetic.

| Local scalar block | Integrand | Ideal quadrature truncation |
| --- | --- | --- |
| $M_1$, one-form mass | Rational | Generally nonzero |
| $M_2$, two-form mass | Polynomial, degree $\le4$ | Zero |
| $I$, curvature coupling tensor | Polynomial, degree $\le5$ | Zero |

The colour/transport factors, face holonomy logarithms and the averaging over 24 orderings in `routeB_m2.py` are outside these scalar integrals, with coefficients held constant on each cell for the contractions in variant (c). This is why the assertion applies to these particular discrete kernels. I am not asserting that the exact smooth covariant Hessian on every Whitney field has a polynomial integrand, or that the Wilson holonomies equal the continuum curvature moments exactly. Those are separate consistency terms in the preceding proof. Nor does this assertion make the volume integral or the zero-form mass exact.

## 4. Why the one-form mass is different

The same metric calculation, now using Sherman--Morrison, gives the inverse-metric density

$$
\sqrt{\det G}\,G^{-1}=
\frac{D}{r^2}\left(\Gamma^{-1}+\frac{vv^T}{d^2}\right),\qquad v=\Gamma^{-1}z.
$$

The denominator does not cancel. But the unit vertices give us an especially useful expression for it:

$$
r^2=1-q(\lambda),\qquad
q(\lambda)=\sum_{i<j}\lambda_i\lambda_j|X_i-X_j|^2,
\qquad 0\le q\le\frac{3}{8}h_K^2,
$$

where $h_K$ is the flat cell diameter. The last inequality is $\sum_{i<j}\lambda_i\lambda_j=(1-\sum_i\lambda_i^2)/2\le3/8$. On the uniformly shape-regular inscribed family, $\Gamma$ is comparable to $h_K^2 I$, $D$ to $h_K^3$, and $d$ is bounded below. Also, since $X_i$ and $X_0$ have the same norm,

$$
v=\xi-\tfrac12\Gamma^{-1}\operatorname{diag}(\Gamma)
$$

is uniformly bounded on the reference cell (the diagonal here is a vector). I can therefore write each mass integrand as $(P_2+P_4)/(1-q)$, where

$$
P_2=D W_p^T\Gamma^{-1}W_q,\qquad
P_4=\frac{D}{d^2}(W_p^Tv)(W_q^Tv).
$$

The two polynomials have degrees at most two and four and uniform sup norms $O(h_K)$ and $O(h_K^3)$, respectively. For sufficiently small $h_K$, expand the denominator geometrically. The degree-seven rule integrates both $P_2(1+q+q^2)$ and $P_4(1+q)$ exactly; each has degree at most six. The omitted tails are bounded by

$$
\left|P_2\frac{q^3}{1-q}\right|=O(h_K^7),\qquad
\left|P_4\frac{q^2}{1-q}\right|=O(h_K^7).
$$

Positivity and normalization of the ideal rule bound its integral error by twice the sup norm of the remaining terms times $1/6$. Since the reference block dimension is fixed, the resulting matrix error has norm $O(h_K^7)$. The eigenvalues of the exact scalar mass block are comparable to $h_K$ uniformly under the same shape and shell assumptions. Thus the ideal $M_1$ quadrature defect relative to that scale is $O(h_K^6)$, in agreement with the earlier estimate. This is a proof, not an order fitted to the four synthetic cells below.

For the energy blocks the earlier $h^5$ and $h^6$ truncation estimates were safe but unnecessary. For the mass block there is still a genuine truncation term. Replacing the mass rule by exact rational integration would in general change the ideal mass block; I am not silently making that change. The rational series is an independent reference for the retained mass rule.

## 5. What the isolated checks actually found

### 5.1 Moment audit

The prototype encloses the ideal nodes and weights with outward-rounded dyadic intervals. It audits a reconstructed binary64 rule by converting its floats to their exact dyadic rational values and testing the weighted permutation multiset. In the ideal-rule audit it uses barycentric exponent permutation orbits, retaining their multiplicities. The moment counts are 330 monomials through degree seven, 715 through degree nine.

| Arithmetic | Maximum relative low-degree error or enclosure bound (degrees 0--7) |
| --- | ---: |
| Reconstructed binary64, exact moment error, upper bound | $3.371\times10^{-16}$ |
| 64-bit ideal-rule enclosures, upper bound | $3.279\times10^{-12}$ |
| 96-bit ideal-rule enclosures, upper bound | $7.730\times10^{-22}$ |
| 128-bit ideal-rule enclosures, upper bound | $1.800\times10^{-31}$ |

All ideal-rule moment enclosures through degree seven contain the exact references. The 64-bit interval upper bound is wider than the binary64 error: interval dependency and outward rounding widen the enclosing calculation. That is not evidence that the ideal rule is less accurate than binary64. For degrees eight and nine the maximum relative errors are about $0.007429$ and $0.01420$, and at each of those degrees at least one reference is excluded. Increasing precision does not eliminate the rule's mathematical truncation beyond its degree of exactness. This is the negative control I wanted to keep.

The binary64 baseline here reproduces the rule-construction algorithm with SciPy 1.17.0, not the exact stored node/weight bytes of the earlier environment. Its low-degree error differs from the previously recorded $1.03\times10^{-15}$ bound. I retain the original receipt as it stands.

I then checked that difference in the environment the route-B receipts were made in (Python 3.11.15, NumPy 1.26.4, SciPy 1.15.3). There the prototype's binary64 construction is byte-identical to the repository's `symmetric_rule(4)`, and its exact audit gives a largest relative error of $1.020559\times10^{-15}$ through degree seven: the recorded bound, rounded up. The $3.371\times10^{-16}$ above is SciPy 1.17.0 computing slightly different nodes. So the recorded bound is consistent with the rule the pinned code builds in that environment. That does not by itself identify the bytes used in the original runs. The check is [`replay/rule_identity.py`](../../research/routeB-quadrature-20261219/replay/rule_identity.py), with its log.

### 5.2 Selected metric entries

For this check I did not regenerate V2w. The four test tetrahedra are synthetic rational inscribed cells, with $X_0=(1,0,0,0)$ and $X_i=(b,c e_i)$ for the three coordinate unit vectors $e_i\in\mathbb R^3$, where $b=(1-t^2)/(1+t^2)$ and $c=2t/(1+t^2)$. Each vertex has exactly unit norm. The four parameters are $t=1/4,1/8,1/16,1/32$.

The reference $M_2$ and $I$ entries use exact polynomial integration. For $M_1$, with numerator $P=P_2+P_4$, the reference integrates $P\sum_{j=0}^{12}q^j$ exactly and bounds the remaining integral by

$$
\frac{\sum_\alpha |P_\alpha|}{6}\frac{\rho^{13}}{1-\rho},\qquad \rho=3h_K^2/8<1.
$$

Here $P_\alpha$ are the barycentric polynomial coefficients, and the bound follows because $|\lambda^\alpha|\le1$. A nonzero entry uses $|\text{reference midpoint}|-\text{tail bound}>0$ as a lower denominator when computing the relative error upper bound. The authoritative bounds in `metric_results.json` are exact rational values; the following decimals are rounded upwards (diameters are approximate).

| $t$ | $h_K$ | $M_1[0,0]$ relative upper bound | $M_2[0,0]$ relative upper bound | $I[0,0,1]$ relative upper bound |
| --- | ---: | ---: | ---: | ---: |
| 1/4 | 0.66551 | $1.025\times10^{-6}$ | $8.870\times10^{-36}$ | $1.162\times10^{-35}$ |
| 1/8 | 0.34811 | $1.969\times10^{-8}$ | $8.599\times10^{-36}$ | $9.932\times10^{-36}$ |
| 1/16 | 0.17609 | $3.235\times10^{-10}$ | $8.485\times10^{-36}$ | $9.143\times10^{-36}$ |
| 1/32 | 0.08830 | $5.118\times10^{-12}$ | $8.433\times10^{-36}$ | $8.773\times10^{-36}$ |

The mass-entry discrepancy falls in a manner consistent with the sixth-order quadrature estimate. The ideal energy-entry errors are zero mathematically by Corollary 1; the tiny numbers on those columns are numerical enclosure bounds about zero, not measured truncation floors. In the separately recorded binary64 computations using the original metric formulas, the selected entries have arithmetic discrepancies relative to the reference of order machine precision for $M_2$ and $I$. The reference and the original loop implementation are not a bitwise replay.

This is four cells and three entries, not a whole-matrix or a whole-mesh certificate. It is also not a test of the twisted transports, assembled Hessian or continuum eigenvalues. No rate for those objects follows from this table.

### 5.3 Validation status

The saved `tests.log` reports 10 tests passed in 7.566 seconds, covering rational moments, signed and zero-divisor interval arithmetic, the Gaussian rule and symmetry, low-degree containment with the degree-eight negative control, binary64 baseline, the metric identity at a rational point, polynomial degrees and the mass-series remainder. These are the original exploratory check results; in preparing this note I reviewed the proof, code and receipts and verified their hashes, without rerunning the tests. The interval implementation is a transparent prototype, not a production arithmetic library.

**Replay (19 December).** I then reran the prototype in a scratch copy, in the route-B environment of Section 5.1 with SymPy 1.14.0. All ten tests pass. Every exact rational field is reproduced identically: the rule enclosures at 64, 96 and 128 bits in `results.json`, and the bounds, tails and containment flags in `metric_results.json`. Only the binary64 diagnostics move with the library versions. Twenty-three of the 24 metric diagnostic values differ, as rounding noise for $M_2$ and $I$ and in their last digits for $M_1$; the moment-audit value is the one in Section 5.1. The driver, its log and the regenerated receipts are in [`replay/`](../../research/routeB-quadrature-20261219/replay/README.md). The archived files above are only read.

### 5.4 Every block on real cells (exploratory)

Section 5.2 checks three entries on four synthetic cells. As an exploratory complement I compared the pinned degree-seven rule with a degree-fifteen rule of the same construction (eight points per direction, 12,288 points). The comparison covers every entry of every local block of every cell of level 0 and level 1, using the repository's own `metric_masses`. Both computations are binary64, so this is not a certificate.

| Mesh | Cells | Longest edge | $M_1$ | $M_2$ | $I$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Level 0 | 600 | 0.6180 | $1.19\times10^{-6}$ | $6.18\times10^{-15}$ | $7.87\times10^{-15}$ |
| Level 1 | 10,800 | 0.3857 | $3.27\times10^{-8}$ | $7.24\times10^{-15}$ | $7.35\times10^{-15}$ |

Each entry is the worst difference between the two rules, relative to the largest entry of that block.

The two energy blocks agree to rounding on both meshes, as Corollary 1 requires of two rules that are both exact on them. Only the one-form mass differs, by amounts the size of truncation. The degree-fifteen rule is not exact for that rational integrand either, so the difference approximates the pinned rule's truncation rather than equalling it. Level 0 and level 1 are different constructions, so the drop between them is not a rate.

The level-0 mass difference is of the same order as W4's certified level-0 mass error, $[4.475,4.493]\times10^{-6}$. That error is measured differently: as a Loewner bound against an enclosed exact reference. The agreement in order is consistent with reading the W4 miss as truncation of the ideal rule; a registered enclosure of the split would settle it. The script and its log are [`replay/check_real_cells.py`](../../research/routeB-quadrature-20261219/replay/check_real_cells.py) and `check_real_cells.log`.

## 6. Carrying the gain into the convergence proof

The next question is not how many digits I can print. It is whether I can bound the effect of those digits on *every* field on the refined lattice. I need relative local block estimates before I can sum anything over the cells.

Use $\widetilde W_h$ for the existing midpoint lift, $w=\widetilde W_h X$, $m_K(w)=\|w\|_{L^2(K)}^2$, and $N_K(w)=\|d_A w\|_{L^2(K)}^2+m_K(w)$. On the uniform family, the fixed-size scalar blocks have natural norm scales $h_K$ for $M_1$ and $h_K^{-1}$ for $M_2$ and $I$; the mass has a uniform positive lower bound after that scaling. A sufficient set of local arithmetic budgets for selected point blocks relative to the **same ideal rule** is

$$
\begin{aligned}
\|\Delta M_{1,K}\|&\le\tau_m(h)h_K,\\
\|\Delta M_{2,K}\|&\le\tau_2(h)h_K^{-1},\\
\|\Delta I_K\|&\le\tau_I(h)h_K^{-1},\qquad
\tau_m(h),\tau_2(h),\tau_I(h)\longrightarrow0.
\end{aligned}
$$

Use the contraction norm for the curvature tensor, or a fixed-dimensional entrywise bound with its norm-conversion constant. Entrywise relative errors are an unsuitable gate because a valid entry can be zero. On fixed-size symmetric blocks, the maximum absolute row sum of an entrywise error bound suffices for an operator-norm bound. To define one realized operator, pick a shared symmetric representative after intersecting paired entry enclosures, not independent arbitrary midpoints. Keep $I_{fpq}=-I_{fqp}$ and the exact reversal convention; establish positivity by a norm bound, not by clipping eigenvalues.

The midpoint consistency lemmas supply the necessary coefficient scaling (constants uniform on the shape-regular family): $|X_K|\lesssim h_K^{-1/2}\sqrt{m_K(w)}$, $|\beta_K|\lesssim h_K^{1/2}\sqrt{N_K(w)}$ for the relevant face-curl coefficients, and $|F_K|\lesssim h_K^2$ for the face curvature coefficients. With ideal transport and curvature factors, the budgets imply

$$
|\Delta m_K(X,X)|\le C\tau_m m_K(w),\quad
|\Delta k_K(X,X)|\le C\tau_2 N_K(w),\quad
|\Delta cw_K(X,X)|\le C\tau_I m_K(w).
$$

For example, the last inequality uses $h_K^{-1}$ from $\Delta I$, $h_K^2$ from face curvature and $h_K^{-1}$ from the two edge coefficients. There is no leftover inverse power. The curl uses the face-curl coefficients, not raw edge coefficients. Summing the relative estimates and polarizing incurs no cell-count factor. In this sense the quadrature-only parts of the bounds can now be written as

$$
\delta_m^{\rm quad}(h)\le C(h^6+\tau_m(h)),\qquad
\delta_a^{\rm quad}(h)\le C(\tau_2(h)+\tau_I(h)).
$$

These are sufficient bounds conditional on the block budgets and the unchanged, ideal non-quadrature factors. The geometric and midpoint-lift consistency terms of order $h$ remain. With the other perturbations controlled separately, the required full forms of (M) and (E) are

$$
\begin{aligned}
|\widehat m_h(X,Y)-m(\widetilde W_hX,\widetilde W_hY)|&\le\epsilon_h\|\widetilde W_hX\|\,\|\widetilde W_hY\|,\\
|\widehat a_h(X,Y)-a(\widetilde W_hX,\widetilde W_hY)|&\le\epsilon_h\sqrt{N(\widetilde W_hX)N(\widetilde W_hY)},
\qquad\epsilon_h\to0.
\end{aligned}
$$

In particular, the mass error matters twice. In the [C2 compactness proof](lattice-routeB-C2-hodge-poisson-2026-12-17.md), the ordinary Hodge decomposition and Poisson argument use the mass-defect term in the residual against discrete scalar tests:

$$
|r_h(\zeta_h)|\le C(h+\delta_m(h))\|w_h\|\,\|\zeta_h\|_{H^1}.
$$

The lifted fields are in the ambient covariant graph space $H(d_A)$; C2 puts their limit points in the continuous Coulomb slice. Merely giving the eigenvalues a small arithmetic error is not a substitute for that compactness argument.

## 7. One danger at the assembly step

It would be easy to spend extra precision on the scalar blocks and lose the gain when constructing the final operator. In particular, the curl block has scale $h_K^{-1}$ in raw edge coordinates. A generic independently rounded final local edge matrix with error $\|\Delta K_{\rm edge}\|\le\tau(h)/h_K$ would only give the estimate

$$
|X_K^T\Delta K_{\rm edge}X_K|\le C\frac{\tau(h)}{h_K^2}m_K(w).
$$

There is no face-curl cancellation in that generic bound. So $\tau(h)\to0$ by itself is insufficient at that stage. A sufficient stronger absolute budget is $\|\Delta K_{\rm edge}\|\le\omega(h)h_K$ with $\omega(h)\to0$; alternatively, retain the factorized curl construction through arithmetic and assembly, and enclose the final defect directly in the local positive graph norm. The latter is the route I prefer. Both approaches must include sparse accumulation and the final numerical representation, not merely the interval evaluation of $M_2$.

For perturbed local transports a per-face coefficient error of size $O(\delta_R)|X_K|$ costs $O(\delta_R/h_K)$ relative to $\sqrt{N_K(w)}$, by the same scaling. A sufficient bound in the local maximum norm of the transport perturbations is $\delta_R=o(h_K)$. The analogous sufficient absolute error for face logarithms is $o(h_K^2)$. These are proposed acceptance budgets, not claims that the current code meets them. Gauge maps, the lift's midpoint transport and the implemented mass-orthogonal discrete slice must satisfy their own consistent stability bounds. For example, a sufficient gauge perturbation target is an $o(1)\|\zeta_h\|_{H^1}$ error in the lifted covariant graph norm relative to the exact gauge map, together with mass and slice control. The present note does not establish that target.

If instead one returns the assembled high-precision blocks to binary64, the available proof could once again inherit a fixed error floor. I would have solved the wrong problem. Nor does the present moment audit certify an eigenvalue interval: a verified solver and its perturbation estimates remain a separate obligation.

## 8. Precision follows refinement, not the other way around

In exact arithmetic the ideal rule itself has no low-degree moment defect. A finite interval enclosure of that rule is not the same as a selected finite-precision representative. If I want a sequence of realized operators, I must choose representatives and bound their errors relative to the ideal forms. I can ask for a budget $\tau(h)=\min(1/16,h^r)$ with any $r>0$. For example $r=1$ is enough for a vanishing scalar block budget; $r=6$ would preserve the mass quadrature order for that part of the calculation. Neither is a prescription for a spectral rate, and the downstream budgets are as in Section 7.

If the uniform normalized arithmetic error at precision $p$ could be bounded by $C2^{-p}$, a sufficient number of bits would be

$$
p(h)\ge\left\lceil\log_2\frac{C}{\tau(h)}\right\rceil.
$$

Along the edgewise family $h\asymp k^{-1}$, this grows logarithmically with the refinement factor $k$. I have not computed this arithmetic constant $C$ for the whole pipeline. I would therefore raise precision until each normalized enclosure meets its target, rather than take the formula as a certificate. A fixed choice of 128 bits yields impressively small enclosures for the current prototype, not by itself a proof of vanishing arithmetic defects as $h\to0$.

## 9. The next registration, not a new run

I want to keep variant (c) and test the new arithmetic in a narrow sequence. These are proposed gates for a future registration; nothing in this list has been run for this note.

1. Pin the seed hashes above, build the registered subdivision family from its exact recipes, and enclose the coordinates, shape constants, denominators and cone signs before evaluating the local forms. Work in scaled coordinates to avoid a fixed absolute resolution becoming large relative to the cell. Do not identify the resulting cells with the older unrecorded list.
2. Implement exact polynomial-moment integration for the scalar $M_2$ and $I$ blocks. Keep the ideal 1,536-point rule for $M_1$, with enclosing arithmetic. Require the normalized block budgets, use explicit positive denominators, and raise precision or report unresolved rather than falling back to binary64. Compare against the original metric evaluator and an independent certified integration/reference path, on whole local blocks and including poorly shaped cells.
3. Check symmetry, orientation/reversal, antisymmetry of the curvature contractions, positivity of the mass, the $s=0$ control and the local gauge-covariance checks. The zero-form mass is not addressed by the polynomial identity and, if used in an implemented slice or solver, needs a separate bound. Preserve the existing exact gauge identities or enclose their replacement to the required norms.
4. Enclose transports and face logarithms, carry the proof through contraction, assembled blocks and the actual discrete gauge-slice construction, and preserve the precision of the final representation. Certify the resulting energy and mass errors in the positive norms, with an identified arithmetic budget for every term. Report unresolved cells, precision escalations, maximum normalized bounds and cost. Keep the previous binary64 receipts unchanged.

Only then would I consider a new full spectral certificate. A finite mesh run is a valuable implementation gate, but the uniform estimates, not an extrapolation from the mesh run, would establish (Q') for a precision-refined implementation.

## 10. Record and replay

| Claim | Status |
| --- | --- |
| Geometry of the hashed V2w seed | Previously certified at `ff87d8e4` |
| Degree-seven exactness, ideal rule | Proved; enclosed moment audit |
| Polynomial identities and ideal energy-block exactness | Proved for the scalar kernels of variant (c) |
| Ideal relative one-form mass truncation $O(h_K^6)$ | Proved under uniform shape/shell bounds |
| Selected synthetic-cell numerical checks | Exploratory, recorded; not a V2w block certificate |
| Replay of the prototype in the route-B environment | Ten tests pass; every exact field identical (`replay/`) |
| Binary64 rule against the pinned `symmetric_rule(4)` | Byte-identical in that environment; audit $1.020559\times10^{-15}$ |
| Whole-block comparison on every cell of levels 0 and 1 | Exploratory, binary64; energy blocks agree to rounding |
| Uniform realized-block, transport, gauge and assembly error | Outstanding |
| Fixed binary64 convergence or new spectral rate | Not established here |

The complete standalone evidence is in [`research/routeB-quadrature-20261219`](../../research/routeB-quadrature-20261219/README.md): `quadrature.py`, `metric_probe.py`, the two test files, `results.json`, `metric_results.json`, `tests.log`, `requirements.txt`, the derivation `HANDOFF.md` and `SHA256SUMS`. The files are retained byte for byte, with all ten manifest entries checked. The original packet SHA-256 is `75771e4ae4899b4050cf3003970f6f0e439a833340fc453fc9a842e586ef2dbe`. The recorded environment is Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0 and SymPy 1.14.0. The replay and the two review checks of Sections 5.1, 5.3 and 5.4 are in [`replay/`](../../research/routeB-quadrature-20261219/replay/README.md), with their own `SHA256SUMS`; they read the files above and never write them.

To reproduce, copy the standalone evidence directory to a scratch location and follow its README (the scripts write the output JSON files):

```sh
python -m pip install -r requirements.txt
python quadrature.py --bits 64 96 128 --out results.json
python metric_probe.py
python -m unittest -v
```

The point of this second look is that I thought I had three integration problems. The geometry has given me two polynomial integrals that the ideal rule already knew how to do, and one rational integral whose remaining truncation I can bound. What I still owe the theorem is a numerical implementation that keeps those gains from the tetrahedron all the way to the gauge slice. That is a smaller and much better defined problem than the one I began with.
