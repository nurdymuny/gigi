# The ends were doing some of the work

### What the plasma calculation taught me to look for in the disk

Bee Rosa Davis · 7 December 2026 · Research note · Draft

**FELT / PROVED / COMPUTED / STRUCTURAL / OPEN.** A note beside
[*By the Length of Its Ends*](https://doi.org/10.5281/zenodo.24950842), not a replacement for it. The new result is
one more term for the two-dimensional hyperbolic disk. The reason I care about that term starts somewhere else:
with a pressure calculation I could not make agree with itself.

## I thought I needed a finer mesh

I was looking for the first displacement that could lower the energy of a cylindrical plasma. Near the resonant
surface, where the twist of the field matches the helical disturbance, the shape looked packed into a sliver.
Ordinary distance made the interesting part almost disappear. I started counting distance by equal steps of
magnification instead. After removing a known amplitude factor, the narrow layer looked like a long interval,
with something like a broad half-wave on it. I could see the shape. I still could not explain what the numerical
threshold was doing.

My first instinct was to give the computer more points. That is why the comparison with *Reading the Curve*
matters to me. When I changed how I reconstructed curvature there, I was not giving the calculation new
measurements. I was giving it a different way to read the measurements it already had. Here there was a more
specific version of the same question. Am I drawing straight pieces of the physical displacement in ordinary
radius, or straight pieces of the rescaled envelope in log distance? They are not the same trial shapes between
the nodes. A straight segment in one description need not even be straight in the other.

**PROVED (frozen-grid control).** Interpolating the physical displacement on the log-spaced grid raises the
frozen edge by a term that starts at $3h^2/64$, where $h$ is the log-grid spacing. At a fixed $h$, lengthening
the interval will not get rid of it. Interpolating the envelope with its matching mass matrix keeps the frozen
edge at $1/4$. The paper checks this against the observed spacing discrepancy. The point is not that
coordinates changed the continuum energy. They did not. I changed which curves I let the discrete calculation
draw, and that changed what the calculation charged for.

## Then I noticed I had changed what the ends could do

Even after sorting out the representation, I was comparing a prediction where the two sides shared a central
value with a mesh calculation that pinned them both to zero at the cutoff. They had the same interior and the
same cutoff location. I had let that persuade me they were the same problem. When I matched the end rule as
well, the prediction came back without moving the cutoff or refining the rest of the mesh.

That is where the question changed for me. Instead of asking only how far apart the ends were, I asked what
they allowed the wave to do. At a yielding end the threshold profile can still have height where I stop the
physical interval. Carry its nearly straight part on until it hits zero. That point is not a new wall. It
tells me how much room the wave behaves as if it has. In the symmetric frozen comparison, the shared node's
even response has slope-to-height coefficient $3/16$, giving an added log length of $16/3$. The actual
outer arms are unequal. That clean number tells me what to look for; it does not replace the two-trace
calculation.

**COMPUTED.** On the published held-out comparison, six end-based forecasts are within about $2.4$ to $4.6$
parts per million of the corresponding numerical mesh results, measured relative to the forecast *pressure
excess*, not the total pressure.

**PROVED (computer-assisted, at a fixed cutoff).** A different test asks whether any allowed displacement
can go unstable sooner. It brackets first onset over the continuous form domains at the stated cutoff for the
three registered harmonics. Both inner rules put them in the order $102,101,98$; the shared node lowers all
three onsets. That is not a claim about the omitted harmonics or the uncut cylinder. It is also not something
the six close forecasts could prove on their own.

## The disk let me read the phase instead of fitting the leftover

The plasma arm and the far-out radial equation of a hyperbolic disk have the same limiting half-wave
calculation after their respective baselines are removed. They do not have the same physical spectrum.
The disk is where I can read the phase from the exact regular solution and keep track of what each term does.

The centre-regular threshold envelope has a straight continuation that reaches zero at $-2\log 2$. The
outer Dirichlet wall is still at $R$. The first reading is therefore $W=R+2\log 2$: something at the centre
changes how much radial room the wave sees without adding a strip of disk. Kristály's work already gives the
early large-radius terms; Park gives the shifted radius and the Gamma ratio for the radial phase. The line
of work in my paper is to carry that phase farther and see what the finite-radius reading gains from it.

The review of v1.0 gave me a useful next square. The saved disk roots still had a small remainder after the
terms I had printed. Rather than fit that remainder, I went back to the same Gamma phase. For the disk,
with $k^2=\lambda_1-1/4$, its beginning is

$$
\delta(k)=(2\log 2)k-2\zeta(3)k^3+6\zeta(5)k^5-18\zeta(7)k^7+O(k^9).
$$

**PROVED (draft derivation).** Absorb the linear term into $W$. At the first Dirichlet root the phase is near
$\pi$, and the radial tail is exponentially small. The negative seventh-power phase makes the wave number a
little larger: it adds $18\zeta(7)\pi^7/W^8$ to $k$. Multiplying that by twice the leading wave number $\pi/W$
when I square gives the new eigenvalue term,

$$
+\frac{36\zeta(7)\pi^8}{W^9}.
$$

The [proof draft](../papers/by-the-length-of-its-ends/drafts/disk-w9/disk-w9-draft.pdf) checks the series
inversion and leaves a remainder of $O(W^{-10})$. Nothing through $W^{-8}$ changes. This is not another
constant added to the radius. The intercept is the same; I am keeping one more piece of how the centre
responds once $k$ is nonzero.

## I used the roots we already had

**COMPUTED, from saved data.** Subtract the leading shifted term $\pi^2/W^2$ from $\lambda_1-1/4$ and multiply
the remainder by $W^5$. Call this $S$. Below I report the saved $S$ minus the prediction, so a positive
sign means the prediction is low. The same three roots go in both columns. The published unbracketed
calculation at $R=160$ had found a higher zero. That miss stays in the record; the published bracketed
first-root check is what goes in this table.

| Radius $R$ | Residual through $W^{-8}$ | Residual through $W^{-9}$ | Reduction in absolute error |
| ---: | ---: | ---: | ---: |
| 40 | $+0.095634291$ | $-0.021770631$ | $4.39\times$ |
| 80 | $+0.007117664$ | $-0.000733018$ | $9.71\times$ |
| 160 | $+0.000484078$ | $-0.000023667$ | $20.45\times$ |

I like that the signs are all still visible. Adding the term does not put the answer exactly on the saved
value. It takes a small underestimate and makes it a smaller overestimate at all three radii. The proof says
which term goes there. The table says how much it buys on the checks we already had. It does not prove the
order of the remainder, and it is not a certified bound at one of these radii. No new roots and no fitted
coefficients went into it.

## Where this sits in the rest of the work

**STRUCTURAL.** In [*The Observer in the Equation*](the-observer-in-the-equation-2026-12-02.md) I was trying
to say that a reading is part of the experiment. Here I can be more specific about what can change. A
coordinate change with the same physical problem cannot create a new onset. A change in what the discrete
trial curves can represent can move the numerical answer. A different end rule changes the allowed shapes,
so it can move the answer in the *continuous* problem. If I put all three under the word "observer" without
separating them, I miss what this calculation actually taught me.

[*Reading the Curve*](https://doi.org/10.5281/zenodo.24386756) gives me the first discipline: hold the
information fixed and see what the reconstruction adds. [*By Enough*](../papers/by-enough/) and
[*The Six Shapes of the Small Room*](https://doi.org/10.5281/zenodo.24658553) give me the second: finding an
exact or convincing shape is not the same thing as showing that nothing lower is allowed. Here that is the
difference between forecasting an envelope and certifying first plasma onset. These are different operators
and theorems. What carries over is the habit of asking what would have to be held fixed before calling the
two readings the same.

The connection I want to keep is this: a local equation can tell me how the wave moves at each step and
still leave open what the whole shape is allowed to do. In the disk I can name what closes the calculation:
the phase from the centre plus the phase accumulated on the interval must land at the first Dirichlet zero.
That is a boundary-matching condition, not a holonomy claim or a new argument about Yang-Mills. But it is
the same question I keep asking: once every small piece makes sense, what makes the whole thing fit?

## The next square

**OPEN, not registered.** I would derive the next coefficient before asking for more radii, then set the
first-root bracket and the quantity to compare before looking at the new values. I would keep the two
questions separate: how far the exact disk phase can take the expansion, and how far a comparable
calculation can go when both plasma arms are unequal. I have not transferred the disk error estimate to
the plasma. For now this is a draft alongside v1.0, not a correction to the deposit.

## Receipts and sources

- [Draft proof and comparison](../papers/by-the-length-of-its-ends/drafts/disk-w9/disk-w9-draft.pdf),
  [three-root table](../papers/by-the-length-of-its-ends/drafts/disk-w9/disk-w9-rows.csv), and
  [replay instructions](../papers/by-the-length-of-its-ends/drafts/disk-w9/README.md).
- [*By the Length of Its Ends*, v1.0](https://doi.org/10.5281/zenodo.24950842), Sections 2–5 and
  Appendix A. The numerical inputs are the published archive's disk-refinement table, including the
  labelled first-root check.
- A. Kristály, [*New features of the first eigenvalue on negatively curved spaces*](https://arxiv.org/abs/1810.06487),
  Theorem 1.1. S. Park, [*Effective Angular Asymptotics and the Sharp D⁻³ Horoconvex Gap Scale*](https://arxiv.org/html/2606.10416v1),
  Proposition 3.4 and Appendix A, equation (A.5).
