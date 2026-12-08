# Audit: is the E0.3 evaluator measuring the real thing?

Bee Rosa Davis · 8 December 2026 · An audit of the code behind E0.3 and the pass registration, done before acting
on any of their results. Scripts: `research/poincare-small-volume-20261206/audit-20261208/a1.py`, `a2.py`, `a3.py`.
The first two are the independent review's scripts, run as written. `a3.py` was rerun after the fix below.

## The question

Every result since E0.3 rests on one evaluator: the energy, gradient, Hessian and Chern–Simons value in
`e03_potential.py`, `e03b_sectors.py` and `e03f_cs.py`. Those results are the 377.6 shadow, the fall to 0.0101, the
β identification and the band to β. So I asked two things before going further:
- Is the model sourced, or something built by hand that only looks like Yang–Mills?
- Does the code compute that model?

Until now the evaluator was checked mainly against our own builder, which is close to circular. So the review
used facts the code was never tuned to, and was done by a reader who had seen the code but not my conclusions.

## Where the model comes from

- **The physics.** The classical SU(2) Yang–Mills energy $\tfrac12\int|F|^2$ on $S^3$ divided by the binary
  icosahedral group 2I, which is the Poincaré homology sphere. This follows the small-volume programme of van Baal
  and van den Heuvel on $S^3$ (Nucl. Phys. B417 (1994) 215; B488 (1997) 282).
- **The group.** `model-2i.json`, rebuilt exactly over $\mathbb Z[\varphi]$ by
  `docs/papers/berger-poincare/public_model.py` from a published quaternion table (quant-ph/0608117, Table 1),
  with an independent construction (*Symmetry* 10 (2018) 326).
- **The three flat sectors and their Chern–Simons values** $0,1/120,49/120$: Fintushel and Stern, Proc. LMS 61
  (1990) 109; Daemi, Lidman and Miller Eismeier, arXiv:2410.21248.

## What was tested

| # | Test | Result |
| --- | --- | --- |
| 1 | **The fields live on the quotient.** 120 distinct, closed group elements; exactly one invariant in sectors 12, 20, 24, 30 and none in sectors 2–10, 14–18, 22, as Klein's invariants (degrees 12, 20, 30) require; $h(\gamma x)=h(x)$ to $8\times10^{-15}$ | PASS |
| 2 | **The frame derivative** matches the finite difference along the right flow $x\,e^{te_k}$ to $3\times10^{-8}$, with unit speed | PASS |
| 3 | **The structure constant** $c=2\epsilon$ matches the commutator of the flows, with linear convergence $9\times10^{-3}\to9\times10^{-4}$ | PASS |
| 4 | **Quadrature.** Weights sum to 1. Haar moments $a!c!/(a+c+1)!$ are exact up to degree 48 on the small rule and fail at degree 50, as stated | PASS |
| 5 | **Energy.** $E(\lambda)=\tfrac32(\lambda^2-2\lambda)^2$ on the homogeneous family, van Baal's double well with the sphaleron at 1.5. Colour rotations and isometries leave $E$ and CS unchanged to $10^{-13}$. The gauge zero modes are exactly $3(j+1)$ | PASS |
| 6 | **Free spectrum at $A=0$, the textbook test.** Sector $j$ must show 0 $\times3(j+1)$, $j^2\times3(j-1)$ and $(j+2)^2\times3(j+3)$: the coexact 1-form eigenvalues $(k+1)^2$ of the unit 3-sphere. Sector 12 gives $\{0{:}39,144{:}33,196{:}45\}$ and sector 20 gives $\{0{:}63,400{:}57,484{:}69\}$, exact | PASS |
| 7 | **The gradient** against finite differences agrees to $10^{-10}$ at $t=1$ and $t=1.7$. The two independent energy implementations agree to $10^{-16}$ at random large fields | PASS |
| 8 | **Chern–Simons.** The variation identity $\delta\,\mathrm{CS}\propto\langle\epsilon\,b\cdot F\rangle$ holds to $8\times10^{-11}$, so CS is consistent with the $F$ in the energy. The sphaleron has CS $1/2$ on $S^3$, a literature fact, and the flat point has CS $1/120$ on the quotient | PASS |

## What was found

- **A latent bug, fixed.** `e03f_cs.py` left out the volume factor $\sqrt t$ when $t\ne1$, so CS would have drifted
  with the metric. Every run so far is at $t=1$, so no reported value changes. After the fix, CS of a fixed field is
  the same at $t=1$ and $t=1.7$ (ratio $1.0$, against $0.767$ before).
- **Robustness, not a bug.** `rep` takes the rotation angle from $\arccos q_0$, which loses precision near
  $q=\pm1$. It is harmless on the grids used, but $\operatorname{atan2}$ would be safer.
- **A convention to keep stated.** The same coordinate vector means a different field at different $t$, because
  only the homogeneous part is rescaled. Comparisons across $t$ must allow for that.

## What the audit does not cover

- **Truncation.** The space has only sectors up to 24 or 30. Minima and passes found there are upper bounds or
  approximations of the true ones. That was already stated, and the audit confirms it is the main limit.
- **Large gauge transformations.** No non-constant gauge transformation stays inside the truncated space, so
  invariance under one was not tested directly. The exact count of gauge zero modes is the infinitesimal stand-in.
- **The band.** I read the NEB code against the standard formulas: the improved tangent, the climbing-image force
  and FIRE. It matches. Its failure to converge is an optimiser problem on a stiff band, not an evaluator error.

**Bottom line.** The code computes the Yang–Mills energy and the Chern–Simons invariant it claims to compute, on
the sourced model, at $t=1$. The β identification and the energy sequence rest on a checked evaluator. What limits
them is truncation, not an error in the code.
