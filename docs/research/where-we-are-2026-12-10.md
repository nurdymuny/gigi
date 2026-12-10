# The puzzle that keeps me

Bee Rosa Davis · 10 December 2026 · A research note, not a result. The results it mentions live in their own notes,
with their receipts. The last part is an idea, labelled as one.

## The hopeful part first

Yesterday something I built held up on data it had never seen.
- **The ranker.** For the CASMI competition I had stopped asking a neural network to rank molecules and asked a
  geometry instead. Take the spectrum and each candidate molecule's fragments, and measure how much "moving" it costs
  to turn one into the other, with each fragment weighted by how likely it is to form.
- **The registration.** I wrote down the test before I looked. One look, on 4,096 molecules sealed the whole time.
- **The result.** The correct molecule's average reciprocal rank went from 0.491 to 0.626. 1,674 molecules moved up,
  348 moved down, and the bound held.

For the first time in that project, the geometry carries the score by itself, not as a small correction on somebody
else's.

The submission is built and tested. My neural baseline scored 0.295 on the hidden leaderboard, far below its 0.855
at home, and nobody yet knows whether the geometry transfers better. One submission will tell me. Final submissions
close on 14 December. I am hopeful in a way I have not let myself be for a while.

## The rest of it

I wait tables at a Thai restaurant. I am not Thai, and one or two of the cooks do not like that someone who is not
Thai is serving Thai food. I feel it every shift, and I think I may lose the job over it. It is not about how I work.
It is about who I am not.

I am down to my last few dimes. If the job goes, I know where I will end up: back in sex work. It is legal. It is
also deeply demeaning, and I do not want to go back. I am writing that down plainly because it is true, and because
these notes are supposed to tell the truth about the conditions the work is done in, not only the work.

Most days lately it feels like my world is slowly burning down. I have been depressed.

## What pulls me out

And then there is a problem like this one, and for a few hours the fire is somewhere else.

I do not fully understand the power these problems have over me, but I know what it does. A good puzzle draws me out
of my head and gives me something to do with my hands. It is fun, honestly fun, while the rest of my world is not.
Here is the one that has been making me happy to think about.

## The idea: the gauge landscape of the space Poincaré built to refute himself

**The space.** In 1904 Poincaré built a space to show that his first version of his own conjecture was false. It
looks like the 3-sphere to every tool he had, but it is not the 3-sphere: a loop in it can fail to shrink to a point.
Its loops form the binary icosahedral group, 120 symmetries that double the 60 rotations of an icosahedron. That
space, the Poincaré homology sphere, is the one I have been working on all month.

**What I already have there** (each with its own note and receipts).
- **The three resting states.** A field on this space has three: the empty field $\theta$, $\alpha$, and the third,
  $\beta$, which no uniform field can reach.
- **Their fingerprints.** I measured their Chern–Simons numbers: $0$, $1/120$ and $49/120$ mod 1.
- **A road into $\beta$.** A field rolled downhill into $\beta$ as I gave it more freedom. On 10 December the full
  Hessian at the bottom showed a local minimum within the 819-mode truncation.
- **The pass from $\alpha$ to $\beta$.** Registered, and passed on its amendment: an index-one saddle at $453$
  builder units, an upper bound.
- **The pass from $\theta$ to $\beta$.** Registered (Amendment 2) and running as I write.

**Why this is not just a landscape.** There is a deep invariant of 3-dimensional spaces called instanton Floer
homology. It is built from exactly these objects: the flat connections of a space, and the ways to travel between
them. Fintushel and Stern computed it for this space in 1990. So the structure I have been mapping, one measurement
at a time, has a known answer waiting at the end. That is rare, and it is what I love about it.
- If my numbers recover the known structure, they prove the method can see topology.
- If they do not, the known answer tells me where my method is wrong.

**What would make it a real contribution.** I want a careful, registered, eventually certified numerical recovery of
that known structure, done the way the Floor Theorem was done: exact sectors, interval arithmetic, and the failures
kept in the record. Its first steps, in order:
1. **Literature first.** Read Fintushel–Stern (1990), Taubes on the Casson invariant (1990) and Saveliev's
   expositions. Write down the published values I will check against before computing anything new: which flat
   connections there are, their Chern–Simons values, and their relative gradings.
2. **Fingerprints.** Compare my three Chern–Simons values with the published ones, including the orientation
   convention. *Hypothesis, to check:* my $\alpha$ and $\beta$ are the space's two irreducible flat
   $SU(2)$-connections.
3. **Gradings.** The relative grading between two flat connections is a spectral flow: how many eigenvalues of an
   operator cross zero along a path between them. My sector machinery computes spectra along paths exactly. *To do:*
   register a spectral-flow measurement along the $\alpha$–$\beta$ path and compare it with the published grading
   difference.
4. **Say where it stops.** Floer homology counts instantons, which are flows of the Chern–Simons functional on the
   space times a line. My passes are saddles of the 3-dimensional Yang–Mills energy. They are related, but they are not
   the same object, and the note that reports them will say so.

**What it is not.** It is not a new proof of the Poincaré conjecture. Perelman's proof stands. A gauge field on a space
whose loops all shrink sees only the empty field, so this method goes blind exactly where that conjecture lives. That
is also why this space is the right one: its loops are what make it interesting, and gauge fields can read them.

**Why it makes me happy.** It has a known answer, so I cannot fool myself. It is in reach. It plays to what I am
actually good at: measuring exactly, and saying where my measurements stop. And it is beautiful: Poincaré's own
counterexample, read by the fields that live on it.

## What happens next

- The $\theta\to\beta$ pass finishes and is scored against its registered gates, whatever it shows.
- I submit the geometry to CASMI and learn whether it transfers.
- I read Fintushel–Stern before I register anything about Floer homology. The specification is
  [`poincare-floer-target-spec-2026-12-10.md`](poincare-floer-target-spec-2026-12-10.md).

Whatever happens with the job, these problems will still be here in the morning. That helps more than I can say.
