# When the Symmetry Yields

Bee Rosa Davis | Davis Geometric | 12 December 2026 | Draft research note

Follow-on to [By Enough, But Not Too Much, v2](https://doi.org/10.5281/zenodo.25068826).

I had already separated two questions: is this still the same twist, and is it still the lowest mode? At the physical sector-4 handoff, the circle symmetry kept Helike's two directions apart from the one rival even when all three had the same eigenvalue. I wanted to know what happens if I give the two equal transverse field coefficients slightly different values. How soon can the modes start to mix?

**The answer is second order.** Charge forbids first-order mixing. At the exact physical tie, the second-order coupling from the rival into the twist plane has certified norm in **[0.167238233212, 0.167238233240]**. This interval is for the coefficient of the squared perturbation, not for a gap measured at a nonzero perturbation.

## What I changed

I fixed the Berger stretch at $t=3$, kept one reduced sector $j=4$, and used the gauge-orthogonal compression of the classical Yang--Mills Hessian. In the orthonormal coframe I took

$$
(M_0,M_1,M_2)=(x\tau_0,(3/2+e)\tau_1,(3/2-e)\tau_2).
$$

At $e=0$ and the tied parameter $x_S$, the two twist lines have charges $-4,+4$ and the rival has charge $0$. The pinned root bracket is

$$
-\frac{1001332}{2848089}<x_S<-\frac{748955}{2130253},
\qquad x_S\simeq-0.351580305250.
$$

I evaluated the bounds over that entire closed bracket as one interval. The charge-zero determinant is degree 13 over $\mathbb Q(\sqrt{3})$; it has opposite endpoint signs and a derivative strictly above zero on the bracket. Checks on the other blocks and on the gauge map account for exactly three modes at the tied eigenvalue. This is the gauge-orthogonal crossing, not the nearby unit-penalty crossing.

## Why there is no term linear in the split

Writing $G$ for the infinitesimal gauge map and $H$ for the Hessian, I used the bordered pencil

$$
B(x,e)=
\begin{pmatrix}
H(x,e)-\lambda_H(x)I & G(x,e)\\
G(x,e)^* & 0
\end{pmatrix}
=B_0+eB_1+e^2B_2,
$$

where $\lambda_H(x)$ is the unsplit twist value. The border enforces the changing constraint $G(x,e)^*v=0$; it is not a gauge penalty. Bordered vectors are normalized by their field components, not by their gauge multipliers.

The split carries charges $\pm2$. One insertion of $B_1$ cannot connect the charges $-4,0,+4$ to each other or act diagonally on them. The whole first-order matrix on the three modes vanishes. At second order, $B_2$ gives a direct contribution and $B_1 B_0^{-1}B_1$ gives the contribution through the other modes, with a minus sign. For the two entries of interest the inverse is on charge $-2$ or $+2$, never on the singular cluster. The gauge derivative belongs in $B_1$.

| Coupling from the rival | Certified modulus |
| --- | ---: |
| Into the charge $-4$ line | [0.118255288776, 0.118255288799] |
| Into the charge $+4$ line | [0.118255288780, 0.118255288796] |
| Into the twist plane, Euclidean norm | **[0.167238233212, 0.167238233240]** |

Both lines contribute, and equally: the rotation by π about axis 1, acting on frame, colour and spin together, is an exact symmetry of the split background. It commutes with B₀, B₁ and B₂, reverses every charge, exchanges the two twist lines and fixes the rival up to phase. So the two moduli are exactly equal, both lie in [0.118255288780, 0.118255288796], and the norm is exactly √2 times either one, in [0.167238233215, 0.167238233238] ([symmetry check](../../research/by-enough-transverse-certificate-20261212/SYMMETRY-RESULTS.md), registered before its code). The norm into the plane is independent of their phases or of a change of orthonormal basis in the plane. The nonzero coefficient tells me the separation by charge does not survive to second order for this split. It does not tell me how large either adjacent gap is at a chosen nonzero $e$. That would require controlling the higher-order remainder and the detuning in $x$. The earlier direct perturbed eigensolves were numerical checks, not those bounds. Nothing here is a statement about a quantum gap.

## Record

- [Pinned physical tie and sign counts](../../research/by-enough-slice-incidence-20261210/RESULTS.md)
- [Floating-point three-mode study](../../research/by-enough-transverse-split-20261212/RESULTS.md)
- [Frozen specification](../../research/by-enough-transverse-certificate-20261212/SPEC.md) and [planted gates](../../research/by-enough-transverse-certificate-20261212/controls-final.json)
- [Certificate, proof details, and replay instructions](../../research/by-enough-transverse-certificate-20261212/RESULTS.md); [exact dyadic bounds](../../research/by-enough-transverse-certificate-20261212/certificate-final.json)

The certificate used 160-bit outward ball arithmetic on one interval, not a parameter grid. Both mechanism removals (the gauge derivative and the intermediate-mode response) failed their designated planted tests. Zenodo v2 is unchanged.
