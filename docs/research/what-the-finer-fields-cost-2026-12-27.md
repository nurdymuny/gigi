# What the finer fields cost

27 December 2026. [The Lowest Note, 407-page working revision](../papers/ym-theory-statement/2026-12-27/the-lowest-note.pdf) | [Source, checks and inventory](../papers/ym-theory-statement/2026-12-27/)

Suppose I keep the same three excitations and give the field twice the spatial resolution. How far do the three energies move? I need the **sum of the absolute changes**, because a cancellation between successive refinements could make the last answer look stable while the intermediate errors keep accumulating.

There are two measurements here. If I subtract the same number from all three energies, I can still tell which one is lowest. I cannot tell whether all three have moved together towards the vacuum. That second question is why I need a way to set the unit of time independently of the levels I am trying to predict.

The result of this revision is a bound for **both** motions at second order, for a specified matching of the spatial Hamiltonian. The order of the limits is part of the result. It does not yet give uniform control at a fixed nonzero coupling.

## 1. The static question

[The previous revision](../papers/ym-theory-statement/2026-12-26/) ends its sign argument at B.50. The [complex-ray calculation](the-tower-on-the-complex-ray-2026-12-26.md) estimates a weighted integral near $0.034$, against a sufficient allowance of $840$. The grouped norm was about $0.19$ against $27.7$. Those are numerical estimates with an extrapolation near zero. A small reading at finitely many radii is not a bound on the integral.

Appendix B, pp. 147-259, develops the following distinctions.

* **B.51-B.60.** Contour and weighted estimates give sufficient tests, including a division of the ray into a small-radius part and a remaining part. One need not estimate a whole annulus by its largest value.
* **B.61-B.78.** As the radius $r$ shrinks, looking at any fixed list of spins misses contributions moving through the sum. The two scales are $N$ of order $r^{-1/2}$ and $r^{-1}$. Matching the estimates in between gives an error of order $\sqrt r(1+|\log r|)$. The constant matters if a particular radius is to be covered.
* **B.79-B.90.** The explicit endpoint argument reaches $10^{-140}$. After separating the low term $|W+U_2|<0.475$ and the far tail, a sufficient remaining estimate for the **first** inequality of B.60 is

$$
\left|\sum_{N\ge3,\ Nr<1024}U_N\right|\le1.5234
\qquad(10^{-140}\le r\le 3/250).
$$

The absolute value is outside this sum. I have not established the needed cancellation on that interval. The proved ranges for $D(t)<0$ remain $1<t\le(179/71)^2$ and $t\ge5\cdot10^{303}$. [The large-stretch readings](the-tower-at-large-stretch-2026-12-26.md) are a different kind of evidence.

The sign of a static anisotropy at every stretch is not a prerequisite for controlling the low energies at one specified stretch. The rest of this note concerns Statement 35, H2, at $t=3$.

## 2. Which errors have to be paid?

**Appendix D.1-D.17, pp. 269-322.** I use the unsourced $\mathrm{SU}(2)$ problem. Local one-loop matching cancels a common logarithm in the specified prescription. This does not give a cutoff-independent bound on an undressed vacuum derivative: its squared norm can grow linearly with the cutoff. A count of low states, a ratio of thermal traces and a signed difference of vacuum and excited responses give ways to formulate the missing exclusion estimate. They do not establish it for the physical interaction. The comparison in D.16 explains why even the whole list of free frequencies need not exclude another low state in an interacting problem. It is not a counterexample for the Berger Hamiltonian.

**D.18-D.23, pp. 323-333.** The proper-time coefficient has summable changes. A change of proper time is not yet a refinement of space. For the latter, put the three proposed fine states in one block $X$, the remaining excited directions in $Z$, and the coupling between them in $Y$. Subtract the vacuum energy first. Write $D_m$ for the old three energies in the transported basis. The two tasks are

$$
 Z\ge (b_m-0.03v\,2^{-m})I,\qquad
 d_m(g)=\|X-D_m\|+\|(Z-c_*I)^{-1/2}Y\|^2,\qquad
 \sum_m d_m(g)\le Cg^2 .
$$

These are (D.57) and (D.58), with the initial bounds and thresholds in D.22. The first keeps other levels out. The second pays for the displacement of the three levels and the energy they can lose by mixing with the others. Leakage into a very expensive direction costs less than the same leakage into a nearby one.

**D.24-D.34, pp. 334-362.** Simply copying a coarse field can have the wrong electric cost. Minimization in the new directions identifies the response needed to recover the excess. The energy norm, the ordinary norm and the signed change after subtracting the vacuum answer different questions. The semigroup representation isolates a summable residual under a complement bound. The four-path calculation gives an exact nonlinear comparison with additional locking hypotheses. Those hypotheses cannot be transferred to the physical mesh by counting the paths.

## 3. A refinement of the actual geometry

**D.35-D.38, pp. 363-373.** The spatial regulator uses dyadic tetrahedra on the Berger sphere. The mass matrix is part of the Hamiltonian (D.102). The corrected Whitney construction uses the homogeneous coframe in both the energy and the metric. The two lowest spatial frequencies are $v=1/\sqrt3$. In the free singlet problem the three pair states sit at $2v$ and the next excitation lies above $7v/3$ on sufficiently fine meshes. This is a free exclusion, not (D.57) for interacting fields.

**D.39-D.43, pp. 374-387.** The one-fast contribution at degree two is $O(h^2)$. Up to a common scalar and an $O(h)$ error, the three-state correction in the stated basis is

$$
 S_{\rm hom}=\operatorname{diag}(-16/3,0,0).
$$

This decides the relative shifts at this order. It leaves the total variation of that common scalar to be controlled. In particular, measuring the splitting more accurately cannot by itself settle this question.

## 4. Measuring the common shift independently

**D.44-D.49, pp. 388-404.** I drive a transverse background at squared frequencies $x_1=1/16$ and $x_2=1/9$. Neither is the frequency squared $v^2=1/3$ at which the answer is needed. In the indicated slice and ordering, the two-fast response, including the velocity vertex, has the form

$$
 r_h(x)=u_h+xw_h-x^2 T_h(x).
$$

Two readings determine an affine correction in $x$. They cannot determine the last term. The estimate that matters is the uniform power-rate comparison of that last term on the frequency interval. Matching to the proper-time response at $\sigma=h^2$ then gives, for $h_m=h_0 2^{-m}$,

$$
 \widetilde S_h=S_{\rm hom}+8vG_{h^2} I_3+O(h^{1/10}),
 \qquad
 \sum_{m\ge M}|\gamma_{h_{m+1}}-\gamma_{h_m}|
 \le \sum_{m\ge M}d_m^{(2)}\le C h_M^{1/10}.
$$

Here $\gamma_h$ is the common correction and $d_m^{(2)}$ is the degree-two cost. Changing the two probe points within the stated prescription changes the clock coefficient by a sequence of finite variation. For bare unit speed the separate unresolved test is finite variation of $u_h/v^2+w_h$. This background prescription is not an identification with the physical observable in Appendix C.

## 5. Where the proof stops

The result reads

$$
 \sup_{N\ge M}\lim_{g\downarrow0}
 \sum_{m=M}^N d_m(g)/g^2\le C h_M^{1/10}.
$$

I take the derivative on each finite mesh before asking for a bound independent of the last mesh. To use (D.58) I need one nonzero physical coupling that works on **all** the meshes. That requires a stable calibration beyond its Taylor coefficient and a bound on the accumulated higher-order costs of the dressed lifts. The interacting complement in (D.57) and transfer to the continuum target remain separate requirements.

This revision adds mathematical arguments. The [archived data](../papers/ym-theory-statement/2026-12-27/evidence/) and [finite checks](../papers/ym-theory-statement/2026-12-27/checks/) document their stated inputs; they are not numerical tests of the fixed-coupling claim. No conclusion about the continuum mass gap follows from the second-order bound alone.
