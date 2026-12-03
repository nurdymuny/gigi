# Positive x loses gauge-invariantly: proof and registered checks

Bee Rosa Davis · 2 December 2026 · Pre-registration of a proof and its numerical checks, committed before the
checks are run. Follows [Does positive x lose gauge-invariantly? Results](does-positive-x-lose-gauge-invariantly-results-2026-12-02.md).

## Statement

**Theorem C.** Let $t>0$, $y\in\mathbb R$ and $x>0$. There is an explicit $l_S(x,y,t)<\infty$ such that, for every
$l\ge l_S$, the twist is not the floor of sector $j=2l$ of the gauge-invariant Hessian $S$ (the Hessian on the orbit
space). In particular, for $x>0$ the twist is not the floor of every sector of $S$. *By Enough*'s *x > 0 loses* is
gauge-invariant.

The setting and notation are those of *By Enough*:
- the charge-$q$ block rows $D(m,a)$ and the ladder couplings through $\Omega_\pm$ (its Lemma on blocks);
- the twist eigenvalue $\lambda_{2l}$;
- the trial state $e=e_-$ of weight $m=l$ and type $a_e=(1,-1)$, of charge $l$.

## Proof

**Step 0 (the paper's identity).**
$$
\langle e,(H+GG^*)e\rangle-\lambda_{2l}=\Phi(l),\qquad
\Phi(l):=-\frac{8lx}{\sqrt t}-4\sqrt t\,x+4y^2-\frac{8x}{\sqrt t},
$$
and $\lVert G^*e\rVert^2=y^2$ (both proved in *By Enough*).

**Lemma A (the gauge map is bounded below on charge $l$).** Let $\sigma_l$ be the smallest singular value of $G$ on
the gauge parameters of charge $l$. Then
$$
\sigma_l\;\ge\;\underline\sigma_l:=2\sqrt{\min\!\big(l+l^2/t,\;3l-1+(l-1)^2/t\big)}-\sqrt{x^2+2y^2}.
$$

*Proof.*
- **The splitting.** $G\xi=(\rho(e_i)\xi/\sqrt{g_i}+\operatorname{ad}(M_i)\xi)_{i}$, with metric $g=(t,1,1)$. Write
  $G=D+\mathrm{Ad}$.
- **The derivative part is exactly diagonal.** $D$ acts on the $V_j$ factor only, and
  $D^*D=\sum_i\rho(e_i)^*\rho(e_i)/g_i=4\big(J_0^2/t+J_1^2+J_2^2\big)=4\big(l(l+1)-(1-\tfrac1t)J_0^2\big)$, using
  $\rho(e_a)=-2iJ_a$. It is diagonal in $m$.
- **Which weights appear.** A gauge parameter of charge $l$ has gauge charge $c_g\in\{0,1\}$ and weight
  $m=l-c_g\in\{l,l-1\}$; $c_g=-1$ would need $m=l+1>l$. So $D^*D$ has eigenvalues $4(l+l^2/t)$ and
  $4(3l-1+(l-1)^2/t)$ there.
- **The background part is bounded.** $\lVert\mathrm{Ad}\,\xi\rVert^2=\sum_i\lVert\operatorname{ad}(M_i)\xi\rVert^2
  \le(x^2+2y^2)\lVert\xi\rVert^2$, since $\lVert\operatorname{ad}u\rVert\le\lVert u\rVert$ in su(2).
- **Weyl's inequality for singular values** gives $\sigma_{\min}(D+\mathrm{Ad})\ge\sigma_{\min}(D)-\lVert\mathrm{Ad}\rVert$.
  $\square$

So $\underline\sigma_l=2l/\sqrt t+O(1)$.

**Lemma B (projecting costs little).** Let $\Pi$ project onto $\ker G^*$, $g=(I-\Pi)e$, and $\varepsilon=y/\underline\sigma_l$.
Suppose $\underline\sigma_l>0$ and $\varepsilon<1$. Write $Ae=\lambda_e e+r$ with $A=H+GG^*$, $\lambda_e=\langle e,Ae\rangle$
and $r\perp e$. Then
$$
\frac{\langle\Pi e,H\Pi e\rangle}{\lVert\Pi e\rVert^2}-\lambda_e\;\le\;\Theta(l):=\frac{2\varepsilon\,\lVert r\rVert+\varepsilon^2\,\lVert A-\lambda_e\rVert_{(l)}}{1-\varepsilon^2},
$$
where $\lVert\cdot\rVert_{(l)}$ is the operator norm on the charge-$l$ block.

*Proof.*
- **The gauge component is small.** $g$ lies in the gauge range of charge $l$, so
  $\lVert g\rVert\le\lVert G^*e\rVert/\sigma_l\le\varepsilon$.
- **$H$ and $A$ agree on the projection.** On $\ker G^*$, $GG^*=0$, so $\langle\Pi e,H\Pi e\rangle=\langle\Pi e,A\Pi e\rangle$.
- **Expand.** With $\langle g,e\rangle=\lVert g\rVert^2$ and $\lVert\Pi e\rVert^2=1-\lVert g\rVert^2$,
  $\langle\Pi e,A\Pi e\rangle-\lambda_e\lVert\Pi e\rVert^2=-2\,\mathrm{Re}\langle g,r\rangle+\langle g,(A-\lambda_e)g\rangle$.
- **Bound the terms** with Cauchy–Schwarz. $\square$

**The rows make $\Theta$ explicit.**
- **$\lVert r\rVert$.** At the top weight, the column of $e$ has the same-weight couplings $C_{a',a_e}$ ($a'\ne a_e$),
  which do not depend on $l$, and the couplings to weight $l-1$, $2\sqrt{2l}\,(\Omega_+)_{a',a_e}$. Raising is zero at
  the top. So
  $$\lVert r\rVert\le\lVert C_{\cdot,a_e}\rVert_{\rm off}+2\sqrt{2l}\,\lVert(\Omega_+)_{\cdot,a_e}\rVert .$$
- **$\lVert A-\lambda_e\rVert_{(l)}$.** The charge-$l$ block holds weights $m\in\{l,l-1,l-2\}$. Its diagonal
  $D(m,a)-\lambda_e$ is **linear** in $l$: the $l^2$ terms of $(w_a-2m/\sqrt t)^2$ and $4(l(l+1)-m^2)$ cancel against
  $D(l,a_e)$. Its off-diagonal is $C$, plus ladders of size $2\sqrt{2l}$ and $2\sqrt{2(2l-1)}$ times entries of
  $\Omega_\pm$. A maximum absolute row sum bounds it by $\alpha l+\beta\sqrt l+\gamma$, with explicit $\alpha,\beta,\gamma$.
- **So $\Theta(l)=O(l^{-1/2})$.**

**Proof of Theorem C.**
- **Rayleigh.** The twist is in $\ker G^*$, with the same eigenvalue in $S$ (Theorem 1 of the gauge note). $\Pi e$ lies
  in $S$'s charge-$l$ block, which is not the twist's. So the lowest non-twist eigenvalue of $S$ in sector $2l$ is at
  most the Rayleigh quotient of $\Pi e$.
- **The bound.** That gives a slice gap of at most $\Phi(l)+\Theta(l)$.
- **The limit.** For $x>0$, $\Phi(l)\to-\infty$ linearly and $\Theta(l)\to0$. Let $l_S$ be the smallest $l$ (in
  $\tfrac12\mathbb Z$) with $\underline\sigma_l>0$, $\varepsilon<1$ and $\Phi(l)+\Theta(l)<0$ at all $l'\ge l$. $\square$

## What is computed (checks, not part of the proof's logic except where stated)

The block data $w$, $C$ and $\Omega_\pm$ come from `scripts/ricci_su2_exact_edge.py`'s symbolic rows, which *By Enough*
verified against the full sector spectra. The constants $\alpha,\beta,\gamma$ and the column norms are read from those
rows at each $(x,y,t)$. For "all $l$", the proof needs only these finitely many numbers, together with the stated
$l$-dependence.

- **K0 (the rows reproduce the paper).** $D(l,a_e)-\lambda_{2l}=\Phi(l)$ to $10^{-10}$ relative at the test points,
  for $l\in\{1,\dots,40\}$.
- **K1 (Lemma A is never violated).** At the five $(t,y)$ points of the previous test, $x\in\{0.05,0.1,0.2,0.5,1\}$ and
  $j\in\{2,4,\dots,80\}$: $\underline\sigma_l\le$ the computed smallest nonzero singular value of $G$ on the charge-$l$
  block. Here a failure would be an error, not a finding.
- **K2 (the bound holds where we can compute).** At every (point, $j$) of the previous test's scans, with
  $1\le j\le80$ and $\varepsilon<1$: the computed lowest non-twist slice eigenvalue minus the twist is at most
  $\Phi(l)+\Theta(l)$, using the computed $\Theta$. A failure would be an error.
- **K3 (the explicit $l_S$).** Report $l_S$ at the informative points and compare it with the observed first undercut.
  The prediction is $2l_S\ge j_S$, since the theorem's sector is sufficient, not necessary. At $(8,\sqrt8,0.1)$, where
  $j_S=70$, the prediction is $2l_S\ge70$, with $l_S$ finite and computed.
- **K4 (rates).** On $l\in[10,40]$, fitting $\lVert r\rVert$ against $l$ gives an exponent $\le0.55$ and
  $\Theta(l)\to0$ ($\Theta(40)<\Theta(10)$).

**What would count against me.** Any K0 to K2 failure: the proof's ingredients would not be what I said. A K3 case with
$2l_S<j_S$ would contradict the theorem, since the theorem would then promise an undercut the computation does not see.

Results will go in a separate note.
