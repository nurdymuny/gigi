# Registration T1: the triplet in F3, and its symmetry family

Bee Rosa Davis · 10 December 2026 · **Registered before any code for this check is written or run.**

## The question

F3 found four flips on the straight path from $\alpha$ to $\beta$: one at $s=0.499427$, then three together at
$s=0.538890$, at all three truncations. In Chapter 7 I wrote that the three are "almost certainly" one family, held
together by the icosahedral symmetry. This test checks that hypothesis.

## Symmetries of the path

A candidate symmetry acts on a field $A$ on $2I\backslash SU(2)$ by:
- right translation by an element $g$ of the binary icosahedral group, $x\mapsto xg$, which rotates the
  left-invariant frame by the $SO(3)$ image of $g$;
- together with a constant gauge rotation $C\in SO(3)$ of the colour index.

- **For α** (Maurer–Cartan), every $g$ with $C$ equal to the frame rotation is a symmetry. This is the control.
- **For β**, for each of the 60 rotations, the best $C$ is found by orthogonal Procrustes on β's coefficients. $g$
  counts as a symmetry of $\beta$ if the relative residual is below $10^{-6}$. That is the precision of the descent;
  the energy gradient there is $8.5\times10^{-7}$.
- The symmetry group $H$ of the path is the set of such $g$, and it is checked to be closed under multiplication.

## Checks

- **S0, convention control.** With $C$ equal to the frame rotation, every $g$ commutes with $K_\alpha$ to $10^{-10}$
  (J_K = 36). If not, the matrices for the action are wrong, and nothing below is read.
- **S1, symmetry of the path.** Every $h\in H$ commutes with $K_\beta$ to $10^{-6}\,\lVert K_\beta\rVert$.
- **D, degeneracy.** At the bisected crossing $s^*\approx0.538890$, the three eigenvalues of $K(s^*)$ nearest zero
  agree to $10^{-9}$. They also stay within $10^{-9}$ of one another at $s=0.52$, $0.53$, $0.55$ and $0.56$; a
  symmetric family is degenerate along the whole path, not only at the crossing.
- **F, family.** The character $\chi(h)=\operatorname{tr}(V^{\mathsf T}T_hV)$ over the three eigenvectors $V$,
  evaluated on every $h\in H$, is the character of an irreducible 3-dimensional representation of $H$.
  - If $H$ is the full icosahedral rotation group $A_5$, the representation is $T_1$ or $T_2$. On the classes
    (identity, 72°, 144°, 120°, 180°), $T_1$ is $(3,\ \varphi,\ 1-\varphi,\ 0,\ -1)$ and $T_2$ is
    $(3,\ 1-\varphi,\ \varphi,\ 0,\ -1)$, with $\varphi=(1+\sqrt5)/2$.
  - The lone crossing at $0.499427$ is reported with its 1-dimensional character. That is not a gate.

## Gate

**T1 passes** if S0, S1, D and F hold: the triplet is exactly degenerate, and it is one irreducible family of the
path's symmetry group, named.
- If D holds and F fails, the three are degenerate for a reason other than this symmetry.
- If D fails, the "triplet" is three nearby crossings, and the book's sentence is corrected.

This is a diagnostic of F3's crossings. It changes nothing in F3's result.
