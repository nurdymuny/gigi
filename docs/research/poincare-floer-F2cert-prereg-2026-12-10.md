# Registration F2-cert: the spectral flow θ → α on the Poincaré sphere, as a theorem

Bee Rosa Davis · 10 December 2026 · **Registered before any code for this certificate is written or run.** It follows
F2 ([registration](poincare-floer-F2-prereg-2026-12-10.md), [results](poincare-floer-F3-results-2026-12-10.md)),
which computed $\mathrm{SF}(\theta\to\alpha)=1$ in floating point, with the rooms beyond 120 checked only as evidence.

## The claim

**Theorem (to be certified).** On $\Sigma=2I\backslash SU(2)$ with the round metric, the orientation of the frame
$(X_1,X_2,X_3)$, and $K_a=\begin{pmatrix}0&d_a^*\\ d_a&{*}d_a\end{pmatrix}$ on
$(\Omega^0\oplus\Omega^1)\otimes\mathfrak{su}(2)$: the spectral flow along $a_s=s\,a_\alpha$, $s\in[0,1]$, from the
trivial connection to the Maurer–Cartan connection, counted with Floer's convention at $\theta$ ([FS90] §3, Lemma 3.2),
is exactly **1**.

In this orientation it is Daemi's grading of $\alpha$, $\mu(\alpha)=1$, and Auckly's $\mathrm{SF}(\theta,\alpha)=1$.

## Why a finite certificate suffices

**The decomposition.** Every $a_s$ is left-invariant, so $K_{a_s}$ preserves the Peter–Weyl rooms. On $\Sigma$, room $j$
enters with the Molien multiplicity $m_j$ of $(1+t^{30})/((1-t^{12})(1-t^{20}))$. In room $j$, $K_{a_s}$ is the
finite matrix of F2's construction, with $D_i=\rho_j(X_i)\otimes1+s\,1\otimes T_i$.

**Spectral flow on a finite family.** For a continuous family of finite Hermitian matrices, the spectral flow is the
change in the number of negative eigenvalues between the ends. So
$$\mathrm{SF}(\theta\to\alpha)=\sum_j m_j\big[N^{-}_j(\theta)-N^{-}_j(\alpha)\big],$$
with $\theta$'s kernel counted as positive (Floer's rule). The sum is finite only if almost every term vanishes; that
is what the certificate establishes.

## What must be established

1. **E1, the endpoint spectra in closed form.**
   - **(a)** At $\theta$, room $j$ is three copies of the untwisted operator $S(j)$:
     - $S(0)=\{0,-2,-2,-2\}$;
     - $S(k)=\{\pm\sqrt{k(k+2)}\ (k+1\text{ each}),\ -(k+2)\ (k+3),\ +k\ (k-1)\}$ for $k\ge1$.
   - **(b)** At $\alpha$, room $j$ is unitarily equivalent to $S(j+2)\oplus S(j)\oplus S(j-2)$ (only $S(2)$ for
     $j=0$, and $S(3)\oplus S(1)$ for $j=1$). The reason is that $D_i$ at the Maurer–Cartan connection is the tensor
     representation spin-$j/2\otimes$spin-1, and $K$ depends on the $D_i$ only through the same algebraic formula.

   **How:** a written proof of (b) from the tensor identity. For (a), the classical spectrum of the round $S^3$ (curl
   $\pm(k+2)$ on coexact 1-forms; the exact pairs from the Laplacian $k(k+2)$), cited, together with a written
   representation-theoretic derivation. Both are checked by **exact symbolic computation** (characteristic polynomials
   over $\mathbb Q(\sqrt{\cdot})$, sympy) for every $j\le20$, and against F2's operator numerically for $j\le120$
   (already done in R1-a, to $4\times10^{-12}$).
2. **E2, the counts for every room.** From E1:
   - $N^-_j(\theta)=3[(j+1)+(j+3)]=6j+12$ and $N^-_j(\alpha)=[(j+3)+(j+5)]+[(j+1)+(j+3)]+[(j-1)+(j+1)]=6j+12$ for every
     $j\ge2$;
   - $N^-_0(\theta)=9$ (zero modes counted positive) and $N^-_0(\alpha)=8$.

   Hence $\mathrm{SF}=m_0\cdot1+\sum_{j\ge2}m_j\cdot0=1$. This step is exact arithmetic.
3. **E3, an independent certificate for the finite part.** For every surviving room $j\le60$ (and room 0), certify
   the inertia of $K_\theta$ and $K_\alpha$, that is, the exact count of negative, zero and positive eigenvalues, with
   interval $LDL^{\mathsf T}$ at 200 bits and outward rounding, as in the Floor certificates.
   - The matrix entries ($\sqrt{\cdot}$ from the spin matrices) are entered as intervals.
   - **Gate:** the certified counts equal E2's for every room.

   This checks E1 and E2 by a route that does not use the closed forms.
4. **E4, the crossing in room 0 (secondary, not needed for the count).** Compute
   $\det K_{a_s}\big|_{\text{room }0}$ exactly as a polynomial in $s$. **Hypothesis:** the single crossing is the
   simple root $s=\tfrac12$ (F2 found $0.49999999975$), with the eigenvalue moving from negative to positive.
   Reported either way.

## Gates

- **G-a:** the exact symbolic checks of E1 hold for every $j\le20$, and the written proofs of (a) and (b) are
  complete.
- **G-b:** E2 gives $\mathrm{SF}=1$ in exact arithmetic.
- **G-c:** the interval-certified inertias (E3) equal E2's counts in every room checked, with no eigenvalue in a
  certified window around zero at either end (other than $\theta$'s three, which are certified to be exactly zero).
- **F2-cert passes** if G-a, G-b and G-c pass. E4 is reported, not gated.

## How it will be read

- **A pass** turns F2 from a computation into a theorem: the Floer grading of the Maurer–Cartan connection on the
  Poincaré sphere, derived from the spectrum by exact representation theory, and independently certified for the
  finite rooms.
  - It is not new topology: the value is known (Fintushel–Stern 1990; Auckly 1997; Daemi 2018).
  - It is the instrument's first certified reading.
- **If G-c disagrees with E2 in any room,** the closed forms or the operator are wrong. The discrepancy is reported
  and diagnosed, and nothing is claimed.
- **Lean** is out of scope here. A later step could formalise E2's arithmetic and the tensor identity.

## References

[FS90] Fintushel–Stern, Proc. LMS 61 (1990) 109–137, §3. Auckly, arXiv:math/9712222. Daemi, arXiv:1810.08176,
Example 3.21. F0: [`poincare-floer-F0-conventions-2026-12-10.md`](poincare-floer-F0-conventions-2026-12-10.md).

## Amendment 1 (10 December 2026, before any code)

While drafting the paper's Floer section I found an error in E2 as written. The identity
$N^-_j(\theta)=N^-_j(\alpha)=6j+12$ holds for $j\ge3$, **not** $j\ge2$. At $j=2$ the summand $S(j-2)=S(0)$ has three
negative eigenvalues and one zero, not $(j-1)+(j+1)=4$ negatives, so $N^-_2(\alpha)=23$. This does not change the
claim, because $m_1=m_2=0$: sectors 1 and 2 carry no $2I$ invariant. E2 now reads: equal counts for every $j\ge3$,
$9\to8$ in sector 0, and $m_1=m_2=0$. **G-b** additionally checks $m_1=m_2=0$ from the Molien series in exact
arithmetic. Nothing else changes.

## Amendment 2 (11 December 2026, before any F2-cert code): exact charge blocks replace interval inertia

**What I found before writing code.** The diagonal U(1) charge
$$Q = J_z^{\text{spin}}\otimes1\otimes1 + 1\otimes J_z^{\text{adj}}\otimes1 + 1\otimes1\otimes L_z^{\text{frame}},\qquad J^{\text{adj}}_i=\tfrac i2T_i,$$
with the frame generator acting on the 1-form index the way $J^{\text{adj}}$ acts on $\mathfrak{su}(2)$ and trivially on
$\Omega^0$, commutes with $K_{a_s}$. This was checked numerically at $s=0$, $0.37$ and $1$ for $j\in\{0,1,2,5,12\}$, to
$10^{-10}$. Each room $j$ then splits into charge blocks of size at most 12.

**The new method, exact throughout.**
1. **An integer-friendly basis.** Use the spin basis $g_k=e_k/(c_1\cdots c_k)$, in which $J_+g_k=g_{k-1}$ and
   $J_-g_{k-1}=k(j-k+1)\,g_k$, and the unnormalised spherical bases $(1,\pm i,0)$ and $(0,0,1)$ for the internal and
   frame indices. This is a similarity transform: it preserves characteristic polynomials, and every entry becomes a
   Gaussian rational. The charge operator must come out **exactly** diagonal in this basis, and every nonzero entry of
   $K$ must lie inside a charge block. **That is the exact conservation check; any violation refuses.**
2. **E3, exact instead of interval.** For each block $M$, compute the characteristic polynomial $P(z)=p(z)^2$ of the
   real form $\begin{pmatrix}A&-B\\B&A\end{pmatrix}$ of $M=A+iB$ exactly (FLINT `fmpq_mat`). Because $M$ is similar to a
   Hermitian matrix, every root of $P$ is real, so Descartes' rule counts the positive and negative roots **exactly**.
   The zero multiplicity is the order of $P$ at 0. All counts are halved for $p$. This is done for **every room
   $j\le60$** at $\theta$ and at $\alpha$, not only the surviving ones.
3. **E1, exact.** For every $j\le60$, the product of the block polynomials must equal $q_j(z)^2$:
   - at $\theta$, $q_j=S_j^3$;
   - at $\alpha$, $q_j=S_{j+2}S_jS_{j-2}$ (terms with negative index omitted);
   - here $S_k(z)=(z^2-k(k+2))^{k+1}(z+k+2)^{k+3}(z-k)^{k-1}$ and $S_0=z(z+2)^3$.
   
   This replaces "symbolic for $j\le20$" with an exact identity of integer polynomials up to $j=60$. The written
   tensor-identity argument still covers $j>60$.
4. **E2** is unchanged: $\mathrm{SF}=\sum_jm_j[N^-_j(\theta)-N^-_j(\alpha)]$, with the $\theta$ kernel counted as
   positive. The rooms $j\le60$ are taken from the exact counts of step 2, the rooms $j>60$ from the closed forms. G-b
   also checks $m_1=m_2=0$.
5. **E4, exact.** For room 0, compute $\det K_{a_s}$ as a polynomial in $s$ exactly (charge blocks, with $s$ symbolic).
   Isolate its roots in $[0,1]$, and count exact inertia at rational points either side of each root.

**Gates, restated.**
- **G-a:** step 1's exact conservation check and E1 hold for every $j\le60$, at both ends.
- **G-b:** E2 gives exactly 1.
- **G-c:** step 2's counts equal the closed-form counts in every room $j\le60$, at both ends, with exactly 3 zeros in
  room 0 at $\theta$ and none anywhere else.

E4 is reported, not gated. **The interval-LDL route is dropped. It would certify less than this does.**
