# The shell form of the signed comparison

*27 December 2026. On the route to Statement 35 (H2): map 02, box (D.13); map 03, route D.11; and the shell inequality for $r_M$ after Proposition D.9. Numbering as in the [407-page working revision](../papers/ym-theory-statement/2026-12-27/the-lowest-note.pdf). This follows [The signed comparison D.11 on lattices I can solve exactly](the-signed-comparison-on-small-lattices-2026-12-27.md).*

## In short

Written shell by shell, the open input of Proposition D.11 is **one number per shell**. It measures how much adding the shell can lower the thermal excess of electric over magnetic energy between the two temperatures of (D.13). Only drops count; rises are free.

- **It plugs into the paper's shell inequality.** The shell increments of the log ratio are coupling integrals of these drops. So small summed drops give (D.13) along the cutoffs, by the argument the paper already gives after Proposition D.9.
- **A running speed of light costs nothing.** It enters as a common dilation of the spectrum, which D.11 pays for with a change of time.
- **At second order it holds**, from the summable coefficient changes of Theorem D.10.
- **In the paper's cell family it reproduces D.14–D.16.** With bounded widths, every shell's drop is at most $3\times10^{-12}$ of the whole (D.13) allowance. D.16's drifting width puts 27 times the whole allowance into its own shell, and nothing anywhere else. *(Corrected 28 December: I first reported 27 to 39. The 39 was a grid artifact; see [Which widths the signed comparison needs](which-widths-the-signed-comparison-needs-2026-12-28.md).)*
- **Genuinely coupled shells fall off like $2^{-m}$.** In genuine refinements every shell adds a rise, not a drop, to the low singlet at second order, in $2+1$ dimensions (squares up to $10\times10$) and in $3+1$ dimensions (boxes up to $5\times5\times5$, 975 modes). In both, the rises halve with each dyadic shell (below).
- **The refinement route needs the same estimate.** D.18–D.49 asks for the same thing in two-sided form. Downward displacement of the three levels, leakage, and a complement level coming down all lower the excess; upward displacement does not. Both routes stop at one shared input: the drop per shell at one nonzero coupling, uniformly in the shells.

## The identity

Use the setting of Proposition D.11 and of the shell formulation after Proposition D.9:
- successive cutoffs $m\ge m_0$, with physical families $H_m(y)$, $0\le y\le g$, including the prescribed running;
- the comparison operators of (D.7) at $(J_m,\sigma_m)$;
- D.11's assumptions at each cutoff: Duhamel differentiation, cyclicity, finite mixed traces, and derivatives locally integrable up to $y=0$.

Write $F_m(y,s)=\log Z_m(s)-\tfrac12\log Z_m(2s)$ for the physical log ratio and $F^c_m$ for the comparison's, so that the paper's quantity is $r_m(y)=F_m(y,\tau)-F^c_m(y,\tau)$. Let

$$X_m(y)=\int_\tau^{2\tau}C_{m,y}(u)\thinspace du=\langle\dot H_m\rangle_\tau-\langle\dot H_m\rangle_{2\tau},$$

and define $X^c_m$ in the same way. The first identity in the proof of D.11 is $\partial_yF_m(y,\tau)=-\tau X_m(y)$.

**Proposition (shell form of D.11).** For every $M>m_0$ and every $g$ in the range of these assumptions,

$$r_M(g)\ \le\ r_M(0)\ +\ \tau\int_0^g\bigl[X_{m_0}-X^c_{m_0}\bigr]_-\thinspace dy\ +\ \tau\sum_{m=m_0}^{M-1}\int_0^g\bigl[\Delta X_m-\Delta X^c_m\bigr]_-\thinspace dy,$$

with $\Delta X_m=X_{m+1}-X_m$, $\Delta X^c_m=X^c_{m+1}-X^c_m$ and $[u]_-=\max(-u,0)$. So (D.13) holds along these cutoffs if the last two terms tend to zero as $g\downarrow0$, uniformly in $M$.

*Proof.*
1. $r_M(g)=r_M(0)-\tau\int_0^g(X_M-X^c_M)\thinspace dy$.
2. Telescope $X_M-X^c_M$ in $m$ from $m_0$, at each $y$.
3. Keep only negative parts.
4. $r_M(0)$ compares free traces. Proposition D.9 controls it, and the physical ratio is the comparison ratio times $e^{r_M}$, as in the paper. $\square$

This also gives the paper's increment form, since $[h_m(\tau)-\tfrac12h_m(2\tau)]_+\le[\,\cdot\,]_{y=0}+\tau\int_0^g[\Delta X_m-\Delta X^c_m]_-\thinspace dy$. No bound on the absolute size of any log-trace increment is used, and a shell may raise $X$ by any amount.

## The physical form

Suppose the prescribed running acts through the coefficients of the two terms, $H_m(y)=A_m(y)T_m+B_m(y)W_m$, with $A=c\thinspace z^2$ and $B=c/z^2$ (bare coupling $z$, speed of light $c$). Then $\dot H_m=(A'/A)K+(B'/B)P$, where $K=AT$ is the electric energy and $P=BW$ the magnetic energy. So

$$X_m=\frac{2z'}{z}\Bigl[\langle K-P\rangle_\tau-\langle K-P\rangle_{2\tau}\Bigr]+\frac{c'}{c}\Bigl[\langle H\rangle_\tau-\langle H\rangle_{2\tau}\Bigr].$$

The second term is $c'/c$ times D.11's variance integral $\int V$: a common dilation of the spectrum. D.11 absorbs it into $c(y)$, paying with a change of time. Only the first term has to be estimated: the thermal excess of electric over magnetic energy, weighted by the running factor $2z'/z$, and only its drops.

At the explicit time the thermal differences are dominated by the retained states. The main term is the electric-minus-magnetic energy of the three retained excitations relative to the vacuum. States above the edge carry Boltzmann weight about $a_\ast$ each, the same size as the (D.13) allowance, so they cannot be dropped. They are exactly where a fifth state would show itself: a state coming down shrinks its gap, which lowers $X$.

The running factor falls like the inverse logarithm of the cutoff while the excess grows like that logarithm. Each shell's drop has to be estimated with both factors together; this is the paper's "after the running of $1/g^2$ is subtracted". *(Heuristic remark, not used: the combination is the trace anomaly divided by the beta function.)*

## Second order

Theorem D.10 gives $|b_\sigma(s)-b_0(s)|\le C_{t,s}\sqrt\sigma\thinspace(1+|\log\sigma|)$, with summable changes over $\sigma_m=4^{-m}$. The quadratic approximation to the log ratio is $8y^2b_\sigma(s/2)$. To this order, therefore:
- $\tau\thinspace|\Delta X_m(y)|=16\thinspace y\thinspace|b_{\sigma_{m+1}}(\tau/2)-b_{\sigma_m}(\tau/2)|$;
- the summed drops are at most $8g^2\sum_m|\Delta b_m|=O(g^2)$.

So the shell form holds at second order, in the paper's proper-time prescription. As the paper says after D.11, a bound on this coefficient is not a derivative bound for a family whose radius of validity depends on the cutoff. The second-order statement is evidence about size, not the uniform estimate.

## The cell family

I computed the drops exactly in the cell family (D.38). Cells meet at the root, cell $k$ has free frequency $\omega_k$ and runs at coupling $\lambda_ky$, and cells are added in order of frequency, playing the role of shells.
- **Cells.** Two slow cells at $\omega=1$ give the three retained excitations at gap 2. Next comes a cell at the paper's exceptional frequency $f=(\sqrt{33}-3)/2=1.372$, then cells at $1.5,2,2.5,3,4,5$.
- **Time and range.** The explicit time is $\tau=40\log2$ (lowest free frequency $v=1$), and $y$ runs over $[0,0.3]$.
- **Comparison.** The free cells: $X^c=0$.

| widths | each shell's drop $\tau\int_0^{0.3}[\Delta X_m]_-\thinspace dy$, in units of the whole (D.13) allowance $a_\ast/4=2^{-90}$ |
|---|---|
| all $\lambda=1$ | $0,\ 0,\ 0,\ 1.7\times10^{-12},\ 3.2\times10^{-12},\ 0,\ 0$ |
| $\lambda=4$ on the cell at $f$ | **27**, $0,\ 0,\ 1.8\times10^{-12},\ 1.0\times10^{-12},\ 0,\ 0$ |
| $\lambda=16$ on the cell at $f$ | **27** (first reported as 39; corrected below), $0,\ 0,\ 2.6\times10^{-12},\ 1.5\times10^{-13},\ 0,\ 0$ |

- **Unexcited cells cancel.** An unexcited cell's energy derivative has the same expectation in every low state. A high cell enters only through its own excitations, which are exponentially suppressed. That is Theorem D.14's mechanism. (I ran the high cells at $\lambda=1$ here. The derivative version needs no restriction on their widths either: [Which widths the signed comparison needs](which-widths-the-signed-comparison-needs-2026-12-28.md) shows that only cells below frequency 1.449 can reach the allowance, at any width.)
- **The drifting width fails at its own shell.** Its radial singlet comes down to $f\thinspace\Delta_{\rm rad}=2.13<2.2$ and compresses on the way. That one shell carries tens of times the allowance. Theorem D.16 is the limit $\lambda\to\infty$, where this happens at every $g>0$.
- **Correction (28 December).** The $\lambda=16$ entry was 39 on a 61-point trapezoid grid in $y$: at that width the whole compression spans about four grid steps. Integrated in the cell's own variable $u=\lambda y$, both widths give 26.99, the saturation value $2^{90-40f\Delta_{\min}}=27.00$ with $\Delta_{\min}=1.55298$. The drop saturates once $\lambda g$ passes the bottom of the compression at $u=0.591$, so a wider cell fails at a smaller coupling, not by more.

## Relation to (D.57) and (D.58)

The refinement route asks, per step $m$, for:
- the complement bound (D.57);
- a summable cost (D.58): the displacement $\|X-D_m\|$ of the three levels, plus the leakage $\|(Z-c_\ast I)^{-1/2}Y\|^2$.

In the shell form these become one scalar per shell, and only its drops are paid for:
- **Downward displacement** of the three levels, as the coupling grows, lowers their electric-minus-magnetic excess (Hellmann–Feynman). It counts.
- **Leakage** pushes the three levels down, so it counts too.
- **A complement level coming down** gains thermal weight while its gap shrinks. It counts, in place of (D.57).
- **Upward displacement**, and a vacuum lowered more than the excitations, are free.

The trace does the bookkeeping that (D.57) and (D.58) do separately, in one direction only. The refinement route proves $\sup_N\lim_{g\downarrow0}\sum_md_m(g)/g^2\le Ch_M^{1/10}$, a second-order statement. The shell form likewise holds at second order (above). Both stop at the same place: one nonzero physical coupling that works on all shells.

## What remains

The single estimate is

$$\lim_{g\downarrow0}\ \sup_M\ \sum_{m=m_0}^{M-1}\int_0^g\bigl[\Delta X_m-\Delta X^c_m\bigr]_-\thinspace dy=0 .$$

In words: at a fixed nonzero coupling, adding a shell, with the bare coupling re-tuned, must not make the low excitations more magnetic relative to the vacuum by more than a summable amount. A drop of order $Cg_m^2\thinspace2^{-m}$ per shell, after the running is subtracted, would do. This is the multiscale bound the paper names in Section 6, now in the one-sided, differentiated form that D.11 needs.

What the small lattices add is size, not uniformity. In every complex I can solve, the total drop over all modes is of order $\kappa z$ with $\kappa\le0.71$ for the cluster, pair creation included. A per-shell budget of that form is consistent with all of them.

## Do genuinely coupled shells fall off? A refinement test

**Why not a single high cell.** A single high cell coupled to a low one cannot answer this, because its result is set by a choice. If the coupling between the scales is held fixed while the high cell stiffens, its drop falls like the inverse of its frequency automatically, as any weak, fixed coupling to a stiff mode does. Other choices give other answers. A genuine refinement makes no such choice: the lattice fixes every coupling between coarse and fine modes.

**The test.**
- One square, subdivided $n\times n$, with Kogut–Susskind weights: every link $1$, every face $2$, in units of the inverse spacing.
- In $2+1$ dimensions the coupling does not run. At fixed size $L=1$ the lattice coupling is $z^2\propto g^2/n$, and the physical lowest singlet gap is $G=n\thinspace G_0(n)+g^2\Delta(n)+O(g^4)$.
- Here $\Delta(n)$ is the second-order coefficient in lattice units, so the refinement shell $n\to n'$ contributes $\Delta(n')-\Delta(n)$ to the second-order drop. Nothing has to be subtracted first.
- The lowest singlet is two quanta of the lowest spatial mode, colour-locked and non-degenerate.

**Method.** A full Fock basis is out of reach beyond $n=2$, so I wrote a second-order engine that keeps only the vertex pieces touching the low mode: slices of the cubic vertex with one low leg, and low-mode expectations of the quartic. It never forms Fock matrices.
- *Agreement with the Fock engine.* It matches on every model both can run: the plaquette, the disk, the $1\times1$ and $2\times2$ grids with two spanning trees each, and a tetrahedron with unequal weights. In that tetrahedron the cubic vertex carries most of the shift, and the two engines agree in all eight printed digits ($-0.82495671$).
- *Tree independence.* Three different spanning trees agree to ten digits at $n=3$ and $n=4$.

| $n$ | modes | $n\thinspace G_0(n)$ | $\Delta(n)$ | shell increment $\Delta(n)-\Delta(n-1)$ |
|---|---|---|---|---|
| 1 | 3 | 4.000 | $-1.2500$ | |
| 2 | 12 | 5.657 | $-0.2609$ | $+0.989$ |
| 3 | 27 | 6.494 | $+0.0118$ | $+0.273$ |
| 4 | 48 | 6.992 | $+0.1441$ | $+0.132$ |
| 5 | 75 | 7.321 | $+0.2222$ | $+0.078$ |
| 6 | 108 | 7.553 | $+0.2739$ | $+0.052$ |
| 7 | 147 | 7.725 | $+0.3105$ | $+0.037$ |
| 8 | 192 | 7.858 | $+0.3379$ | $+0.027$ |
| 9 | 243 | 7.964 | $+0.3592$ | $+0.021$ |
| 10 | 300 | 8.051 | $+0.3761$ | $+0.017$ |

- **Every refinement shell is a rise.** Only the coarse lattices compress ($n=1,2$, single-plaquette behaviour). From $n=3$ on, the coupling widens the lowest singlet gap, so its D.11 drop is zero at second order.
- **The rises shrink like $n^{-2}$.** The increments' log-log slope is $-2.06$. $\Delta(n)=0.527-1.49/n-0.15/n^2$ fits $n=4,\dots,10$ to $10^{-5}$; the fits with leading powers $n^{-3/2}$ and $n^{-2}$ are 50 to 100 times worse. The continuum coefficient is about $+0.53$: in the continuum the coupling widens the lowest singlet gap.
- **Dyadic shells.** Each dyadic shell $n\to2n$ contributes about $1.49/(2n)$, which halves from one shell to the next: the $2^{-m}$ form of the budget. The changes are $+0.99$ ($1\to2$), $+0.41$ ($2\to4$) and $+0.19$ ($4\to8$).

**What this does and does not show.** In a genuine refinement, with all couplings fixed by the lattice and the cubic vertex present, the coupled shells contribute no second-order drop to the low singlet. Their contributions fall off at the budget's rate. The test does not see three things:
- the running of the coupling, in any dimension. The free frequencies of $z^2T+z^{-2}W$ do not depend on $z$, so in $3+1$ dimensions the running of $1/g^2$ enters the gap only at fourth order, multiplied by the second-order coefficient. Each shell's constant contribution there has to be absorbed by the bare coupling before any remainder can fall off;
- anything beyond second order;
- geometries other than this square.

## The same test in 3+1 dimensions

**The test.**
- A box of $n\times n\times n$ cubes, again with every link $1$ and every face $2$.
- In $3+1$ dimensions the bare coupling is dimensionless. At fixed size the physical lowest singlet gap is $G\thinspace L=n\thinspace G_0(n)+g_0^2\thinspace n\Delta(n)+O(g_0^4)$, so the second-order physical coefficient is $n\Delta(n)$.
- Faces now carry up to four chords.
- The cube's symmetry makes the lowest spatial mode threefold, so the lowest singlet level is a cluster of six.

**Method.** I extended the engine to degenerate clusters: it forms the full second-order effective Hamiltonian on the cluster from bilinear forms.
- It reproduces the Fock engine's cluster eigenvalues on the sphere (twofold) and on the tetrahedron with both spanning trees (threefold, pair creation included).
- It also matches on the $1\times1\times1$ cube, the first test with four-chord faces: both engines give $-1.164562$, $-0.695812$ (twice) and $-0.570812$ (three times).
- Each face shape is expanded once through order $z^4$ and relabelled. The cubic slices are summed by matrix products. Neither change alters any digit.

| $n$ | modes | cluster of six: second-order shifts $\Delta$ | physical coefficient $n\cdot\overline\Delta$ | shell increment |
|---|---|---|---|---|
| 1 | 15 | $-1.1646,\ -0.6958\ (\times2),\ -0.5708\ (\times3)$ | $-0.7114$ | |
| 2 | 84 | $-0.3951,\ -0.2136\ (\times3),\ -0.1951\ (\times2)$ | $-0.4753$ | $+0.236$ |
| 3 | 243 | $-0.2246,\ -0.1110\ (\times3),\ -0.0885\ (\times2)$ | $-0.3673$ | $+0.108$ |
| 4 | 528 | $-0.1528,\ -0.0686\ (\times3),\ -0.0487\ (\times2)$ | $-0.3040$ | $+0.063$ |
| 5 | 975 | $-0.1146,\ -0.0471\ (\times3),\ -0.0299\ (\times2)$ | $-0.2632$ | $+0.041$ |

- **Every refinement shell is a rise here too.** The coarse cube compresses most, and each refinement reduces the compression.
  - Cluster mean: $-0.711$, $-0.475$, $-0.367$, $-0.304$, $-0.263$.
  - Most compressed singlet: $-1.165$, $-0.790$, $-0.674$, $-0.611$, $-0.573$.
  - Relative to the free gap, the compression per unit $g_0^2$ is $0.178$, $0.084$, $0.057$, $0.043$, $0.036$.
  - No shell lowers the cluster, so for every shell computed the D.11 drop is zero at second order.
- **The rises fall like $2^{-m}$, as in $2+1$ dimensions.** I decided between the two candidate forms out of sample.
  - Fitted on $n=2,3,4$, the leading-$1/n$ form predicted $n=5$ at $-0.26295$; the result was $-0.26323$. The leading-$1/\sqrt n$ form predicted $-0.25997$, more than ten times further off, and fits all four points twenty times worse.
  - The same holds for the most compressed singlet: $-0.57218$ predicted by the $1/n$ form against $-0.57318$ actual, with the $1/\sqrt n$ form at $-0.56348$.
  - So $n\overline\Delta=-0.078-1.015/n+0.440/n^2$ (maximum residual $9\times10^{-5}$), and $n\Delta_{\min}=-0.411-0.847/n+0.176/n^2$ ($3\times10^{-4}$).
  - The increments fall like $n^{-2}$, so each dyadic shell halves asymptotically. The fitted shells are $0.171$, $0.106$, $0.058$ ($2\to4$, $4\to8$, $8\to16$) for the mean, and $0.179$, $0.098$, $0.051$ for the most compressed singlet. The measured $1\to2$ and $2\to4$ shells ($0.236$, $0.171$) are still pre-asymptotic.
- **What the continuum keeps.** Unlike the square, the box keeps a finite compression in the continuum at second order: about $-0.41$ for the most compressed singlet and $-0.08$ for the cluster mean. That is a finite weak-coupling slope for D.11, which the hypothesis allows. Refinement only reduces it.
- **Comparison with the paper.** At second order the refinement route of D.39–D.49 proves summable costs at the rate $h^{1/10}$, that is $2^{-m/10}$ per dyadic step, on the Berger sphere with its own regulator. In this box the shells fall like $2^{-m}$. These are different geometries and regulators, so this suggests the proved rate has room; it is not a statement about the Berger computation.

## Files

- `scripts/lowest_note_d11_shells.py`: the cell-family drops. Its log is `research/d11-small-lattices-20261227/shells_cell_family.log`, with hashes in that folder's README.
- `scripts/lowest_note_d11_refine.py`: builds the gauge-fixed model of any graph from any spanning tree (`check`: $n=1,2$ with several trees, Fock engine).
- `scripts/lowest_note_d11_pert2.py`: the scalable second-order engine (`check`, `extra`, `grid N`). Its logs are `pert2_check.log`, `pert2_extra.log` and `refine_grid.log`.
- `refine_trees_fock.log` (from `lowest_note_d11_refine.py check`) and `refine_fit.log` (from `lowest_note_d11_refine.py fit refine_grid.log`).
- `scripts/lowest_note_d11_pert3.py`: degenerate clusters and the $3+1$-dimensional box (`check`, `cubefock`, `box N`, `fitbox LOG`). Its logs are `pert3_check.log`, `pert3_cube_fock.log`, `refine_box.log` (boxes $n=1,\dots,5$) and `refine_box_fit.log`.
