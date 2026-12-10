# Registration F2: the spectral flow from θ to α on the Poincaré sphere

Bee Rosa Davis · 10 December 2026 · **Registered before any code for this measurement is written or run.** It follows
[the specification](poincare-floer-target-spec-2026-12-10.md) and [F0](poincare-floer-F0-conventions-2026-12-10.md).

## The prediction, from the literature and computed in advance

**The grading convention** (Fintushel–Stern 1990, §3, pp. 118–120; [FS90]).
- The grading of an irreducible nondegenerate flat connection $\alpha$ is $\mu(\alpha)=\mathrm{SF}(\theta,\alpha)$
  mod 8.
- The spectral flow is "the net change in the number of eigenvalues from negative to positive" of
  $K_a=\begin{pmatrix}0&d_a^*\\ d_a&{*}d_a\end{pmatrix}$ on $(\Omega^0\oplus\Omega^1)\otimes\mathfrak{su}(2)$, along
  any path of connections from $\theta$ to $\alpha$.
- At $\theta$, which has a 3-dimensional kernel, Floer counts "the net number of eigenvalues which change value from
  less than $-\delta$ at $t=0$ to greater than $\delta$ at $t=1$". In particular $\mathrm{SF}(\theta,\theta)=-3$ (mod 8),
  and $\mu(\alpha)=-\mathrm{Index}(\alpha,\theta)-3$ (Lemma 3.2).

**The value**, from [FS90] Theorem 3.9: $\mu(\alpha)=-R(e)-3$ (mod 8), with $R(e)$ given by (3.8).
- For $\Sigma(2,3,5)$, $a=30$. The two irreducible representations have rotation numbers $(1,1,1)$ and $(1,1,3)$, so
  $e=\sum_i l_i\,a/a_i=31$ and $43$.
- $e^2/4a\equiv1/120$ and $49/120$ (mod 1). These are my measured CS values of $\alpha$ and $\beta$, which identifies
  $\alpha\leftrightarrow e=31$ and $\beta\leftrightarrow e=43$.
- Evaluating (3.8) at 40 digits gives $R(31)=65$ and $R(43)=125$, both exact integers. So, in [FS90]'s orientation,
  $$\mu(\alpha)=4,\qquad\mu(\beta)=0 .$$
- **Agreement.** This matches Saveliev's $I_*=\mathbb Z_{(0)}\oplus\mathbb Z_{(4)}$. Under Floer duality,
  $\mu_{-\Sigma}=-3-\mu_\Sigma$, these become $(1,5)$, which is Daemi's assignment for $\Sigma$. Three sources, one
  picture.

**The orientation is not yet fixed.** My CS sign was calibrated so that $\alpha$ reads $+1/120$, so it does not tell
me which orientation my $S^3/2I$ carries relative to [FS90]. The prediction is therefore two-valued, tied to
orientation:
$$\mathrm{SF}(\theta,\alpha)\equiv4 \text{ ([FS90]'s orientation)}\quad\text{or}\quad 1 \text{ (the reverse)}\pmod 8 .$$
- Six of the eight residues fail.
- A pass also tells me which orientation my space carries. That is then fixed for F3.

## What is computed

**The space and the operator.**
- The round $S^3=SU(2)$ with the left-invariant frame of `e03b_sectors.py` ($[e_i,e_j]=2e_k$), quotiented on the left
  by $2I$, with $t=1$.
- The orientation is that of the frame $(e_1,e_2,e_3)$, and $*$ is the Hodge star of that orientation.
- $K_a$ as above, with $d_a$ the covariant derivative of the connection $a$ on the trivial $\mathfrak{su}(2)$ bundle.

**The path.** The homogeneous segment $a_s=s\,a_\alpha$, $s\in[0,1]$, from $\theta$ ($s=0$) to $\alpha$ ($s=1$).
- $a_\alpha$ is the Maurer–Cartan connection ($M_\theta=I$, $A_i=2e_i$ in builder units). It is flat, and its
  holonomy is the inclusion $2I\subset SU(2)$.
- Every $a_s$ is left-invariant, so $K_{a_s}$ preserves the Peter–Weyl sectors.
- Only the sectors with $2I$-invariants survive on $\Sigma$: $j=0,12,20,24,30,32,36,40,42,44,48,50,52,54,56,60,\dots$,
  with Molien multiplicities.
- In sector $j$, $K_{a_s}$ is a finite matrix of size $12(j+1)$, whose entries are polynomial in $s$.

**The count.**
- In each surviving sector $j\le J$, count the net number of eigenvalues crossing from negative to positive over
  $s\in(0,1]$, with the sector's Molien multiplicity. Crossing points are found as the roots in $s$ of
  $\det K_j(s)$, and their direction from the sign change.
- **The θ rule, as Floer.** The kernel of $K_\theta$ (expected: the 3 constant gauge directions in sector 0) counts as
  positive at $s=0$. A kernel eigenvalue that moves negative counts $-1$, and one that moves positive counts $0$.
- **The cut-off.** $J=60$ for the count. For $j>60$, report the smallest $|\lambda|$ over $s\in[0,1]$ in every
  surviving sector up to $j=120$, as evidence of no crossings there. This is not yet a proof; a Weitzenböck bound
  for the tail is future work, registered separately.

**Controls, which run first and must pass before the count is read.**
- **C1, the θ kernel.** At $s=0$, $K_\theta$ has exactly 3 zero eigenvalues (sector 0), and no others in any sector
  $j\le60$.
- **C2, the round spectrum.** At $s=0$, the nonzero eigenvalues of $K_\theta$ in each sector match the known spectrum
  of $d$ and ${*}d$ on the round $S^3$ (eigenvalues of ${*}d$ on coexact 1-forms $\pm(k+2)$ in the radius-1
  normalisation), scaled to my frame's normalisation, which is stated in the receipt.
- **C3, flatness and nondegeneracy at α (F4, at α).** $F_{a_\alpha}=0$ to round-off, and $K_{a_\alpha}$ has no kernel
  in any sector $j\le60$.
- **C4, the adjoint.** $K_{a_s}$ is symmetric in each sector, to round-off, for 11 values of $s$.

## Gate

**F2 passes** if the counted spectral flow is $\equiv4$ or $\equiv1 \pmod 8$, with C1–C4 passing. It is reported with:
- the orientation it implies;
- every crossing point $s_k$ and its sector;
- the tail evidence for $60<j\le120$.

**F2 fails** if the count is any other residue, or if a control fails. The count is then reported as measured, and
the failure is diagnosed in the open: operator, normalisation, θ rule or orientation.

## How it will be read

- **A pass** means the Helike-style sector machinery reproduces a Floer grading of the Poincaré sphere, from the
  spectrum alone. It is not yet certified: certification needs interval enclosures of the crossings and a proven
  tail bound. Those are F2-cert, registered later.
- F3 (the relative grading $\alpha\to\beta$, $\equiv4$ mod 8 in every convention) remains the primary gate. It uses
  the orientation F2 determines.
- Nothing here claims anything new about topology. The values are known; the route is new.

## References

- [FS90] R. Fintushel and R. Stern, *Instanton homology of Seifert fibred homology three spheres*, Proc. London Math.
  Soc. (3) 61 (1990) 109–137; §3, Lemma 3.2, eq. (3.8), Theorems 3.7 and 3.9.
- Saveliev, arXiv:math/9701211, Theorem 1 and §4. Daemi, arXiv:1810.08176, Example 3.21.
