# F2-cert: the Floer grade of α, proved by exact arithmetic

Bee Rosa Davis · 11 December 2026 · Scored against
[`poincare-floer-F2cert-prereg-2026-12-10.md`](poincare-floer-F2cert-prereg-2026-12-10.md) and its Amendments 1–2, all
committed before the code. Code: `research/poincare-floer-20261210/f2cert.py`. Receipt: `f2cert.json`.

**F2-cert passes.** $\mathrm{SF}(\theta\to\alpha)=1$ on the Poincaré sphere with the round metric, in the orientation of
the frame $(X_1,X_2,X_3)$, with Floer's rule at $\theta$. This is now a theorem, not a computation.

## How

- **A conserved charge** $Q=J_z^{\text{spin}}+J_z^{\text{adj}}+L_z^{\text{frame}}$ splits every room into blocks of at
  most 12×12.
- **An integer-friendly basis.** A similarity basis (rescaled spin vectors, unnormalised spherical bases) makes every
  entry of $K$ a Gaussian rational. The charge is **exactly diagonal** there, and every nonzero entry of $K$ lies inside
  a block, checked exactly in every room $j\le60$ at both ends.
- **Exact polynomials.** Each block's characteristic polynomial is computed exactly through its real form (FLINT). All
  roots are real, so Descartes' rule gives the **exact** number of negative, zero and positive eigenvalues.

## Gates

| Gate | Requirement | Result |
| --- | --- | --- |
| G-a | exact charge conservation, and $\prod_{\text{blocks}}P = q_j^2$ for every $j\le60$ at $\theta$ and $\alpha$ | **pass** |
| G-b | $\sum_j m_j[N^-_j(\theta)-N^-_j(\alpha)] = 1$, with $m_1=m_2=0$ and the tail $j>60$ by the closed forms | **pass: SF = 1** |
| G-c | exact counts equal the closed forms in every room $j\le60$; exactly 3 zero modes (room 0 at $\theta$) and none elsewhere | **pass** |

- **The tail.** The closed forms give equal negative counts $6j+12$ at both ends for every $j\ge3$. This was checked
  directly for $3\le j<2000$, and it holds for all $j$ by the written argument (Amendment 1).
- **Runtime:** 18 seconds.

## E4: where and how the one crossing happens (reported, not gated)

$$\det K_{a_s}\big|_{\text{room }0}=32768\,s^6\,(s+1)^5\,(2s-1).$$

- **The crossing is exactly at $s=\tfrac12$.** It is a simple root, and exactly one eigenvalue moves from negative to
  positive: (negative, zero, positive) goes from (9, 0, 3) at $s=\tfrac12-\tfrac1{1000}$ to (8, 0, 4) at
  $s=\tfrac12+\tfrac1{1000}$. F2 had located it numerically at $0.49999999975$.
- **The factor $s^6$ shows Floer's rule at $\theta$ happening.** The three zero modes at $\theta$ each leave zero like
  $s^2$, and they leave **upward**: just after $s=0$, room 0 has 9 negative and 3 positive eigenvalues. Counting
  $\theta$'s kernel as positive is exactly what the path does.

## Failures and fixes, disclosed

- **Run 0** crashed at the first block on a type conversion (Python `Fraction` → FLINT `fmpq`), before any count. The
  fix is glue only.
- **Run 1 failed G-a and G-c in room 0 only.** My checker's closed form for room 0 at $\alpha$ multiplied in $S(0)$,
  contradicting the registered E1(b) ("only $S(2)$ for $j=0$") and the room's dimension (12, not 16). The exact counts
  were correct: run 1 already gave SF = 1. I fixed the checker to the registered statement and reran. Run 1's receipt
  is kept as `f2cert-run1-checker-bug.json`.

## What it is, and what it is not

- **It is** the first certified reading of the instrument: the Floer grade of the Maurer–Cartan connection on the
  Poincaré sphere, derived from the spectrum by exact representation theory and exact arithmetic.
- **It is not new topology.** The value is Fintushel–Stern's (in the reverse orientation), Auckly's and Daemi's.
- **What is new** is the route, the exact crossing location $s=\tfrac12$, and the factorisation of the room-0
  determinant.
- **$\beta$ remains computed, not certified.** F3 is in truncation, and $\beta$ has no closed form yet (H1).
