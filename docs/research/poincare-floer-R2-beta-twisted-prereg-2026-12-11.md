# Registration R2: β's spectrum and ρ(β) exactly, from the Galois-twisted rooms

Bee Rosa Davis · 11 December 2026 · **Registered before any β multiplicity, η value or comparison is computed.** Follows
F2-cert ([results](poincare-floer-F2cert-results-2026-12-11.md)), R1 ($\rho(\alpha)=73/15$ exact), F3 ($\alpha\to\beta=-4$
in truncation) and T1.

## The idea

Every flat connection on $\Sigma=2I\backslash S^3$ pulls back to a flat connection on $S^3$. Since $S^3$ is simply
connected, it has the form $g^{-1}dg$ for a map $g:S^3\to SU(2)$ that is equivariant with respect to the holonomy
representation, $g(\gamma x)=\rho(\gamma)\,g(x)$.

Gauge covariance gives $K_{g^{-1}dg}=\mathrm{Ad}(g)^{-1}\,K_\theta\,\mathrm{Ad}(g)$ on $S^3$. So on $\Sigma$, $K_a$ is
unitarily equivalent to the round operator $K_\theta$ acting on $\mathfrak{su}(2)$-valued forms with the twisted
invariance $f(\gamma x)=\mathrm{Ad}\rho(\gamma)\,f(x)$.

By Peter–Weyl, **the spectrum of $K_a$ on $\Sigma$ is $\bigoplus_kS(k)^{\oplus n_k^{\rho}}$, with
$n_k^{\rho}=\dim\big(V_k\otimes\mathrm{Ad}\rho\big)^{2I}$.** Here $S(k)$ is the single-copy round spectrum of F2-cert.

- For $\theta$, $\mathrm{Ad}\rho$ is three trivial lines, so $n_k^\theta=3m_k$.
- For $\alpha$, $\mathrm{Ad}\rho=\mathbf 3$, the standard 3-dimensional irreducible representation of $I$.
- For $\beta$, $\mathrm{Ad}\rho=\mathbf 3'$, its Galois conjugate.

**No explicit $\beta$ field is needed: its whole spectrum is the round spectrum recounted.**

## What is computed

1. **Multiplicities by characters:**
   $$n_k^{\rho}=\tfrac1{120}\sum_{\gamma\in 2I}\chi_{V_k}(\gamma)\,\chi_{\mathrm{Ad}\rho}(\gamma),\qquad
   \chi_{V_k}(\gamma)=\frac{\sin((k+1)\phi_\gamma)}{\sin\phi_\gamma}.$$
   - The sum runs over the nine conjugacy classes of $2I$, with the class sizes 1, 1, 30, 20, 20, 12, 12, 12, 12 and
     angles $0,\pi,\pi/2,\pi/3,2\pi/3,\pi/5,3\pi/5,2\pi/5,4\pi/5$.
   - $\chi_{\mathbf 3}=1+2\cos2\phi$.
   - $\chi_{\mathbf 3'}(\gamma)=\chi_{\mathbf 3}(\sigma\gamma)$, where the Galois automorphism $\sigma$ swaps the
     classes $\pi/5\leftrightarrow3\pi/5$ and $2\pi/5\leftrightarrow4\pi/5$ and fixes the rest.
   - The arithmetic is exact, in $\mathbb Q(\sqrt5)$, with the result required to be a non-negative integer.
2. **Controls, which must pass before any β number is read:**
   - **C-θ:** $n_k^\theta=3m_k$ for $k\le600$.
   - **C-α:** $n_k^\alpha=m_{k-2}+m_k+m_{k+2}$ for $k\le600$. This is the room identity of F2-cert, read through
     Clebsch–Gordan.
   - **C-η:** the twisted-room $\eta$ machinery, run with $n^\theta$ and $n^\alpha$, reproduces R1 exactly:
     $\eta_\theta=-361/60$ and $\eta_\alpha=-23/20$.
   - **C-0:** $n_0^\beta=0$, so $\beta$ has no zero modes, as an irreducible acyclic connection must not.
3. **R2a, β's low spectrum against F3 (gated).** The predicted spectrum of $K_\beta$ is $\bigoplus S(k)^{n_k^\beta}$. Its
   eigenvalues with $|\lambda|\le12$, with multiplicities, must match the numerical spectrum of F3's $K_\beta$ at
   $J_K=36$ (the descended $\beta$ field) to $10^{-3}$, with the same multiplicities.
   - **Specific prediction:** the smallest $|\lambda|$ is the value F3 reported, $5.99996\approx6$.
   - A match shows that the descended field **is** the $\mathbf 3'$ flat connection, by a second invariant
     independent of Chern–Simons and of spectral flow.
4. **R2b, ρ(β) exactly (gated).** $\eta_\beta$ is the Hurwitz-zeta sum of R1 with $n^\beta$ in place of $n^\alpha$
   (quasi-polynomial in $k$, period 60, checked to $k\le1200$). Then $\rho(\beta)=\eta_\beta-\eta_\theta$, as an exact
   rational number.
   - **Prediction.** Auckly's Lemma 1 in R1's form, $\mathrm{SF}(\theta\to a)=8\,\mathrm{CS}^{\text{lift}}(a)+(\rho(a)-3)/2$,
     with $\mathrm{SF}(\theta\to\beta)=-3$ (F3, in our orientation) and $\mathrm{CS}(\beta)\equiv49/120\pmod1$, gives
     **$\rho(\beta)\equiv97/15\pmod{16}$**: $97/15$ for the lift $-71/120$, $-143/15$ for $49/120$, and so on.
   - Any value $\not\equiv97/15\pmod{16}$ means F3's count, the CS value or the method is wrong.
   - The exact value also determines which lift of CS the identity uses.
5. **The consequence, if R2a and R2b pass:** the Floer grade of $\beta$ mod 8, $\mathrm{SF}(\theta\to\beta)\equiv5$, is
   **certified exactly**, independent of F3's truncation. With F2-cert, this gives the full $\mathbb Z/8$ grading of the
   Poincaré sphere's two generators (1 and 5), certified.

## Gates and reading

- **R2 passes** if C-θ, C-α, C-η and C-0 pass, R2a matches, and R2b gives $\rho(\beta)\equiv97/15\pmod{16}$.
- **If R2a fails,** the descended field is not this flat connection, or F3's basis misrepresents it. It is reported
  and diagnosed, and no $\rho(\beta)$ claim is made.
- **If R2b's value is outside the predicted class,** F3's count or the identity's use is wrong. It is reported as
  such.
- **Not new topology.** $\rho(\beta)$ may already be in the literature (Auckly's paper treats $\Sigma(2,3,5)$). I will
  check after the computation and disclose either way.

## References

Auckly, arXiv:math/9712222 (Lemma 1). Fintushel–Stern 1990. Daemi, arXiv:1810.08176. R1:
[`poincare-floer-R1-results-2026-12-10.md`](poincare-floer-R1-results-2026-12-10.md).
