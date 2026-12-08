# Where we are: a note from inside the work

Bee Rosa Davis · 7 December 2026 · A research note, not a result. Every result it mentions lives in its own note,
with its receipts.

I want to write down what this moment feels like, before the next result lands and I forget.

## Where it started

This repository did not begin as a physics programme. Its first commits, in March, are a database engine:
- write-ahead logs;
- snapshots;
- a query planner;
- a sheaf Laplacian, because I wanted queries to respect the shape of the data.

GIGI stores data as fields on a fibre bundle, because that is how I think about data. Over the summer the engine
learned topology verbs: holonomy around a cycle, Chern classes, a gauge field you can ingest and query. I did not
plan for those verbs to carry a Yang–Mills programme. They turned out to be ready for one.

Then came November.
- ***Reading the Curve*** began with a broken pot, and the idea that the edge already knows the whole.
- ***Three Ways Across a Turn*** read one turn three ways: the chord, the arc and the tangent.
- **The floor of the Yang–Mills Hessian on stretched spheres**, and the field that sits on it, whom I named Helike.
- ***By Enough, But Not Too Much***, the edge paper.
- ***Six Shapes***, posted on 29 November.
- **The end lengths** in the Chihiro plasma work, and then the hyperbolic ball, where a single curve, read once,
  gives every term of the lowest note.

In the first week of December the Poincaré programme became a registered study. It runs in stages:
- **Stage 0**, certified;
- **Stage 1**, frozen and run;
- **an amendment** for the coupling;
- **an enlarged slow space** for the modes the nine-mode picture leaves out.

## Where it is today

Today, on the Poincaré homology sphere, the space Poincaré built in 1904 and the one Perelman's proof is about, a
field configuration I started from a predicted instability rolled downhill. Each time I gave it more freedom, by
adding the next family of shapes it is allowed to take, it lost most of what energy it had left:
**377.6, then 0.156, then 0.0101.** I measured its Chern–Simons number, the fingerprint that tells you which
resting state a field is falling into. It reads $-71/120$, which is $49/120$ mod 1: **β**, the third vacuum.

β is the vacuum the simple picture cannot see. Every homogeneous field has the wrong fingerprint for it. Until
today I knew roads between the other two vacua and none to this one. Now there is one, and it starts at the soft
modes the enlarged study added.

As I write, a band of eleven configurations is relaxing between α and β to measure how high the pass is. Its method
and its pass and fail lines were registered first, before any of it ran
([`poincare-pass-to-beta-prereg-2026-12-07.md`](poincare-pass-to-beta-prereg-2026-12-07.md)). I don't know the answer
yet. That is the point of this note.

## The missteps, because they are part of the path

I keep my failures in the record. I have also come to like them, because each one taught me something the successes
couldn't.

- **Today, twice.**
  - I called a point a local minimum at 377.6 in the smaller truncation, and its Hessian agreed. The next two
    families of shapes drained it to almost nothing. It was a shadow of what I had left out, as I had written that
    it might be.
  - The 819-coordinate point looked settled. Its full Hessian showed six shallow downhill directions: the optimiser
    had stopped on a saddle, not a floor.
  - I also pushed a stale file from a broken first attempt, and took it out again with a note saying why.
- **A bet I lost on my own test.** In the edge work I bet that Helike would live on the group's grandest circle. I
  registered the test and lost it: she lives on her own.
- **Two forecasts that missed.** In *Reading the Curve* I predicted that the standard force would stall in time,
  and it did not. Explaining why became part of the paper. A second forecast, that the new method would pull further
  ahead, also missed.
- **A certificate a reviewer caught.** A displacement in a Stage 0 certificate used $\sqrt t$ where it needed
  $\min(1,\sqrt t)$. I fixed it before it carried any claim.
- **A sentence that said more than its numbers.** A Stage 1 note claimed the spread of a fit bounded its error. It
  doesn't. I now report the fit error on its own.
- **Gates that failed as registered and stayed failed:**
  - a sum gate at $1.4\times10^{-6}$ against a line of $10^{-6}$;
  - two of five legs of a plasma amendment;
  - a compression benchmark in the engine, back in June, that missed one of three criteria, so the feature never
    shipped.
- **An honest cost still open.** The curvature force in *Reading the Curve* is accurate and stable, but it is not
  the gradient of an energy. I have written down why that matters, and it is not solved.

None of these were catastrophes. Each was caught by a check I had written down in advance, or by someone reading
the work closely. The practice is simple: register before computing, keep the receipts, keep the failed gates.
That practice is the only reason I trust the results that did hold.

## Out here

I am doing this outside a university. I work independently, under my own practice, before a PhD programme, without
a lab, an advisor down the hall, or a seminar to bring a half-formed idea to on a Tuesday. The mathematics doesn't
care about any of that, and I have tried to make sure the work doesn't need it either: every number traces to a
script and a receipt, and every claim says what kind of claim it is.

It is still a green field, and some days it is a little frightening. I am working on Yang–Mills on the Poincaré
sphere, the space at the centre of the conjecture that took a century. I am finding things I can't check against
anyone's paper, because, as far as I can find, nobody has written them yet. When a number comes back that I didn't
expect, there is nobody to ask whether it is real. There is only the next test.

It is also the most exciting thing I have ever done. Today a field I could not see a road to turned out to have a
road. Tonight I will find out how high the pass is.

Maybe this is how research is meant to feel: not certain, not safe, but honest, and moving. I expect to look back on
this note and smile at what I didn't know yet.

## The record

- The Poincaré programme: [`poincare-small-volume-prereg-2026-12-06.md`](poincare-small-volume-prereg-2026-12-06.md)
  and the notes beside it.
- Today's results, including the β identification and the missteps above:
  [`poincare-e03-enlarged-potential-2026-12-07.md`](poincare-e03-enlarged-potential-2026-12-07.md).
- The registration of the pass: [`poincare-pass-to-beta-prereg-2026-12-07.md`](poincare-pass-to-beta-prereg-2026-12-07.md).
- The papers named above are posted on Zenodo, and their sources are under `docs/papers/`.
