# Positive x loses gauge-invariantly: the proof holds

Bee Rosa Davis · 2 December 2026 · Results of
[the proof's registration](positive-x-loses-gauge-invariantly-proof-prereg-2026-12-02.md) (committed before these
checks).

**PROVED, with every registered check passing.** For every $x>0$, Helike's copy in high enough sectors is undercut in
the **gauge-invariant** Hessian, not only in $H+GG^*$. *By Enough*'s "positive $x$ loses" is a gauge-invariant
theorem.

## The proof, in short

- **Lemma A.** $\sigma_l\ge2\sqrt{\min(l+l^2/t,\;3l-1+(l-1)^2/t)}-\sqrt{x^2+2y^2}$. The derivative part of the gauge
  map is exactly diagonal on the two charge-$l$ gauge parameters, and the background part is bounded (Weyl).
- **Lemma B.** Projecting the paper's trial state onto $\ker G^*$ costs at most
  $\Theta(l)=(2\varepsilon\lVert r\rVert+\varepsilon^2\lVert A-\lambda_e\rVert_{(l)})/(1-\varepsilon^2)$, with
  $\varepsilon=y/\underline\sigma_l=O(1/l)$, $\lVert r\rVert=O(\sqrt l)$ and $\lVert A-\lambda_e\rVert_{(l)}=O(l)$, all
  read from the paper's verified block rows. So $\Theta(l)=O(l^{-1/2})$.
- **Theorem C.** The slice gap in sector $2l$ is at most $\Phi(l)+\Theta(l)$, with
  $\Phi(l)=-8lx/\sqrt t-4\sqrt t\,x+4y^2-8x/\sqrt t$. For $x>0$ that is negative for all large $l$.

The existence statement for every $x>0$ follows from the asymptotic orders of the explicit quantities. The explicit
$l_S$ values below come from evaluating those quantities on a grid: every half-integer to $l=2000$, then
geometrically to $10^6$.

## Registered checks

| Check | Result |
| --- | --- |
| **K0**, the rows reproduce the paper's identity $D(l,a_e)-\lambda_{2l}=\Phi(l)$ | at all 25 points and $l=1,\dots,40$: worst $5.7\times10^{-13}$ relative. **Pass** |
| **K1**, Lemma A against the computed $\sigma_l$ (charge-$l$ block, $j=2,\dots,80$) | never violated; smallest margin $0.605$, at $(12,0.5)$. **Pass** |
| **K2**, computed slice gap $\le\Phi(l)+\Theta(l)$ wherever $\varepsilon<1$ | all 1,792 (point, sector) pairs; smallest margin $1.31$. **Pass** |
| **K3**, the theorem's sector against the observed first undercut | consistent everywhere (theorem $\ge$ observed). **Pass** |
| **K4**, rates | $\lVert r\rVert\sim l^{0.467}$ and $l^{0.468}$ (derived $\sqrt l$); $\Theta(10)=8.9$, $\Theta(40)=3.2$ and $\Theta(10)=5.9$, $\Theta(40)=2.2$. **Pass** |

## The guaranteed sector, against the observed one

| $(t,y,x)$ | theorem: undercut by $j\le$ | observed first undercut |
| --- | --- | --- |
| $(3,1.5,0.5)$ | 14 | 0 |
| $(2.7,1.3,0.1)$ | 38 | 0 |
| $(8,\sqrt8,0.1)$ | **285** | **70** |
| $(12,\sqrt{12},0.2)$ | **279** | **71** |
| $(8,\sqrt8,0.05)$ | 536 | none $\le80$ |
| $(12,\sqrt{12},0.05)$ | 971 | none $\le80$ |

The theorem is sufficient, not sharp. It promises an undercut by a sector the computation can then confirm or
undercut sooner. The three points the earlier computation left unresolved now have guaranteed sectors: 536, 515 and
971.

## What it says for *By Enough*

- **Both edges of Helike's band are now gauge-invariant facts.** The upper side, "positive $x$ loses", is proved for
  the gauge-invariant Hessian. The lower side, "very negative $x$ loses to sector 0", sits in sector 0, where the
  slice computation already shows the twist losing.
- **The observer delays the loss; it does not prevent it.** The gauge-fixed operator reaches the conclusion in a few
  sectors. The gauge-invariant one can take dozens more, because the trial state has to be projected off the gauge
  directions. That cost is bounded by $\Theta(l)$, which vanishes as $l$ grows.
- **The day's thread closes here.**
  1. Treat the gauge as an observer.
  2. Find that Helike is invariant and her edges are not.
  3. Find that the gauge-invariant band is wider and still one interval.
  4. Now prove that the band's bound on the positive side is itself gauge-invariant.

**Remaining small gaps, stated plainly.**
- **The explicit $l_S$ values come from a grid scan.** A monotone majorant of $\Theta$ for $l>2000$ would make each
  explicit value rigorous. The existence statement does not need it.
- **The block rows are the ones *By Enough* verified symbolically,** and the proof uses them as given.

Receipt: [`research/gauge-observer-20261202/sigma.py`](../../research/gauge-observer-20261202/sigma.py) → `sigma.json`.
It uses the symbolic rows of `scripts/ricci_su2_exact_edge.py` and needs SymPy.

**Correction after review (later the same day).** The guaranteed sectors above (for example 285 at
$(8,\sqrt8,0.1)$, and 536, 515 and 971) come from evaluating a sufficient bound on a sampled grid. They are estimates,
not certified tail cutoffs. The existence statement does not use them. A decreasing tail bound is in the
[v2 review draft of *By Enough*](https://github.com/nurdymuny/gigi/blob/6c68edc5/docs/papers/by-enough/paper.pdf).
The receipt also holds 1,811 eligible point-sector checks, not 1,792.
