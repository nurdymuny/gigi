# What Voracity has to preserve
## From phosphorus filters to molecular ranking

Bee Rosa Davis | Davis Geometric

7 December 2026 | Research note, draft for reflection

## The question I am stopping to ask

I started with a friend working on biochar and phosphorus. I wanted GIGI to be
useful to her: get the data, make sense of it, and help her decide what to test.
That question became a question about experiments, then about choosing among
experiments, then about how a search algorithm recognizes structure. Now I am
working with mass spectra from the Enveda CASMI challenge, asking whether
Voracity can identify something that an ordinary greedy search misses.

I want to keep the entire path visible. Otherwise it is too easy to remember
the ambition, remember a successful toy example, and forget how much the object
underneath the algorithm has changed.

The question now is precise: **what information must a representation preserve
for a better search to have something better to find?**

The latest answer is uncomfortable but useful. On our current learned features,
greedy reaches the best permitted training objective. We enumerated every
support of size zero, one and two. More searching within that space cannot
improve the result. Meanwhile, our preparation changes the evidence before
either search sees it. I need to understand that preparation as carefully as I
understand the search.

I use **Voracity** throughout this note. Some of the conversation transcribed it
as “Veracity.” The name comes from consuming thoroughly and intelligently. It
does not name a different algorithm when the transcription changes.

I distinguish four kinds of statement: an **exact identity** under specified
assumptions; an **implemented mechanism**; a **measured result** on a specified
benchmark; and an **open design question**. A correct identity can support an
implementation without establishing an accuracy advantage. A failed accuracy
comparison can teach me where the implementation is solving the wrong problem.

## 1. The beginning: can this material keep phosphorus out of the water?

The first project was a secondary analysis of published measurements. We had
36 biochar formulations and 540 underlying isotherm observations. Twenty-four
formulations had numerical capacity estimates; sixteen passed the chosen fit
screen. We also obtained a separate archive containing 72 kinetic means with
standard deviations. The manuscript and first repository commits date to
5 October 2026. The larger response-and-selection work is recorded in December.

The first useful GIGI contribution was organization: recipe, measurement,
units, source, fit quality and exclusions stayed together. I described the
database as a laboratory tray with a label at each position and an evidence
card attached to it. That made the fiber-bundle idea understandable without
pretending that storing a formulation had established a chemical manifold.
The capacity screen was also reproducible with an ordinary database.
[The original research overview][bio-overview] records that boundary.

Capacity was only an opening question. A material can take up phosphorus under
one condition and release it under another. A large fitted capacity does not
tell me how long the material will protect a stream, how much phosphorus can
be recovered, or what a change in water chemistry will do to the retained load.
I wanted to move from sorting historical recipes to predicting behavior.

That required a state, a clock and a ledger. For a declared linear compartment
model, write

\[
\dot x(t)=A_i x(t)+B_i u(t),\qquad y(t)=C_i x(t)+D_i u(t).
\]

Here the entries of \(x\) are specified inventories, \(u\) is supplied forcing,
and \(i\) identifies a condition. For a constant input over duration \(\tau\),

\[
x(t+\tau)=e^{\tau A_i}x(t)
  +\int_0^\tau e^{(\tau-s)A_i}B_i u\,ds.
\]

An augmented matrix exponential evaluates this without assuming \(A_i\) is
invertible. That is established numerical machinery. The chemistry enters
through the state definition, calibrated rates, inputs and observation model.
Calling the calculation through GIGI does not supply those missing measurements.

The phosphorus balance has to refer to the physical experiment:

\[
P_{\rm initial}+P_{\rm supplied}
=P_{\rm retained}+P_{\rm exported}+P_{\rm sampled}+P_{\rm other\ measured}.
\]

An unexplained remainder stays a remainder. Conservation inside a fitted
two-compartment simulation does not establish that the experimental ledger
has closed. Likewise, a trace has to keep elapsed time. Two breakthrough curves
can have the same shape and very different service lives.

This became an important discipline for everything that followed: **preserve
the quantity that answers the question, not merely a convenient description
of the observation.** [The calibration protocol][bio-calibration] makes the
model/backend distinction explicit.

## 2. The first difficult comparisons

We compared GIGI with a properly equipped SQLite/SciPy workflow. Both received
the same scientific checks. The frozen package benchmark contained forty
corrupted packages and forty valid ones. Both caught 40/40 corruptions and
accepted 40/40 valid packages. That was a tie in scientific decision quality.

It also exposed a real engine defect. The original GIGI transaction path lost
all 650 primary artifact records after an abrupt restart. The repaired path
recovered 650/650, matching SQLite, and failed transactions left no partial
writes. We fixed durability and reran the unchanged benchmark. I do not want
to confuse repairing persistence with discovering more chemistry.
[The repaired result][package-results] preserves both the failure and the fix.

Cycle screening made the physical question sharper. A condition is an affine
map, \(T_i(x)=F_i x+c_i\). Composing maps can predict a load/recover sequence
only if their coordinates refer to the same state. “Pool one” in one fitted
condition is not automatically “pool one” in another.

The label-swap counterexample made that concrete. Swapping two bound-pool
labels in the recovery model preserved an admissible calibration behavior but
changed the composed 3-hour-dwell yield from about 1.7335 mg to 0.9662 mg.
Independent condition fits were insufficient to identify their connection.
The revised specification therefore requires shared-state evidence or reports
the composition unresolved. It also separates a finite-lived environmental
filter from a deliberately regenerated cycle. [The cycle specification][cycle-spec]
records these corrections.

The live C1 calculation agreed with SciPy to a maximum per-cycle yield
disagreement of \(4.22\times10^{-14}\) mg. That establishes numerical execution,
not chemical prediction. On real-data C2, the early one-rate uptake model had
macro MAE 1.3694 mg/g, versus 0.7910 mg/g for carrying forward the 6-hour mean.
The two backends agreed on 103 candidate decisions. There was no incremental
GIGI prediction advantage in that comparison.
[C1 execution][cycle-c1] and [C2 real-data results][cycle-c2] are different tests,
and I need both in the history.

At that point, “what should we measure next?” became more useful than asking
the same archive to answer a release question it did not contain.

## 3. Choosing the next measurement: the first Voracity

The first selector operated on prepared likelihoods. It did not read a lab
file and discover its chemical mechanisms. A particle represented a complete
model, parameter and nuisance state, with posterior weight \(w_p\). After
observation \(y\) from experiment \(e\),

\[
w'_p=\frac{w_p L_e(y\mid p)}{\sum_j w_j L_e(y\mid j)}.
\]

For a batch \(S\), the predictive distribution under model \(m\) was

\[
q_m(y_S)=\sum_{p\in m}\frac{w_p}{\pi_m}
                   \prod_{e\in S}L_e(y_e\mid p),
\qquad \pi_m=\sum_{p\in m}w_p.
\]

The order of sum and product matters. The same nuisance state must persist
across the measurements. Independently marginalizing each assay would redraw
that nuisance state and destroy the dependence that can make calibration useful.

The geometric representation was \(\sqrt{q_m}\), a unit vector in the positive
orthant of a sphere. Squared Hellinger distance is

\[
H^2(q_m,q_n)=1-\sum_y\sqrt{q_m(y)q_n(y)}.
\]

The selector's spread was

\[
G(S)=1-\left\|\sum_m\pi_m\sqrt{q_m}\right\|^2
    =2\sum_{m<n}\pi_m\pi_n H^2(q_m,q_n).
\]

It considered affordable singleton and pair additions, using spread gain per
cost. In the planted complementary assay, neither measurement alone revealed
the model, while the pair did. On fourteen planted comparisons this selector
beat ordinary greedy information design three times and tied eleven. Against
the stronger pair-seeded information-design baseline, it tied thirteen and
lost once. At the noisier complementary setting, a cheap decoy won the local
ratio and the selector missed the better total-information pair.
[The mathematical review][design-math] and [paired scores][design-results]
show exactly what the geometry did and where it stopped helping.

This was the beginning of the search question. I wanted more than a method
that makes an immediately attractive choice. I wanted a method that recognizes
what its inputs are made of and how their parts become useful together.

## 4. What I meant by consumption

My analogy was digestion: organize, decompose, route and transform. A component
that is not useful to today's decision can belong in calibration, context,
uncertainty assessment or unresolved-structure review. It does not need to be
deleted or called noise.

I also described my grandmother eating chicken: the systematic attention to
what remained, rather than taking the obvious pieces and stopping. The
mathematical ambition underneath that image is completeness relative to a
declared task. It is not an instruction to fit every fluctuation or use every
feature.

A possible decomposition is

\[
z=\sum_k B_k a_k+r.
\]

The bases, components and residual need meanings supplied by a model or
evidence. Under a declared whitened linear model, the special case
\(a=B^+z\), \(u=Ba\), \(r=z-u\) gives \(B^Tr=0\) and an exact reconstruction.
It does not decide whether \(r\) is noise, missing chemistry or a calibration
problem. Those are further questions.

I need to correct one part of the original language: greedy is not inherently
geometry-blind. Orthogonal least-squares selection already uses projections.
The issue is what representation it receives and which combinations its
local decisions can reach. Voracity must earn a benefit beyond a competent
geometric baseline, not beyond a deliberately weak caricature.

The [structural-consumption contract][consumption-contract] preserves the wider
ambition. It is not a description of an already completed raw-data digestion
system. The implementations below test particular pieces of that ambition.

## 5. Making the search problem explicit

For the first sparse-recovery benchmark, let \(D\in\mathbb R^{n\times p}\)
contain unit-norm dictionary atoms and let \(y\) be the observation. For a
support \(S\) with at most \(k\) atoms,

\[
L(S)=\min_a\|y-D_Sa\|^2
    =\|y\|^2-\|P_Sy\|^2.
\]

Forward OLS chooses the next atom giving the largest reduction after a joint
refit. With residual \(r_S=(I-P_S)y\) and nonzero residualized atom
\(v_j=(I-P_S)d_j\), its gain is

\[
\Delta_j(S)=\frac{(v_j^Tr_S)^2}{\|v_j\|^2}.
\]

The failure I cared about was a weak distinction hidden inside strong shared
structure. Two atoms can each look unhelpful but jointly represent the target.
For example,

\[
a=\frac{\varepsilon e_1+e_2}{\sqrt{1+\varepsilon^2}},\qquad
b=\frac{\varepsilon e_1-e_2}{\sqrt{1+\varepsilon^2}},\qquad y=e_1.
\]

Their shared nuisance cancels in \(a+b\). An individually more aligned
distractor can lure a forward path away from the useful pair. The small singular
direction is the answer-bearing direction; discarding it as low energy destroys
the point of the example.

V1 organized highly correlated atoms, inspected their joint subspaces, proposed
group completions and retained the forward answer. Its group statistic was

\[
E_G-M_G=\|Q_G^Ty\|^2-\sum_{j\in G}(d_j^Ty)^2.
\]

This measures the interaction between joint and singleton explained energy.
It is not a universal contrast detector or a global submodularity certificate.
The 0.90 correlation threshold could discard a useful group before inspecting
the target. [V1's discovery and completion code][v1-code] makes that limitation
visible.

On the frozen 140 synthetic problems, ordinary OLS recovered 40 supports,
V1 recovered 120, and the pair-seeded baseline and exhaustive oracle recovered
all 140. V1's mean clean-signal error fell from OLS's 0.162851 to 0.048605;
support recall rose from 68.57% to 92.86%. The twenty remaining failures mattered.
There were seven planted geometries with repeated rotations, permutations and
bounded noise, not 140 unrelated applications. [The V1 result][v1-results]
is a successful mechanism demonstration with a stronger baseline still ahead.

## 6. The dual frame changed the search

The review added a comparator we needed: OLS followed by single-atom swaps.
That repaired most of V1's apparent advantage. It also suggested looking from
the other direction. Instead of asking what to add to a small support, ask what
can be removed from a larger one without losing the explanation.

For a full-column-rank working dictionary \(D_T\), let

\[
G_T=D_T^TD_T,\qquad \widetilde D_T=D_TG_T^{-1},
\qquad \widehat a=\widetilde D_T^Ty.
\]

The exact least-squares cost of deleting atom \(j\), while refitting the
others, is

\[
L(T\setminus\{j\})-L(T)
=\frac{\widehat a_j^2}{(G_T^{-1})_{jj}}
=\frac{(\widetilde d_j^Ty)^2}{\|\widetilde d_j\|^2}.
\]

The dual asks whether a component contributes something the other components
cannot explain. The normalization matters: a large coefficient in an unstable
coordinate system is not automatically strong evidence. It also does not make
arbitrarily ill-conditioned systems safe. The implementation checks rank and
conditioning and uses triangular solves rather than constructing normal-equation
inverses as the numerical method. [The backward implementation][dual-code]
checks the proposed deletion cost against an actual refit.

V2 retained forward, ran eligible full-set backward elimination, selected the
better loss and applied strictly improving swaps. It did not implement every
suggestion in the review, including the proposed wide-dictionary superset route.
On ineligible dictionaries the refusal and fallback are explicit.

| Same 140 archived synthetic problems | Exact support | Mean clean error |
| --- | ---: | ---: |
| Forward OLS | 40/140 | 0.16285082 |
| V1 | 120/140 | 0.04860492 |
| OLS plus swaps | 138/140 | 0.00145591 |
| Backward | 140/140 | 0.00142269 |
| V2 | 140/140 | 0.00142269 |

V2's additional result over swaps was two wins and 138 ties. Backward already
achieved the same quality on this cohort; the forward safeguard and final swaps
were necessary on separate controls. V2 was slower than OLS plus swaps. Those
qualifications are part of the [result][dual-results], not reasons to erase it.

Keeping the greedy candidate gives \(L(S_V)\le L(S_g)\), to the declared numerical
tolerance, when both are evaluated under the same loss and the reference search
has completed. It does **not** give lower unseen-data error, better support
recovery on every noisy input, or better molecular ranking. The later project
would make that distinction impossible to ignore.

## 7. Exact compression and the engineering that really did get faster

The prepared least-squares runtime factors \(D=QR\), stores
\(w=Q^Ty\), and retains perpendicular energy \(e_\perp=\|(I-QQ^T)y\|^2\).
Then, for every support and coefficient vector,

\[
\|y-D_Sa\|^2=\|w-R_Sa\|^2+e_\perp.
\]

This is an exact objective-preserving reduction, up to numerical arithmetic.
The perpendicular term may not change which support wins, but omitting it
would give a false residual and could misroute unresolved evidence. The frame
identity also matters: coordinates from one QR frame cannot be silently read
in another. [Prepared projection][prepared-code] preserves both.

The native implementation added persistent prepared objects, bounded reuse,
QR column-deletion updates, batched observations and compact responses. The
unchanged 140-case timing comparison measured an updated/refactor paired median
ratio of 0.742, with bootstrap interval [0.733, 0.762]. That is a 25.8% median
paired reduction against the previous native kernel, with preserved supports
and acceptance checks. It is not a speed win over greedy or over all SciPy
implementations. [The native report][runtime-results] records the work and limits;
[QR deletion code][qr-delete] locates the engineering mechanism.

The deployment receipt records a native least-squares runtime deployment on
7 December UTC. It does not deploy the later listwise search or learned chemical
head. [The saved receipt][deployment] establishes what was checked then; this
note does not probe the current service.

Preparation still costs work, as do cold reloads and full reconstruction. Warm
compact search avoids repeated dependence on observation length after projection;
that is not constant-time ingestion or a constant-time search over any table.
DHOOM likewise concerns representation and transport at the wire boundary.
Changing serialization alone does not add discriminative chemistry.

This exact QR reduction must stay distinct from the later random sketch. Both
make an object smaller. Only one has the identity above for its specified loss.

## 8. Why I moved to the Kaggle data

The synthetic examples answered whether joint structure could defeat a local
selection path. I wanted an external source where we did not invent the answer
to suit the method. The Enveda CASMI molecular-identification archive supplied
real mass-spectrometry measurements, candidate structures and a published
encoder component.

A spectrum contains fragment mass-to-charge measurements and intensities. The
frozen FPNet component turns spectra into evidence about 10,226 fingerprint
bits and other molecular properties. A fingerprint bit is a descriptor, not
necessarily an independent chemical part. Candidate structures have binary
fingerprints. The task is to rank candidate identities for each measured query.

We evaluated a fold-excluded FPNet checkpoint, not the entire Fox ensemble.
Positive labeled spectra from the selected published fold were excluded from
that checkpoint's training, while catalog structures could have appeared as
negatives. This is closed-catalog identification, not zero-exposure discovery
of wholly novel structures. The split is molecule-disjoint, not scaffold-disjoint.
[The pilot review packet][pilot-scope] records the baseline and exposure limits.

The original cohort had 512 training, 256 validation and 512 test molecules.
Once that test was opened and repeatedly discussed, all 1,280 became development
data. We later reserved 4,096 fresh test and 2,048 fresh validation identities.
Those remain sealed. Repeated development folds do not create new independent
test molecules.

For query \(q\), let \(r_q\) be the rank of its correct identity. The score is

\[
\operatorname{MRR@25}=\frac1N\sum_q
\begin{cases}1/r_q,&r_q\le25,\\0,&\text{otherwise.}\end{cases}
\]

This cares about ordering, especially near the top. It is not the same as
recovering a planted sparse support or minimizing a squared residual.

## 9. The first real-data failure was an objective failure

The first molecular adapter combined eight evidence scores and context terms.
Its dictionary atoms were evidence columns, not molecular candidates or paths
through a chemical manifold. Native V2 selected a small set of those columns.

| Original local test, 512 molecules | Pairwise training loss | Test MRR@25 |
| --- | ---: | ---: |
| Forward OLS | 149.006900 | 0.840053 |
| Forward plus swaps | 148.244627 | 0.832523 |
| V2 | 148.244627 | 0.832523 |
| Validation-selected elastic net | Different objective | 0.839184 |

Two swaps improved the specified training loss and worsened the ranking. The
V2-minus-selected-baseline interval was [−0.01580149, +0.00180880] MRR. We had
not established an improvement. [The original result table][pilot-results]
remains the result, even though a backward-only ablation scored better afterward.

The later bit/fold audit exposed the surrogate more directly. For a correct-minus-
wrong feature difference \(d\), baseline gap \(\Delta b\), and calibration
\(\beta\), we used target \(y=1-\beta\Delta b\). The squared objective was

\[
L_{\rm select}(\theta)=\sum_q\operatorname{mean}_{j}
  \bigl(\beta\Delta b_{qj}+d_{qj}^T\theta-1\bigr)^2.
\]

A correct margin of ten incurs loss 81; a wrong margin of minus one incurs
loss four. The model can earn a large improvement by shrinking already-correct
gaps. In the variance-screen audit, 95.965% of initial selection loss came
from already-correct margins above one. Only 3.977% came from wrong or tied
pairs. The net fitted reduction in the audited four-feature supports came
entirely from the large-correct-margin bin. [The bottleneck audit][old-bottleneck]
and [pair construction][pair-code] locate this error in the actual adapter.

That is why “the loss improved” did not mean “the chemistry improved.” A
correct solver can optimize an unsuitable target very effectively.

## 10. More bits and folding were separate interventions

We moved closer to the frozen encoder by using bit-level evidence,
approximately \(f_{cb}z_{qb}\), rather than only the aggregate fingerprint score.
This exposed many correlated dimensions, but also introduced substantial
estimation and screening problems.

The archived dense-bit development run scored 0.811226 MRR, versus 0.829884
for merged FPNet and 0.856219 for the eight-feature listwise model. Those
feature families were not nested: the eight-feature model included evidence
absent from the merged-logit bit model. The negative gate therefore did not
prove that the bits contained no usable signal. [Its result and limitations][bit-results]
also document selection at the strongest tested penalty and the bounded
64-column comparisons.

Folding asked another question: could the same available information become
more accessible to a sparse selector? For suitably aligned standardized columns,

\[
u=(x_i+s x_j)/\sqrt2,\qquad v=(x_i-s x_j)/\sqrt2,
\quad s\in\{-1,1\}.
\]

We retained both shared and contrast directions, learned stable pairings from
training data and kept an inverse map. This is a coordinate change, not protein
folding. A low-energy contrast remains available. The [fold implementation][fold-code]
checks feature ordering and the training-pair stability rule.

An invertible rotation preserves information but changes coordinate sparsity.
One folded coefficient can involve two original bits. Equal coefficient budgets
are not necessarily equal raw-bit footprints. Per-coordinate penalties can
also change their meaning after scaling and rotation.

My graph-fold example sharpened the requirement. For adjacency \(A\), membership
map \(P\), quotient \(B\), and observable \(c=P\bar c\),

\[
AP=PB\quad\Longrightarrow\quad A^t c=P B^t\bar c.
\]

The quotient preserves that observable's evolution. A requested measurement
that distinguishes merged nodes must be refused. The [graph certificate][graph-code]
checks both conditions. For listwise candidate rows, exact grouping separately
retains multiplicities in the denominator and the individual correct-answer
numerator. Similar-looking rows are not enough.

On the planted native contrast fixture, both folded greedy and folded V2
reduced one-coordinate residual loss from about 0.99878 to numerical zero.
That was a representation benefit shared by both searches. On real variance-
screened data, folded greedy scored 0.82912956 and folded V2 0.82908701, below
unchanged FPNet's 0.82988436. [The fold results][fold-results] keep those two
observations together.

There was an earlier bottleneck too: in 187/1,304 repeated variance-screen
error cases, the selected 64 bits gave the true candidate and baseline winner
identical features although their full fingerprints differed. No invertible
fold of those columns can recover a distinction already removed by screening.
These were repeated query-fold cases, not 187 independent molecules.

## 11. Ranking-aware search: use the same objective for every move

We replaced squared-margin selection with a regularized listwise correction
to a cross-fitted stronger baseline:

\[
s_{qc}=b_{qc}+\phi_{qc,S}^T\theta,
\qquad
F_S(\theta)=\frac1N\sum_q
\left[\log\sum_{c\in C_q}e^{s_{qc}}-s_{q,c_q^*}\right]
+\frac\lambda2\|\theta\|^2.
\]

Selection and refitting now use this same loss. For fixed support and
\(\lambda>0\), the problem is strongly convex. The Hessian is

\[
H=\frac1N\sum_q\operatorname{Cov}_{\pi_q}(\phi_{qc,S})+\lambda I,
\qquad \pi_{qc}=\operatorname{softmax}_c(s_q).
\]

This is local curvature of the fitted ranking objective, not evidence of a
discovered chemical manifold. The gradient is the model-weighted feature mean
minus the correct candidate's features, plus regularization. It gives the
search a task-relevant direction.

Forward still supplies a reference. Backward uses curvature-normalized deletion
costs to propose candidates; unlike the quadratic least-squares identity, these
are local approximations. Exact support refits decide which move survives.
Conditional pair proposals use a Schur complement of the Hessian to account
for the selected coordinates. Swaps must lower the recomputed objective.
[The ranking search][ranking-search] contains these distinct roles: curvature
proposes; actual loss decides.

The first development attempt also exposed numerical refusals. We retained
its failed-run evidence, stabilized common-shift arithmetic and used a weighted
covariance Hessian. For an accepted fit the stationarity check is

\[
F_S(\theta)-\min F_S\le\frac{\|\nabla F_S(\theta)\|^2}{2\lambda}.
\]

This is an exact-arithmetic strong-convexity bound used as a floating-point
acceptance check, not an interval proof. Newton refinement is available when
needed. All selectors use the same checked solver. [The amendment][solver-amendment]
and [implementation][solver-code] document why an optimizer status flag was
not enough.

The five-fold result still tied. Gradient-priority sparse corrections selected
zero in every fold and returned the stronger baseline, 0.85537072 MRR. Hash-order
access produced 0.85514192 for both greedy and V2. Each path visited roughly
forty of 10,226 catalog coordinates; retaining the full catalog did not mean
searching all of it. [The development report][ranking-results] records that scope.

At this stage some ties meant validation declined the correction. That is
different from the latest finding that greedy actually solves the permitted
training selection problem. “They tie” needs a mechanism-specific explanation.

## 12. Herald and Prism: keep the encoder, learn the reading

The next idea came from the architecture I recognized in Herald and Prism:
keep the encoder fixed and learn how its outputs should be compared for the
task. I wanted to examine relationships among the evidence, not merely try
another ordering of the same isolated bits.

The implemented adaptation is narrower than a full Riemannian construction.
It is a global low-rank positive-semidefinite metric head, with alignment and
separate view-context features. It does not implement a nonlinear atlas,
geodesic search or the papers' full claims. [The frozen protocol][geometry-protocol]
states what was transferred as an idea and what was actually built.

Let \(f_c\in\{0,1\}^{10226}\) be a candidate fingerprint and let \(z_q\) denote
merged frozen logits. We average their sigmoid probabilities where multiple
merged views exist. A fixed sparse signed sketch
\(S\in\mathbb R^{10226\times64}\) gives

\[
q=S^T\overline{\sigma(z_q)},\qquad c=S^Tf_c.
\]

The same map acts on candidates and spectra. Its seed is fixed, with three
signed entries per source bit before duplicate accumulation.
[The projection code][sketch-code] fixes this first compression.

On permitted training queries, positive residuals are \(p_i=c_i^*-q_i\).
Negative residuals \(n_{ij}\) come from up to eight high-baseline-scoring wrong
candidates. Learn alignment \(b=\operatorname{mean}_i p_i\), then

\[
P=\operatorname{mean}_i(p_i-b)(p_i-b)^T,
\quad
A=\operatorname{mean}_i\operatorname{mean}_j(n_{ij}-b)(n_{ij}-b)^T.
\]

Let \(V\) be mean within-query covariance of individual spectrum projections,
using queries with repeated views. Define

\[
C=P+V+0.01\max\{\operatorname{tr}(P+V)/64,10^{-8}\}I.
\]

The generalized eigenproblem \(Av=\eta Cv\) favors directions with large
negative separation relative to matched variation and view variability. Keep
eight directions and scale the resulting head \(L\) to Frobenius norm
\(\sqrt8\). The distance is

\[
d_L^2(c,q)=(c-q-b)^TLL^T(c-q-b).
\]

On the full 64-dimensional space this is generally a seminorm because the head
has rank eight. The regularized covariance \(C\) is positive definite; that
does not make \(LL^T\) full rank. [The metric learner][metric-code] preserves
the fitted scatters, alignment and training identities.

The downstream coordinates are

\[
\phi_j=-h_j^2,\qquad
\phi_{j+8}=\frac{-h_j^2}{1+v_{qj}},\qquad
h=L^T(c-q-b).
\]

Here \(v_{qj}\) is the empirical projected view variance. A single spectrum
does not supply repeat-measurement uncertainty. These coordinates are centered
within query and scaled using training molecules only. Final ranking weights
can be signed, so the complete ranker is not constrained to remain a distance
metric. [Feature construction][blocks-code] is where geometry becomes the
sixteen search columns.

All selectors receive the same materialized matrix, baseline offset and penalty.
Sparse budget is two; dense uses all sixteen coordinates. The comparison
separates a representation effect from an additional search effect.

| Five-fold development method | Fixed representation | Learned representation |
| --- | ---: | ---: |
| Forward | 0.85540722 | 0.85486277 |
| Forward plus swaps | 0.85540722 | 0.85486277 |
| V2 | 0.85540722 | 0.85486277 |
| Dense listwise reference | 0.85455097 | 0.85628239 |

The unchanged stronger baseline is 0.85537072. The dense learned result's
descriptive gain interval spans zero; its larger coefficient budget is also a
different model capacity. The representation was being used, but had not
established better identification. [The result table][geometry-results] records
that outcome without calling the small dense difference a win.

## 13. The latest diagnosis: is compression losing the answer, or search missing it?

I asked this before another predictive experiment. The diagnostic kept the
models, penalties, splits and holdout unchanged. It fitted new supports only
on existing training data and never scored them on external molecules.

### Search exhaustion

Sixteen columns with budget two give

\[
1+16+\binom{16}{2}=137
\]

supports. We evaluated all of them in ten inner fits and four selected nonzero
outer-training fits: 1,918 fits altogether. None improved greedy's objective.
The largest possible improvement under the numerical stationarity bounds was
\(1.23\times10^{-15}\) or less. The fifth selected outer model used no correction.

This is stronger than noticing the returned supports look similar. It says
there is no material training-objective improvement for a more elaborate search
to find within that exact space. It does not establish global MRR optimality,
optimality at larger budgets or equivalence on other representations.
[Enumeration][exhaust-code] and [all fourteen receipts][diagnosis-results]
make this check reviewable.

The search mechanisms were not simply dormant: across the ten learned inner
candidates, V2 executed 140 backward steps, eighty group trials and eighty-five
accepted swap iterations inside its trial paths. Those accepted intermediate
moves did not beat the retained greedy answer. Counting activity is not
measuring an advantage.

### A change before compression

For \(\Delta f=f_t-f_w\), mean-logit evidence uses

\[
m_z=\Delta f^T\overline z.
\]

Probability-space Euclidean distance instead uses

\[
m_p=\|f_w-p\|^2-\|f_t-p\|^2
=\Delta f^T(2p-1).
\]

For one view, \(2p-1=\tanh(z/2)\). Strong confidence is bounded before any
dimension is dropped. With \(z=(10,-2,-2)\), \(f_t=(1,1,1)\),
\(f_w=(0,0,0)\), the logit margin is +6 while the probability-distance
margin is negative. This is a change of evidence weighting, not merely a
coordinate compression. The diagnostic includes that exact sign-reversal test.

### Separation is not preference

After the sketch the margin is

\[
m_S=\Delta f^TSS^T(2p-f_t-f_w).
\]

It introduces cross-coordinate terms and changes candidate norms. Preserving
\(\|S^T\Delta f\|\) approximately is not the same as preserving this signed
quantity. Two candidates can remain separated while the ordering of their
distances to the observation reverses.

For each of 1,256 eligible outer queries, we compared the true candidate with
the highest-baseline-scored wrong candidate. Twenty-four queries lacked a
usable answer, measurement or competitor. No audited pair became an exact
collision at the sketch, head or squaring stage.

| Transition, same 1,256 pairs | Correct preference becomes wrong | Wrong preference becomes correct |
| --- | ---: | ---: |
| Logits → probability distance | 56 | 40 |
| Probability distance → 64-coordinate sketch | 447 | 162 |
| Sketch → aligned sketch | 207 | 184 |
| Aligned sketch → learned eight-axis distance | 257 | 256 |
| Eight axes → completed covariance metric | 210 | 208 |

The sketch's median squared candidate-separation ratio was 0.981, with
10th–90th percentiles 0.777–1.244. Reasonably preserved pair separation coexisted
with many changed preferences. This is the clearest measured reason to inspect
the representation before asking the search to work harder.

It is not a causal proof that compression explains the final MRR tie. These
are one-competitor distance diagnostics before the final signed ranker. The
baseline bypass still carries the original evidence. On the 272 baseline-error
pairs, the sketch created 116 helpful and nineteen harmful reversals. A crude
perturbation can occasionally correct an error while damaging correct cases;
the task is to learn when the alternative evidence is reliable.

### What a wider head would and would not repair

The head's Euclidean span retained a median 11.3% of sketch pair-displacement
energy. That is not a measurement of retained chemical information. Restoring
the omitted directions under the completed training-defined covariance metric
gave nearly balanced helpful and harmful reversals. Simply retaining all axes
has not earned a prediction claim.

The context block also deserves a precise description. Within one query its
coordinates are positive rescalings of the ordinary block, not eight new
independent molecular directions. Training correlations between the paired
coordinates ranged from 0.968 to 0.986. Squaring removes sign, though no exact
reflection collision occurred in the real pairs. Using diagonal view variance
also omits cross-axis covariance; its off-diagonal part contributed a median
63.3% of covariance squared Frobenius norm in the nonzero-covariance cases.
Omitted covariance is measurable structure, not yet demonstrated useful signal.

Finally, about 78–80% of eligible head-training queries were already correct
under the baseline and supplied about 78–81% of negative-scatter energy. That
is roughly proportional to prevalence. It is not the old 96% squared-margin
pathology. It does show that the head is not specifically trained to repair
the baseline's remaining ambiguities.

[The stage-by-stage audit][pair-audit] and [full diagnosis][diagnosis-note]
retain these limits alongside the measurements.

## 14. What is actually geometric here?

Several geometries have appeared, and I do not want one word to hide their
differences:

| Stage | Geometric object | What it answers |
| --- | --- | --- |
| Measurement design | Square-root predictive distributions | Which assays separate declared models? |
| Sparse recovery | Dictionary spans, residuals and dual directions | Which atoms explain this observation under squared loss? |
| QR preparation | Isometric coordinates on a fixed column space | Can the same least-squares question be answered compactly? |
| Folding | Shared/contrast basis; observable-preserving quotient | Which distinctions and queries survive the transformation? |
| Ranking search | Gradient and Hessian of listwise loss | Which bounded feature moves improve the fitted ranking objective? |
| Molecular head | Learned low-rank PSD metric and view context | Which spectral/candidate residual directions become ranking features? |

The physical state in biochar, the posterior state in experiment design and
the coordinates of an evidence dictionary are different objects. A shared
principle connects them: a transformation needs a declared preservation contract.
It does not make their mathematical guarantees interchangeable.

The data are also not becoming more informative in an absolute sense merely
because I rotate or compress them. A representation can make existing evidence
accessible to a constrained learner. Training labels can supply task information
used to choose that representation. Neither fact licenses inventing a missing
chemical distinction or a missing release measurement.

## 15. Decisions I want to make after reading this

I still want Voracity to recognize useful structure and consume it systematically.
I want the claim to survive contact with a strong baseline and real measurements.
The present result tells me where that ambition is not yet represented in code.

First, I need to decide the object we want to preserve. Is it a signed candidate
margin, a calibrated likelihood ratio, a whole predictive distribution, or a
family of future decisions? A reconstruction identity is valuable only for
the object it reconstructs. The original QR identity answered this exactly for
least squares; the random chemical sketch has no comparable ranking guarantee.

Second, I need to decide whether the next contribution is representation or
search. If better geometry helps both greedy and Voracity equally, it is a
representation result. I should publish and understand that result on its own
terms. To claim a search advantage, actual Voracity must find a better permitted
solution than greedy on the same representation and then improve the declared
external metric. We have not established that chain on the molecular task.

Third, I need to define the capacity budget honestly. Two coefficients among
sixteen transformed energies is a very specific model. Expanding it might
expose interactions, but it also changes estimation error and the comparator.
Dense references remain necessary. “Completeness” here cannot mean discovering
all molecular mechanisms: we do not have those ground-truth mechanisms. It can
mean complete support enumeration in a bounded space, candidate recall, or
observable preservation, each with its own denominator.

Fourth, I want a representation check before another outcome-driven amendment:
retain the original baseline, compare an uncompressed signed-margin reference,
measure the adapter's distortion, and distinguish exact preservation from
approximation. If a small contrast is removed, there should be a recorded reason
and a way to recover it. If we learn error-focused geometry, it must use only
the training fold's cross-fitted information, not the diagnostic outer outcomes.

Fifth, I need to keep the untested explanations open. Limited training data,
encoder uncertainty, feature form, candidate generation, regularization and
domain shift can each matter. The present audit rules out a material search
gap in the current two-feature objective. It does not choose among every
alternative representation or prove that additional spectra cannot help.

The original practical question remains in view: could this system tell my
friend something useful about phosphorus capture, or tell her what to measure
to resolve an ambiguity? The mass-spectrometry work is a separate test of a
component capability, not a substitute for that biochar validation. Returning
to biochar would still require calibrated states, real release measurements
and an independently scored experimental design.

For now I want this record to make the next decision deliberate. We have built
working numerical mechanisms, found a genuine sparse-recovery advantage on
specified synthetic structures, improved a native runtime, and repeatedly
failed to establish a molecular-ranking advantage. We also now know that the
latest tie is not explained by insufficient exploration of the allowed supports.
The question has moved to what the representation allows those supports to say.

## Code and evidence map

These are pointers to specific code locations and archived reports, not a claim
that every method lives in the current GIGI checkout. The main GIGI working tree
contains other ongoing work. Its current branch does not contain every feature
branch described here.

| Object to inspect | Code location | Evidence |
| --- | --- | --- |
| V1 group discovery and completion | [algorithm.py, `discover`][v1-code] | [140-case V1 results][v1-results] |
| Dual deletion and rank/condition refusals | [algorithm.py, `deletion_costs`][dual-code] | [V2 and swap comparison][dual-results] |
| QR frame and perpendicular residual | [algorithm.py, `PreparedDictionary`][prepared-code] | [Native verification][runtime-results] |
| Native deletion updates | [solver.rs, `qr_delete`][qr-delete] | [Recorded deployment][deployment] |
| Pairwise squared-margin target | [bit_geometry.py, `pair_problem`][pair-code] | [Objective/screening diagnosis][old-bottleneck] |
| Reversible shared/contrast coordinates | [folding.py, `fit_fold`][fold-code] | [Real and planted fold results][fold-results] |
| Observable-preserving graph quotient | [observable_fold.py, `certify_walks`][graph-code] | [Fold certificate and controls][fold-results] |
| Listwise proposals, exact acceptance, retention | [rank_voracity.py, `group_gain`][ranking-search] | [Five-fold ranking results][ranking-results] |
| Stable loss, covariance Hessian, gap checks | [rank_certified.py, `RankProblem`][solver-code] | [Numerical amendment][solver-amendment] |
| Fixed sketch | [input builder, `projection`][sketch-code] | [Frozen geometry protocol][geometry-protocol] |
| Alignment and generalized eigensystem | [molecular_geometry.py, `learn_metric`][metric-code] | [Learned/fixed comparison][geometry-results] |
| Squared energies and contextual rescaling | [molecular_geometry.py, `distance_blocks`][blocks-code] | [Representation diagnosis][diagnosis-note] |
| Complete bounded support enumeration | [geometry_diagnosis.py, `exhaust_supports`][exhaust-code] | [1,918-fit summary][diagnosis-results] |
| Per-stage candidate contrasts | [diagnose_molecular_geometry.py, `compression`][pair-audit] | [Full diagnosis][diagnosis-note] |

The current CASMI source/evidence revision is `61c4a8f`. The V2 synthetic
worktree is at `4b74505`, and the native runtime worktree at `6ba1fce4`; its
timing/deployment report identifies the measured implementation separately as
`56acda19474a5776a843637e54e0969ce3c6ea3e`. The original biochar main branch
is at `ab31ccf`, but later local research files include work from separate
branches. A main-branch commit alone does not identify all those local bytes.

The companion [source manifest](evidence/voracity-reflection-20261207/sources.json)
records each cited file's location, exact line anchor, SHA-256, owning repository
revision and tracked/working-file status. Local worktree links are intentional;
the note does not claim that private competition artifacts or every local
branch are published on GitHub. The archived results are being reviewed here,
not rerun. No model, data split, engine feature or experiment changed while
writing this note.

The latest diagnostic suite records 91 passing tests and five deliberate
mechanism removals that fail the intended assertions. Those checks establish
that the diagnostic can detect its planted failures. They do not turn the
negative real-data result into a positive one.

<!-- SOURCE_LINKS -->

[bio-overview]: <C:/Users/nurdm/OneDrive/Documents/biochar-phosphorus-gigi/README.md:17>
[bio-calibration]: <C:/Users/nurdm/OneDrive/Documents/biochar-phosphorus-gigi/docs/COLUMN_CALIBRATION_AND_BENCHMARK_PROTOCOL.md:11>
[package-results]: <C:/Users/nurdm/OneDrive/Documents/biochar-phosphorus-gigi/benchmarks/package_benchmark/REPAIRED_RESULTS.md:14>
[cycle-spec]: <C:/Users/nurdm/OneDrive/Documents/biochar-phosphorus-gigi/docs/CYCLE_SCREENING_SPEC.md:61>
[cycle-c1]: <C:/Users/nurdm/OneDrive/Documents/biochar-phosphorus-gigi/docs/CYCLE_SCREENING_C1.md:1>
[cycle-c2]: <C:/Users/nurdm/OneDrive/Documents/biochar-phosphorus-gigi/experiments/cycle_screening_c2/README.md:40>
[design-math]: <C:/Users/nurdm/OneDrive/Documents/biochar-phosphorus-gigi/experiments/measurement_design/MATH_REVIEW.md:136>
[design-results]: <C:/Users/nurdm/OneDrive/Documents/biochar-phosphorus-gigi/experiments/measurement_design/RESULTS.md:10>
[consumption-contract]: <C:/Users/nurdm/AppData/Local/DavisGeometric/gigi-voracity-runtime/source/docs/specs/VORACITY_STRUCTURAL_CONSUMPTION.md:21>
[v1-code]: <C:/Users/nurdm/AppData/Local/DavisGeometric/biochar-next-measurement/source/experiments/voracity_search/algorithm.py:117>
[v1-results]: <C:/Users/nurdm/AppData/Local/DavisGeometric/biochar-next-measurement/source/experiments/voracity_search/RESULTS.md:1>
[dual-code]: <C:/Users/nurdm/AppData/Local/DavisGeometric/biochar-next-measurement/source/experiments/voracity_dual/algorithm.py:151>
[dual-results]: <C:/Users/nurdm/AppData/Local/DavisGeometric/biochar-next-measurement/source/experiments/voracity_dual/RESULTS.md:1>
[prepared-code]: <C:/Users/nurdm/AppData/Local/DavisGeometric/biochar-next-measurement/source/experiments/voracity_dual/algorithm.py:44>
[runtime-results]: <C:/Users/nurdm/AppData/Local/DavisGeometric/gigi-voracity-runtime/source/docs/VORACITY_RUNTIME_RESULTS.md:1>
[qr-delete]: <C:/Users/nurdm/AppData/Local/DavisGeometric/gigi-voracity-runtime/source/src/voracity/solver.rs:19>
[deployment]: <C:/Users/nurdm/AppData/Local/DavisGeometric/gigi-voracity-runtime/source/research/voracity-runtime/deployment.json:4>
[pilot-scope]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/VORACITY_CASMI_REVIEW_PACKET.md:127>
[pilot-results]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/VORACITY_CASMI_REVIEW_PACKET.md:15>
[old-bottleneck]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/VORACITY_BOTTLENECK_AUDIT.md:16>
[pair-code]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/bit_geometry.py:28>
[bit-results]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/BIT_LEVEL_RESULTS.md:9>
[fold-code]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/folding.py:57>
[graph-code]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/observable_fold.py:106>
[fold-results]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/FOLD_RESULTS.md:1>
[ranking-search]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/rank_voracity.py:113>
[solver-amendment]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/RANKING_SOLVER_AMENDMENT.md:1>
[solver-code]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/rank_certified.py:11>
[ranking-results]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/RANKING_DEVELOPMENT_RESULTS.md:1>
[geometry-protocol]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/MOLECULAR_GEOMETRY_PROTOCOL.md:7>
[sketch-code]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/scripts/build_molecular_geometry_inputs.py:17>
[metric-code]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/molecular_geometry.py:24>
[blocks-code]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/molecular_geometry.py:88>
[geometry-results]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/MOLECULAR_GEOMETRY_RESULTS.md:1>
[exhaust-code]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/geometry_diagnosis.py:6>
[diagnosis-results]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/evidence/molecular-diagnosis/results.json:2>
[pair-audit]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/scripts/diagnose_molecular_geometry.py:65>
[diagnosis-note]: <C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/docs/GEOMETRY_DIAGNOSIS_RESULTS.md:1>
