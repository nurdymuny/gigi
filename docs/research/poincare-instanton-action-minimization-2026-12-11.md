# Does the Poincaré instanton need the plane?

Bee Rosa Davis · 11 December 2026 · Draft research note for review

[Stage 0](poincare-small-volume-stage0-2026-12-06.md#p04-the-action) proves that a classical Yang–Mills instanton connects the flat fields $\alpha$ and $\theta$ on the Berger–Poincaré sphere. It finds that path in a plane: of the nine homogeneous field coordinates, only the two in $M=\operatorname{diag}(a,b,b)$ need to move. That proves the plane contains a solution. It does not tell me what a numerical calculation will find if I stop telling it to stay there.

At Berger parameter $t=3$, I started from a generic trial path, nudged it out of the plane, and let all nine coordinates move. The optimizer saw the Yang–Mills action, not the equation for the instanton or a saved copy of the path. It came back to the planar path to about $3.3\times10^{-11}$ in the metric used for the comparison. It also passed the same timed equation checks as the tighter two-coordinate integration. That is the result of this note: **the plane was not imposed on the calculation that returned to it.** This is one numerical test, not a new existence or stability theorem.

## What I checked along the way

The original Stage 1 archive gave me seven interior positions per Berger parameter, sampled by arc length, not a clock. From these I could check whether the path headed in the direction the equation prescribes. The largest relative directional defect was $0.2713\%$ on the 27 central five-point checks and $1.3768\%$ on the 45 three-point checks that reached farther toward the ends. But a path can be pointing in the right direction and still be moving at the wrong speed. Those numbers are **not** timed residuals.

For a timed check, put the connection in temporal gauge on the radius-one cylinder $\mathbb R_\tau\times(2I\backslash S^3_t)$. Write $g_t=\operatorname{diag}(t,1,1)$, and let $M_k$ denote row $k$ of the homogeneous field matrix. With the spatial orientation opposite to the ordered left-invariant coframe and the product orientation with $d\tau$ first, the anti-self-dual (ASD) equation is $\dot M=B(M)$, where for cyclic $(k,i,j)$,

$$
B_k(M)=\frac{2g_{kk}}{\sqrt t}(M_i\times M_j-M_k),\qquad
\|V\|_{g_t}^2=\sum_k\frac{\|V_k\|^2}{g_{kk}}.
$$

With the opposite orientation this forward path is self-dual. I differentiated the exported interpolants in physical time and scored $r=\dot M-B(M)$ without fitting a speed. The frozen limits were $\|r\|_{g_t}\le10^{-9}$ and $\|r\|_{g_t}/\|B\|_{g_t}\le10^{-6}$ at samples with $\|B\|_{g_t}\ge10^{-5}$. The field-norm cutoff applies only to the relative score; near a flat field, dividing by a number tending to zero is not a useful test.

| $t=3$ path | Largest sampled absolute residual | Largest eligible relative residual | Both gates? |
| --- | ---: | ---: | --- |
| Original DOP853 replay | $1.901\times10^{-9}$ | $4.537\times10^{-6}$ | No |
| Tighter DOP853 replay | $7.340\times10^{-11}$ | $3.366\times10^{-7}$ | Yes |
| Two-coordinate action minimization | $2.909\times10^{-10}$ | $3.106\times10^{-9}$ | Yes |
| Nine-coordinate action minimization | $2.909\times10^{-10}$ | $2.471\times10^{-7}$ | Yes |

The first timed replay matched the seven archived checkpoints to $4.08\times10^{-14}$ in the coordinates and still missed both gates. The one tighter replay held the seed and equation fixed and reduced the absolute and relative maxima by factors of 25.9 and 13.5. That distinguishes getting the positions right from getting the derivative right. Neither integration is an independent construction of the path: both integrated the ASD equation in the first place.

## Minimizing the action without the ASD equation

The two-coordinate control minimized the kinetic-plus-magnetic action from a polynomial smoothstep with $a=b$. The nine-coordinate calculation used the same seed with one fixed off-plane perturbation of peak kinetic norm $10^{-3}$. Both used the same physical interval $[-20,20]$, exact endpoints $M(-20)=I$ and $M(20)=0$, and the same clock condition $M_{00}(0)=1/2$ (zero-based indexing). Both used 40 unit-width elements, degree-14 Chebyshev–Lobatto interpolation, and 29-point Gauss–Legendre action quadrature on each element. Apart from the endpoints and clock condition, the nine-coordinate optimizer did not constrain the path to the plane.

There is a reason to expect action minimization and the first-order equation to agree. With $c(M)=\|M\|_F^2-2\det M$, the formula for $B$ gives $\langle\dot M,B\rangle_{g_t}=-\dot c/\sqrt t$. The normalized action has the square completion

$$
I[M]=\int_{-20}^{20}\!\bigl(\|\dot M\|_{g_t}^2+\|B(M)\|_{g_t}^2\bigr)\,d\tau
     =\frac{2}{\sqrt t}+\int_{-20}^{20}\!\|\dot M-B(M)\|_{g_t}^2\,d\tau.
$$

Here $c(I)=1$ and $c(0)=0$. Restoring the Stage 0 action normalization, the first term gives $8\pi^2/(120g_{\rm YM}^2)$. The calculation minimized the kinetic and magnetic terms directly; the square completion explains the connection to ASD without making the optimizer use the first-order equation.

Both minimizations recorded the same normalized action, $1.1547005383792506$, agreeing with $2/\sqrt{3}$ to rounding. No lower action was resolved when the extra coordinates were freed. At matched physical times, the nine-coordinate solution was at most $3.291\times10^{-11}$ from the plane and $3.293\times10^{-11}$ from the planar control, in the original frame, without any time shift or color rotation. These are fixed-frame numerical comparisons, not gauge-invariant distances. The nine-coordinate relative residual was worse than the planar one, but both passed the unchanged gates. The largest absolute residual in both minimizations was at the imposed finite-time flat endpoint. An exact nonconstant ASD trajectory only approaches a flat well asymptotically; I kept that endpoint in the absolute score.

## What this buys the small-volume project

Stage 0 proved the classical path and its action and explicitly recorded that it had integrated the flow rather than run a separate action minimization. This note supplies that separate calculation at $t=3$, first in the plane and then with all nine homogeneous coordinates free. The useful check is not just that the action came out right. The computed path obeyed the timed equation at the scoring points and returned to the planar control without being projected there.

This does not bound the residual between samples, establish numerical convergence from other seeds, or test fields that vary over the sphere. It also does not compute a quantum tunnelling rate, a fluctuation determinant, or the ordering of the quantum wells. The next mathematical question is which directions can peel away from this path: construct the transverse second variation, account for the gauge and time-translation directions, and test its spectrum first in the homogeneous family. That is separate work; the present result does not presume its answer.

## Replay record

The [archived direction-only check](../../research/poincare-asd-cylinder-20261211/RESULTS.md) has its own [specification](../../research/poincare-asd-cylinder-20261211/SPEC.md) and [receipt](../../research/poincare-asd-cylinder-20261211/receipt.json). For the four timed runs, the coefficient files are the inputs for differentiating the interpolants; the CSVs are saved path values and per-point scores. The receipts record the frozen gates and file hashes.

Git preserves the bytes of the replay bundle. To rerun the drivers that read the older Stage 0/1 inputs, use a checkout with CRLF endings for `stage1.py`, `stage1_plane.json`, `p04_flow.py`, and `p04_flow.json` in `research/poincare-small-volume-20261206/`: the input hashes were taken from a Windows checkout. The saved tables and interpolants can be read without rerunning a solver.

| Run | Specification | Timed path | Interpolant | Residuals | Receipt |
| --- | --- | --- | --- | --- | --- |
| Original integration | [Spec](../../research/poincare-asd-cylinder-20261211/TIMED-T3-SPEC.md) | [CSV](../../research/poincare-asd-cylinder-20261211/timed-t3/timed-path.csv) | [DOP853](../../research/poincare-asd-cylinder-20261211/timed-t3/dense-interpolant.json) | [CSV](../../research/poincare-asd-cylinder-20261211/timed-t3/residuals.csv) | [JSON](../../research/poincare-asd-cylinder-20261211/timed-t3/receipt.json) |
| Tighter integration | [Spec](../../research/poincare-asd-cylinder-20261211/TIMED-T3-TIGHT-SPEC.md) | [CSV](../../research/poincare-asd-cylinder-20261211/timed-t3-tight/timed-path.csv) | [DOP853](../../research/poincare-asd-cylinder-20261211/timed-t3-tight/dense-interpolant.json) | [CSV](../../research/poincare-asd-cylinder-20261211/timed-t3-tight/residuals.csv) | [JSON](../../research/poincare-asd-cylinder-20261211/timed-t3-tight/receipt.json) |
| Planar minimization | [Spec](../../research/poincare-asd-cylinder-20261211/T3-ACTION-SPEC.md) | [CSV](../../research/poincare-asd-cylinder-20261211/action-t3/timed-path.csv) | [Chebyshev](../../research/poincare-asd-cylinder-20261211/action-t3/action-path.json) | [CSV](../../research/poincare-asd-cylinder-20261211/action-t3/residuals.csv) | [JSON](../../research/poincare-asd-cylinder-20261211/action-t3/receipt.json) |
| Nine-coordinate minimization | [Spec](../../research/poincare-asd-cylinder-20261211/T3-ACTION-9-SPEC.md) | [CSV](../../research/poincare-asd-cylinder-20261211/action-t3-full/timed-path.csv) | [Chebyshev](../../research/poincare-asd-cylinder-20261211/action-t3-full/action-path.json) | [CSV](../../research/poincare-asd-cylinder-20261211/action-t3-full/residuals.csv) | [JSON](../../research/poincare-asd-cylinder-20261211/action-t3-full/receipt.json) |
