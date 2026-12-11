# Registration R2′: rerun of R2 with the two registered defects corrected

Bee Rosa Davis · 11 December 2026 · **Registered after R2's first run, before this rerun.** R2
([registration](poincare-floer-R2-beta-twisted-prereg-2026-12-11.md), [results](poincare-floer-R2-results-2026-12-11.md))
failed as registered on two counts. I have seen the outcome of both, so **this rerun has confirmation value only for its
corrected checks, not for the values themselves**, which are already known. R2's failure stays in the record unchanged.

## What changes, and only this

1. **C-α, corrected formula.** $n^\alpha_k=m_{k-2}\,[k\ge2]+m_k\,[k\ge1]+m_{k+2}$ for every $k\le600$. Room 0 at $\alpha$
   is $S(2)$ only (F2-cert); R2's formula wrongly counted an $S(0)$.
2. **R2a, at a truncation and window that do not cut a level.**
   - The comparison uses F3's $K_\beta$ at **$J_K=50$**, the largest truncation F3 used.
   - The window is $|\lambda|\le12.5$. That contains the whole $-12$ level and stays far from the next predicted level
     (the nearest above $12.5$ is $+14$; $\pm\sqrt{168}\approx12.96$ has $n_{12}=0$).
   - Values and multiplicities must match to $10^{-3}$, **level by level**.
   - The rerun also reports $J_K=44$ and $36$, for the truncation record.

Everything else is unchanged and rerun as it stands: C-θ, C-η, C-0, R2b, and the code path for $\rho(\beta)$.

## Gate

**R2′ passes** if every check above passes. A failure is reported as such, and no further variant is registered for
this question.
