# What changed when I changed the ruler?

1 January 2027, Pacific time | S3e | Prediction before the crossed measurements

I took the two-ring error at the end of the run and measured it twice.
With the geometry from the beginning of my comparison, the face angles
could see 21.89% of the length left after I took out gauge. With the
geometry from the end, they could see 10.28%. I had not moved a single
link of the saved solution between those two readings.

I did the same thing with the early error. I got 63.40% and 63.44%.

What changed so much for one error and so little for the other?

My [last prediction](visibility-reversal-registration-2027-01-01.md)
failed. I needed the two-ring loss of visibility to dominate with either
ruler. It did with the late one. With the early one neither explanation
won. I know those results, including the half step, all the lengths and
the signed account. The readings above are from the primary run.
They are my reason for asking this question, not my prediction.

**I predict that the directions the face angles miss have turned closer
to the late two-ring error, relative to the early one.** Even when I hold
the measure of length fixed, I expect that change to account for more of
the extra loss of visibility than the change in gauge and both changes
in the measure of length combined. I want that answer whichever change
I make first.

## Two distances

An error can leave every face angle unchanged to first order. A change
of vertex gauge does that, but so can a motion that is not gauge.
For the same error I can ask two questions.

- How far must I move it to leave every face angle unchanged to first order?
- How far must I move it to make it entirely a change of gauge?

Call those distances $Y$ and $Q$. I measure both in the same norm.
The gauge directions lie inside the directions the faces miss, so
$Y\le Q$. For $Q>0$, the fraction I called visibility in S3d is exactly $v=Y/Q$.

This gives me a way to tell a change of direction from a change of
sensitivity. Multiplying every face derivative by two would double the
linear response. It would not move the set of errors the faces miss by
an inch. At fixed norm it would leave $Y$ alone.

## What I will change

I keep the two times $a=0.02$ and $b=0.10$. I form each saved error once,
in the original edge frames:
$d_{m,s}=\log(L_s^{-1}U_{m,s})$, with $m$ native (N) or two rings (P)
and $s=a,b$. I never take the log of a late solution against early links.

I can change three things separately in the measurement. Each index
below takes the value $a$ or $b$.

| Index | What I take from that endpoint |
| --- | --- |
| $i$ | The derivative $J_i$ of the face angles at the exact links $L_i$, and the infinitesimal vertex gauge map $D_i$ at those same links |
| $j$ | The exact links $L_j$ used to transport and orient the edge increments in the mass matrix |
| $k$ | The metric $g_k$ used to weight the Whitney one-forms and to compute the volume |

I keep $J_i$ and $D_i$ together. The identity $J_iD_i=0$ belongs to one
connection. I will not take the faces from one and the gauge from another.

In the notation of `scripts/ricci_su2_pg_flow.py`, take
`mp = lat.metric_pieces(g_k)` and `B = lat.mass(L_j, mp)`. Use the upper
Cholesky factor $C$ of $B/\mathrm{Vol}_k$, so $C^\top C=B/\mathrm{Vol}_k$.
For each of the eight choices $(i,j,k)$ put

$$
 z=Cd,\qquad
 P=\operatorname{proj}_{\mathrm{row}(J_iC^{-1})},\qquad
 G=\operatorname{proj}_{\mathrm{im}(CD_i)}.
$$

Then $Y=\|Pz\|$ and $Q=\|(I-G)z\|$. In these coordinates the row space
is the orthogonal complement of the kernel of $J_iC^{-1}$. The second
distance is what remains after projection onto gauge. The common
volume factor cancels in $v$.

The two choices $aaa$ and $bbb$ are the old rulers. The other six are
new. They are ways of measuring the same stored vectors. I am not
proposing six new solutions of the flow.

## Which change carries the loss?

For a given method and ruler write $Y_s=Y(d_{m,s})$ and likewise for
$Q_s,v_s$. I score the loss from early to late, in natural logs:

$$
 T_m(i,j,k)=\log\frac{v_a}{v_b}
            =\log\frac{Y_a}{Y_b}+\log\frac{Q_b}{Q_a}.
$$

I already know the difference $T_m(b,b,b)-T_m(a,a,a)$. I want to know
how it is made up. For two rings the two values of $T_m$, early ruler
first, were 1.063611 and 1.819484 on the primary run.

Start at $aaa$ and finish at $bbb$. Change one index at a time, in
all six orders. For example, changing the faces and gauge first,
then the transport, then the metric gives
$aaa\to baa\to bba\to bbb$.

When I change $i$, the norm stays fixed. For that step put

$$
 H_s=\log\frac{Y_{\rm before}(d_{m,s})}{Y_{\rm after}(d_{m,s})},
 \qquad
 Z=\log\frac{(Q_b/Q_a)_{\rm after}}{(Q_b/Q_a)_{\rm before}}.
$$

A positive $H_b$ means the late error came closer to the kernel of the
face derivative in **one fixed norm**. Its own length did not change.
The contribution from the early error is $-H_a$. The contribution from
the change of gauge directions is $Z$.

Call the change in $T_m$ (after minus before) on the transport step
$L$ and on the metric step $M$. Both distances can change on each of
these steps. I will give their two log changes separately as well as
the net change in the log ratio.

For every order I must get the same total:

$$
 T_m(b,b,b)-T_m(a,a,a)=H_b-H_a+Z+L+M.
$$

I will report the five signed terms in each order. They need not be
the same across orders. I will not average that dependence away.

## What would change my mind

My test is on **two rings**. I require

$$
 H_b > |H_a|+|Z|+|L|+|M|+0.02.
$$

I count the early error against my prediction even if it helps.
Otherwise the early error alone could make the contrast look right.
The 0.02 is a decision margin in log units, not a confidence interval.

Apply the same rule in turn to each of the five signed terms
$(H_b,-H_a,Z,L,M)$: a term wins if it exceeds the sum of the absolute
values of the other four by **more** than 0.02. If no term wins, record
no dominant term. Record a zero or reversed total separately. A negative
term cannot win by being large.

I require $H_b$ to win in all six orders at both step sizes. One valid
miss fails my prediction. If a different term wins throughout, name it.
Twelve calls of no dominance give no winner. Different calls give a
split. I will say which change of order or step size changed the answer.

I will repeat the account for native. To see whether the effect
distinguishes the methods, subtract the native terms from the two-ring
terms in each order and apply the same rule to the five differences.
I will only call it dominant in the **difference between methods** if
the late face term wins that comparison throughout. Neither comparison
can rescue a miss on two rings.

The target here is the change in the visibility loss when I change
rulers. It is not the whole reversal in Table 12 on page 42 of
[Reading the Curve](https://doi.org/10.5281/zenodo.25883297).
In particular, the change of linear response per unit length in S3d
also includes sensitivity within the visible space. I cannot count
that term as a measurement of the turning of a kernel.

## Before I score anything

I use the inputs and conventions of [S3d](visibility-reversal-registration-2027-01-01.md)
at `265692ef213f463f8c6072a9a186e80419bb4fa7`, including its pinned
November source, checkpoint manifest, eight saved states and reference
rows. Same $n=2$, q6, early short runs (8 and 16 steps), late long
runs (40 and 80), no intermediate states, new integrations, alignments
or changes of frame. Halving the step checks sensitivity, not replication.

I retain the full-precision S3d files `measure/rows.json` and
`score/result.json` as checks on the two old rulers. I will not compare
against rounded percentages. The SHA-256 values, in that order, are:

```text
9a7cbbae915fba191f0c686272ca6a90c9e345aad3646bb54819500b25925bc5
2f428808fea37d02e9cc361759ed0b607991b38d9a49f2899297ef8982433d9b
```

1. Verify the input hashes. Keep the S3d controls and tolerances for
   links, face angles, the short and long runs, the late comparison
   and the analytic derivatives. Keep all four faces of every cell.
   Require each of the four normalized masses to be symmetric to
   $10^{-12}$ in relative Frobenius norm and to admit Cholesky
   factorization with positive pivots.
2. Use the S3d SVD rule on both matrices at every ruler: strictly
   above $10^{-10}$ times the largest singular value of that matrix.
   Repeat at $10^{-9}$ and $10^{-11}$. Save the spectra, ranks and all
   three lengths: gauge, missed beyond gauge, and visible. Keep
   $Y,Q$, total length and the face response for every error.
   Keep the S3d projection, gauge, leading-vector and squared-length
   checks at every ruler. Require the same ranks as the old rulers
   (1,920 face, 492 gauge). For each saved error verify that the
   whitened face response agrees with $J_i d$ to $10^{-8}$ relative
   vector error. Changing the norm cannot change that vector.
3. At both old rulers reproduce the total, gauge, middle, visible
   and non-gauge lengths and the face derivative response to $10^{-6}$
   relative. Match the S3d visibility fractions and their log changes
   to $10^{-8}$ absolute, remembering that $T_m$ is minus the change
   in log visibility for either method. Require absolute log closure
   within $10^{-8}$ for each path and for the difference of methods.
4. Before using the data, check the scoring rule on each possible
   winner, a tie, equality at the margin, a large negative term,
   cancellation, a split and a reversed total. On the operators check
   that identical rulers give zero log changes to $10^{-8}$ absolute
   and doubling $J_i$ leaves both distances alone to $10^{-8}$ relative.
   Require all 192 distinct rows (eight errors, eight rulers, three
   cutoffs) before scoring. Score all six orders at each cutoff. Use
   unrounded values for every call.
5. A failed check, missing input, nonfinite quantity or undefined
   ratio or log stops the verdict. No denominator repairs. A rank
   discrepancy or a cutoff-dependent call makes the comparison
   unresolved. Different valid calls across orders or step sizes
   are results, not failed controls.

I will commit the measurement and scoring code before use, then freeze
the unscored rows and their hashes before scoring. I will keep the
commands, versions, inputs, controls, failed attempts, every signed
term and every decision margin. Any amendment gets its own date and
commit. The original prediction stays where I put it.

Even a clean win would tell me how changing the measurement acts on
these saved errors. It would not tell me why the flow produced them.
