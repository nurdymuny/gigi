# Lowest Note: the equilibrium force can change the direction of the detuning

**3 December 2026.** The [registered gate](lowest-note-equilibrium-gate-2026-12-03.md)
passed its restricted controls. The full finite equilibrium is held: only one of
the two independent neutral force components is in the saved sourced archive.
See the [receipt](../../research/lowest-note-equilibrium-20261203/receipt.json).

## Move both sides of the detuning

At fixed \(t=3,s=1.15\), in the saved breathing orientation \(h\),
\(\partial_h(4\mu_4)=10.69044\) and the independently differentiated
tree curvature gives \(\partial_h\Omega_C^2=-7.06743\). Thus the derivative of
the bare squared detuning is \(17.75787\), not \(10.69044\). The hand estimate
for the force from the one lowest \(j=4\) cluster checks: \(+2.94781\).
Solving the nonlinear neutral minimum with that cluster alone gives:

| Paper \(g^2\) | Displacement along breathing | Pair squared frequency | Bare breathing squared frequency | Detuning |
|---:|---:|---:|---:|---:|
| 0 | 0 | 5.137519 | 4.898755 | +0.238764 |
| 0.002 | −0.009660 | 5.033935 | 4.967279 | +0.066657 |
| 0.004 | −0.019390 | 4.929583 | 5.036664 | −0.107081 |

Both restricted stationarity residuals are below \(3\times10^{-15}\).
This is the *bare detuning at the cluster-only stationary point*. It is
not a negative dressed excitation, a dressed level crossing, or a
prediction for the full minimum. The numbers omit the cluster curvature
from the reported bare slow frequency.

## The other fast modes matter even to the sign of the force

At the sourced center, the \(j\le12\) **unsubtracted** breathing slope from the
parallel-frame trace is \(-456.904567\), versus \(-456.904249\) from the two
saved centered stencils and Richardson combination. Holding the slice
fixed produces \(-460.991146\) and fails the same gate. The derivative of
the compressed trace uses the ordinary [spectral derivative formula](https://people.orie.cornell.edu/aslewis/publications/96-derivatives.pdf)
in the transported frame. The large raw slope is an oracle for derivatives,
not a finite force.

For the finite force use the archived zeta prescription at \(\mu R=1\).
Refitting the full saved spectra in the breathing direction gives
\(-0.99414\) and \(-0.96586\) in the two archived heat windows, after combining
the two steps. These are fit estimates, not an enclosure. Both have the
opposite sign from \(+2.94781\) for the \(j=4\) cluster by itself. Because the
breathing direction is an eigenvector of the tree neutral Hessian, this gives
a first-order component of displacement along that direction of
\(+0.00315\) to \(+0.00325\) at \(g^2=0.002\) in those two fits, even though the
orthogonal force is not known. It does not specify the two-dimensional
equilibrium or the final detuning.

The missing direction in Euclidean \(m=(M_{11},\sqrt2M_{22})\) coordinates is
approximately \((0.872420,-0.488757)\). The next minimal acquisition is
matched \(+h,-h\) data in that direction at the **same** \(t,s,M_0\), at
the two archived steps. Match the finite subtraction and verify both
components before rebuilding the full \(M_*\) deck. No cutoff sweep is required
to repeat the present check. A common logarithmic rescaling of frequencies
does not make their absolute difference independent of the finite normalization.

## The flat endpoint distinguishes the clusters

At \(s=1,t=3\) the computed \(j=2\) block contains \(4/3\) twice before the
left-multiplicity factor. The \(j=4\) floor is \(2.5108747069\), with no \(4/3\).
This rejects the claim that both are images of the vacuum homogeneous modes.
In fact the gauge map twists the left representation by the adjoint color
spin 1. A zero-vacuum homogeneous mode (left spin 0) can land only in \(j=2\).
A zero-vacuum left spin-1 mode can land in \(j=0,2,4\), by \(1\otimes1=0\oplus1\oplus2\).
The \(j=4\) endpoint floor agrees with the transported breathing frequency
squared \((\sqrt{11}-\sqrt3)^2\). None of this tracks an individual branch
from the flat endpoint across \(1<s\le1.15\); that is a separate test.
