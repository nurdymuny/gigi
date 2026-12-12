# R2: ρ(β) = 97/15 exactly, from the Galois-twisted rooms (R2 fails as registered, on two stated counts)

Bee Rosa Davis · 11 December 2026 · Scored against
[`poincare-floer-R2-beta-twisted-prereg-2026-12-11.md`](poincare-floer-R2-beta-twisted-prereg-2026-12-11.md) (619ae997),
committed before the code. Code: `research/poincare-floer-20261210/r2_beta.py`, committed before the run. Receipts:
`r2_beta.json`, plus the post-hoc `r2_posthoc_truncation.json`.

## The result

$$\eta(K_\beta)=\tfrac{9}{20},\qquad \rho(\beta)=\eta_\beta-\eta_\theta=\tfrac{9}{20}+\tfrac{361}{60}=\boxed{\tfrac{97}{15}}$$

- **This is exact**, from representation theory alone. $\beta$'s spectrum is the round spectrum with multiplicities
  $n_k=\dim(V_k\otimes\mathbf 3')^{2I}$, computed from the characters of $2I$ in $\mathbb Q(\sqrt5)$, then summed by
  R1's Hurwitz continuation. No $\beta$ field was used.
- **It is in the predicted class.** Auckly's Lemma 1 with F3's $\mathrm{SF}(\theta\to\beta)=-3$ predicted
  $\rho(\beta)\equiv97/15\pmod{16}$. The exact value is $97/15$ itself.
- ~~**It selects the Chern–Simons lift $-71/120$.**~~ **Correction (12 December, from review):** the identity cannot
  select a lift. With $\rho(\beta)=97/15$, the lift $49/120$ gives $\mathrm{SF}=+5$ and $-71/120$ gives $-3$; both are
  $\equiv5\pmod8$. F3's path count, $-3$, is what corresponds to the lift $-71/120$, consistent with the descent's
  measured value. The descent snapshot at energy $0.0101$ had $120\,\mathrm{CS}=-70.9999975$. The later snapshot used for
  the spectral and holonomy checks had energy $0.0076$ and $120\,\mathrm{CS}=-71.0000142$.
- **The twisted multiplicities** begin $n_k=0$ for $k\le5$, then $n_6=1$, $n_{10}=1$, $n_{14}=1$, and so on. So
  $\beta$'s smallest $|\lambda|$ is exactly $6$: it is the $+6$ of $S(6)$. F3 measured $5.99997$.

## Gates

| Check | Result |
| --- | --- |
| C-θ: $n^\theta_k=3m_k$, $k\le600$ | pass |
| **C-α**: $n^\alpha_k=m_{k-2}+m_k+m_{k+2}$, $k\le600$ | **fails at $k=0$ only** (see below) |
| C-η: R1's $\eta_\theta=-361/60$, $\eta_\alpha=-23/20$ reproduced exactly | pass |
| C-0: $n^\beta_0=0$ (no zero modes) | pass |
| **R2a**: low spectrum of F3's $K_\beta$ at $J_K=36$, values and multiplicities to $10^{-3}$ | **fails** on one level's multiplicity |
| R2b: $\rho(\beta)\equiv97/15\pmod{16}$ | **pass: 97/15** |

**R2 fails as registered.**

- **C-α is a slip in my registered formula, the same one I made in F2-cert's checker.** Room 0 at $\alpha$ is $S(2)$
  only, so $j=0$ contributes no $S(0)$. The correct identity is
  $n^\alpha_k=m_{k-2}+m_k\,[k\ge1]+m_{k+2}$, and it holds for every $k\le600$, checked after the run. The twisted count
  $n^\alpha_0=0$ is right: $\alpha$ is acyclic.
- **R2a at $J_K=36$.** Every one of F3's 63 eigenvalues with $|\lambda|\le12$ lies within $5\times10^{-4}$ of a predicted
  level. Seven of the eight levels have exactly the predicted multiplicity. The level $-12$ (the curl family of $n_{10}$,
  13 states) has only 4 at $J_K=36$.
  - **Post-hoc diagnostic, not a gate.** At $J_K=44$ and $50$ that level holds all 13. Seven of them sit at
    $-12.0002$ to $-12.0005$, just outside the registered window edge. So at $J_K=50$, F3's descended $\beta$ reproduces
    **every predicted level with its exact multiplicity**. ~~The $J_K=36$ shortfall is truncation.~~
  - **Correction (R2′, same day).** The diagnosis above was wrong. R2′ (window $|\lambda|\le12.5$) found the full $-12$
    level at $J_K=36$ too. The shortfall was the window edge cutting a degenerate level whose members sit at
    $-12.000x$, not truncation.

## What it means

- **The descended field is the $\mathbf 3'$ flat connection.** This is now shown by its full low spectrum, level by
  level, not only by Chern–Simons and spectral flow.
- **$\rho(\beta)=97/15$ is exact**, and with $\mathrm{CS}\equiv49/120$ it gives $\mathrm{SF}(\theta\to\beta)\equiv-3\equiv5
  \pmod8$ through Auckly's identity, independent of F3's truncation. Combined with F2-cert, the $\mathbb Z/8$ gradings of
  both generators (1 and 5) are now exact. That is a consequence of R2b, not of R2 as a whole.
- **Not new topology.** Whether Auckly or others list $\rho(\beta)$ for $\Sigma(2,3,5)$ is to be checked and disclosed.
- **Done the same day:** [R2′](poincare-floer-R2b-rerun-results-2026-12-11.md) passes. ~~Next:~~ a clean re-registration of the controls with the corrected $k=0$ term, and of R2a at $J_K\ge44$ with a window
  that does not cut a degenerate level, if a passing registered record is wanted.
