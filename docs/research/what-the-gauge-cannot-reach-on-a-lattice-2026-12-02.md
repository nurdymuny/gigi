# What the gauge cannot reach, on a lattice

Bee Rosa Davis · 2 December 2026 · Research note for Square 3 of
[Helike does not see the gauge; her edges do](helike-does-not-see-the-gauge-2026-12-02.md). The test was
[registered first](the-gauge-observer-on-the-lattice-prereg-2026-12-02.md); [results here](the-gauge-observer-on-the-lattice-results-2026-12-02.md).

**PROVED / COMPUTED / OPEN.**

## Why go to a lattice

On the sphere, Helike's eigenvalue did not move with the gauge-fixing weight $\alpha$. The reason was a counting
argument. A gauge parameter carries charge at most $l+1$, Helike carries $l+2$, so the gauge map cannot reach her.
Her competitors could be reached, and the gauge-fixed reading saw them low, by $c/\alpha$.

The mass-gap programme computes on lattices, not on a sphere with a continuous charge, and a lattice has no $U(1)$
charge to count. If the selection rule is real, it has to be a statement about something a lattice does have. The
question was what that is.

## The answer: representations

What survives on a lattice is its symmetry group. The sphere's charge was just the label of a representation of the
rotation that moved Helike along her circle, so the lattice version should be: **a mode the gauge cannot reach is
one whose representation the gauge parameters do not carry.**

**The theorem (proved).** Let a group $\Gamma$ act on the lattice and its background so that the Hessian $H$ and the
gauge map $G$ commute with it. Call an irreducible representation of $\Gamma$ *gauge-blind* if it occurs in the link
fields but not in the gauge parameters. Then on every gauge-blind isotypic component,
$$
A(\alpha)=H+\alpha GG^*\quad\text{has the same spectrum for every }\alpha,\ \text{and it equals the slice's}.
$$

*Proof.* $G^*$ commutes with $\Gamma$, so it maps a component to the component of the same type among gauge
parameters. There is none, so the component lies in $\ker G^*$ and $GG^*$ vanishes on it. $H$ commutes with $\Gamma$,
so it maps the component into itself, where $A(\alpha)=H=P^*HP$. $\square$

It is the sphere's three-line proof with "charge beyond $l+1$" replaced by "a representation the sites do not carry".
The sphere's version is the special case where $\Gamma$ is the circle and the representations are charges.

## The lattice that makes it clean

For the theorem to bite, the lattice needs a large symmetry group. Helike lives on $S^3=SU(2)$, and $S^3$ has a
regular lattice whose vertices *are* a group: the **600-cell**.
- **Vertices:** its 120 vertices are the binary icosahedral group $2I$.
- **Links:** $g$ and $g'$ are joined when $g^{-1}g'$ lies in the shell $N$ of the 12 nearest elements. That gives
  720 links and 1,200 triangles.
- **Action:** Wilson's, on the triangles, with SU(2) links.
- **Background:** $U_{g\to gh}=h^s$, which runs from the trivial field ($s=0$) to a pure gauge ($s=1$). It is curved
  in between.
- **Symmetry:** $\Gamma=2I\times2I$. The left factor is $g\mapsto kg$. The right factor is $g\mapsto gk^{-1}$ together
  with a colour rotation $\mathrm{Ad}(k)$. It works because $(khk^{-1})^s=k\,h^s\,k^{-1}$.

**Where the gauge-blind modes come from.** By Peter–Weyl, functions on $2I$ split as $\bigoplus_\rho\rho\otimes\rho^*$.
- **Gauge parameters** (sites $\otimes$ colour) carry $\rho\otimes(\rho^*\otimes\mathbf3)$.
- **Link fields** carry one more factor: the right action also permutes the shell $N$, which splits as
  $\mathbf1\oplus\mathbf3\oplus\mathbf3'\oplus\mathbf5$ under the icosahedral group.
- **So the shell is the lattice's extra notch.** It brings representations the sites never carry, just as Helike's
  extra unit of charge put her beyond the gauge range.

## What the computation found

**COMPUTED.** Every claim was registered before anything was built.
- **The rule has content.** Character theory splits the 2,160 link directions into 39 components. **17 are
  gauge-blind, 298 directions in all**, and 22 meet the gauge.
- **The rule holds.** On the gauge-blind components the spectrum is the same at every $\alpha$ from $\tfrac14$ to 128,
  to $10^{-15}$, and equals the slice's. One registered tolerance, on how orthogonal the computed block was to the
  gauge range, failed at one background: $7\times10^{-12}$ against $10^{-12}$. Fresh random splittings gave
  $10^{-13}$ to $3\times10^{-12}$, which is round-off. I have kept the failure as scored.
- **The rest of the gauge theory carries over.**
  - Nesting holds: eigenvalues rise with $\alpha$ and stay below the slice's.
  - The lowest rival that meets the gauge moves as $c/\alpha$, with $c$ predicted by the Schur complement to about
    $10^{-6}$.
- **The critical control.** At the background's critical point, $s_*=\tfrac12$, the gauge directions decouple
  ($HG=8\times10^{-14}$) and every rate $c$ vanishes. Off a critical point the observer moves things; on one it
  cannot move anything.

## The lattice Helike

At every background I tried, **the floor of the whole slice was a gauge-blind mode.**

| $s$ | slice floor | floor gauge-blind? | gauge-fixed floor minus slice floor |
| --- | --- | --- | --- |
| 0.2, 0.8 | $+0.00703$ | yes | $\sim10^{-15}$ |
| 0.35, 0.65 | $-0.04985$ | yes | $\sim10^{-16}$ |

- **The observer cannot hide or create the instability.** At $s=0.35$ the background is unstable. The unstable
  direction is gauge-blind, so no gauge-fixing weight can hide it or create it. That is the reading I would want from
  a lattice computation: the instability is physics.
- **The observer's share at the floor was zero.** On the sphere it was half a unit at Helike's lower edge. The
  difference is instructive. There, the floor *changed hands* at the band's edge, from Helike to a rival that meets
  the gauge, and the observer showed in where the hand-off happened. Here the floor never changed hands, so the
  observer had nothing to move.

## What I take from it

- **The selection rule is about symmetry, not about charge.** On a lattice, "what the gauge cannot reach" means the
  representations the link fields carry and the sites do not. You can list them from a character table before
  building a single matrix.
- **It tells in advance which spectral features are gauge artifacts.**
  - A feature in a gauge-blind representation cannot depend on how the gauge is fixed.
  - Off a critical point, a feature that meets the gauge is read low by $c/\alpha$.
  - At a critical point, nothing depends on it.
- **Helike's band, generalised.** The observer shows only where the floor changes hands between something it cannot
  reach and something it can. On the sphere that happens at Helike's edges. On this lattice it did not happen in the
  family I tried.

## What stays open

- **The engine's lattice.** The production lattice has no symmetry group, so the theorem does not apply as stated.
  Two ways forward: an approximate-symmetry version with a perturbation bound, or a direct mode-by-mode test of
  $\alpha$-independence there.
- **The mirror in $s$.** The spectrum is symmetric under $s\mapsto1-s$ to $10^{-14}$, and the critical point sits at
  exactly $\tfrac12$. I believe it is a gauge equivalence, since $h^{1-s}=h\,h^{-s}$ and $h$ alone is pure gauge,
  but I have not written the proof.
- **A hand-off on the lattice.** A background family in which the floor passes from a gauge-blind mode to a rival
  would be the lattice version of Helike's band edge. It is the place where the observer should show, by a computable
  $c/\alpha$.

## Sources

- **Gauge-parameter independence** of physical quantities in field theory: N. K. Nielsen, *Nucl. Phys. B* **101**
  (1975) 173–188, [doi:10.1016/0550-3213(75)90301-6](https://doi.org/10.1016/0550-3213(75)90301-6). This note's rule
  is a finite, representation-theoretic statement of the same kind, with a selection rule attached.
- **The lattice action:** K. G. Wilson, *Confinement of quarks*, *Phys. Rev. D* **10** (1974) 2445–2459,
  [doi:10.1103/PhysRevD.10.2445](https://doi.org/10.1103/PhysRevD.10.2445).
- **The 600-cell and the binary icosahedral group:** H. S. M. Coxeter, *Regular Polytopes*, 3rd ed. (Dover, 1973).
- **Weyl monotonicity and Cauchy interlacing:** R. Horn and C. Johnson, *Matrix Analysis*, 2nd ed. (Cambridge
  University Press, 2013), Ch. 4.
- **Receipt:** [`research/gauge-observer-20261202/lattice.py`](../../research/gauge-observer-20261202/lattice.py) →
  `lattice.json`.

**Correction (later the same day).** Above, I wrote that the engine's production lattice has no symmetry group. That
is wrong. Its canonical lattices (`cubic`, `cubed_sphere`, the buckyball) all have large symmetry groups; what removes
the symmetry is a generic background. The mode-by-mode test of that case is
[registered here](the-observer-without-symmetry-prereg-2026-12-02.md), with
[results here](the-observer-without-symmetry-results-2026-12-02.md).

**Correction after review (later the same day).** These backgrounds are not stationary points of the action. A
negative slice floor here is a direction of negative curvature at a non-critical field. It is not the instability of
a solution, and "a lattice Helike" overstates it: at the sampled backgrounds the blind eigenvalue is the floor and does
not move with the penalty. The $s\mapsto1-s$ mirror is now proved (vertex inversion followed by a gauge transformation;
*What the Gauge Cannot Reach*, v0.3, Proposition on the exact reflection).
